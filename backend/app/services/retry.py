"""重试策略领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用；
管道路由：retry(重试策略) → 失败任务自动重试 → quarantine(隔离队列) 超限隔离。"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.store import store


class RetryService(BaseModuleService):
    MODULE = "retry"
    ENTITY = "重试策略"
    OPERATION_TERM = "确认策略"
    ACTION_HOLD = None
    LIST_FIELDS = ["失败类型", "最大重试", "退避秒数", "兜底动作", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["失败类型", "最大重试", "退避秒数"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认策略": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    def get_retry_policy(self, failure_type: str) -> dict[str, Any]:
        """获取针对失败类型的重试策略。"""
        rows = store.rows(self.MODULE)
        match = next(
            (r for r in rows if str(r.get("失败类型", "")) == failure_type), None
        )
        if match is None:
            match = next(
                (r for r in rows if str(r.get("失败类型", "")) == "default"), None
            )
        return {"found": match is not None, "policy": match}

    def assess_retry_viability(
        self, task_ref: str, failure_type: str = "validation_failure"
    ) -> dict[str, Any]:
        """评估任务是否需要重试以及是否已超出限制。"""
        policy_info = self.get_retry_policy(failure_type)
        policy = policy_info.get("policy") or {}
        max_retry = int(policy.get("最大重试", "3"))
        backoff = int(policy.get("退避秒数", "30"))
        fallback = policy.get("兜底动作", "quarantine")
        # 统计已有的重试次数
        existing_claims = [
            r for r in store.rows("claim")
            if str(r.get("任务编号")) == task_ref
        ]
        retry_count = len(existing_claims) - 1 if len(existing_claims) > 1 else 0
        exceeded = retry_count >= max_retry
        return {
            "task_ref": task_ref,
            "retry_count": max(retry_count, 0),
            "max_retry": max_retry,
            "exceeded": exceeded,
            "backoff_seconds": backoff,
            "fallback_action": fallback,
        }
