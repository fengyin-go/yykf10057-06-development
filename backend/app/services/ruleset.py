"""规则集编排领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用；
管道路由：编排 rule 执行顺序，支持顺序执行与阻断策略。"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.store import store


class RulesetService(BaseModuleService):
    MODULE = "ruleset"
    ENTITY = "规则集"
    OPERATION_TERM = "确认规则集"
    ACTION_HOLD = None
    LIST_FIELDS = ["规则集名称", "包含规则", "执行顺序", "阻断策略", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["规则集名称", "包含规则", "执行顺序"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认规则集": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    def get_ruleset_pipeline(self, ruleset_id: int) -> dict[str, Any]:
        """返回规则集的已编排规则列表和执行顺序。"""
        entry = store.find(self.MODULE, ruleset_id)
        if entry is None:
            return {"ruleset_id": ruleset_id, "found": False}
        rule_names = str(entry.get("包含规则", "")).split(",")
        rules = []
        for name in rule_names:
            name = name.strip()
            if not name:
                continue
            match = next(
                (r for r in store.rows("rule") if str(r.get("规则名称", "")) == name), None
            )
            if match:
                rules.append(match)
        return {
            "ruleset": entry,
            "rules": rules,
            "execution_order": entry.get("执行顺序", "sequential"),
            "blocking_strategy": entry.get("阻断策略", "fail-fast"),
            "found": True,
        }
