"""隔离队列领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用；
管道路由：quarantine(隔离队列) ← 重试超限任务自动进入隔离。"""
from __future__ import annotations

import time
from typing import Any

from app.services.base import BaseModuleService
from app.store import store


class QuarantineService(BaseModuleService):
    MODULE = "quarantine"
    ENTITY = "隔离队列"
    OPERATION_TERM = "确认隔离"
    ACTION_HOLD = None
    LIST_FIELDS = ["任务编号", "隔离原因", "隔离时间", "释放条件", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["任务编号", "隔离原因", "隔离时间"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认隔离": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    def isolate_task(self, task_ref: str, reason: str, release_condition: str = "") -> dict[str, Any]:
        """将重试超限的任务移入隔离队列。"""
        now = int(time.time())
        # 检查是否已在隔离中
        existing = [
            q for q in store.rows(self.MODULE)
            if str(q.get("任务编号")) == task_ref and q.get("status") == "已确认"
        ]
        if existing:
            return {"ok": False, "message": f"任务 {task_ref} 已在隔离队列中", "entry": existing[0]}
        with store.edit(self.MODULE):
            rows = store.rows(self.MODULE)
            entry = {
                "id": max((int(r.get("id", 0)) for r in rows), default=0) + 1,
                "任务编号": task_ref,
                "隔离原因": reason,
                "隔离时间": str(now),
                "释放条件": release_condition or "人工复核",
                "登记编号": f"QUAR-{task_ref}",
                "负责人": "system",
                "生效版本": "1.0",
                "附注": "重试超限自动隔离",
                "status": "已确认",
                "pending": False,
                "abnormal": True,
            }
            rows.append(entry)
            return {"ok": True, "entry": entry}

    def list_quarantined(self) -> list[dict[str, Any]]:
        """列出所有隔离中的任务。"""
        return [
            r for r in store.rows(self.MODULE)
            if r.get("status") == "已确认"
        ]
