"""阈值模板领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ThresholdService(BaseModuleService):
    MODULE = "threshold"
    ENTITY = "阈值模板"
    OPERATION_TERM = "确认模板"
    ACTION_HOLD = None
    LIST_FIELDS = ["模板名称", "适用规则", "正常范围", "告警级别", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["模板名称", "适用规则", "正常范围"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认模板": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
