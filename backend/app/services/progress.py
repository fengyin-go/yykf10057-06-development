"""执行进度领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用；
管道路由：progress(执行进度) 实时反映任务状态。"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.store import store


class ProgressService(BaseModuleService):
    MODULE = "progress"
    ENTITY = "执行进度"
    OPERATION_TERM = "登记进度"
    ACTION_HOLD = None
    LIST_FIELDS = ["任务编号", "已处理行", "当前阶段", "完成率", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["任务编号", "已处理行", "当前阶段"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"登记进度": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    STAGES = ["task_submitted", "claim_acquired", "rules_executing", "report_generating", "completed", "failed"]

    def update_pipeline_progress(
        self, task_ref: str, stage: str, processed: int, total: int
    ) -> dict[str, Any]:
        """更新管道执行进度。"""
        percentage = round(processed / total * 100, 1) if total > 0 else 0
        existing = next(
            (p for p in store.rows(self.MODULE) if str(p.get("任务编号")) == task_ref), None
        )
        if existing:
            with store.edit(self.MODULE):
                for row in store.rows(self.MODULE):
                    if row.get("id") == existing.get("id"):
                        row["已处理行"] = str(processed)
                        row["当前阶段"] = stage
                        row["完成率"] = f"{percentage}%"
                        return {"ok": True, "progress": row}
        with store.edit(self.MODULE):
            rows = store.rows(self.MODULE)
            entry = {
                "id": max((int(r.get("id", 0)) for r in rows), default=0) + 1,
                "任务编号": task_ref,
                "已处理行": str(processed),
                "当前阶段": stage,
                "完成率": f"{percentage}%",
                "登记编号": f"PROG-{task_ref}",
                "负责人": "pipeline",
                "生效版本": "1.0",
                "附注": "",
                "status": "已确认",
                "pending": False,
                "abnormal": False,
            }
            rows.append(entry)
            return {"ok": True, "progress": entry}

    def get_task_stage(self, task_ref: str) -> dict[str, Any]:
        """获取任务当前执行阶段。"""
        entry = next(
            (p for p in store.rows(self.MODULE) if str(p.get("任务编号")) == task_ref), None
        )
        if entry is None:
            return {"task_ref": task_ref, "stage": "unknown", "found": False}
        return {"task_ref": task_ref, "stage": entry.get("当前阶段"), "processed": entry.get("已处理行"), "rate": entry.get("完成率"), "found": True}
