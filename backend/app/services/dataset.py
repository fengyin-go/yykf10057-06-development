"""数据集登记领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DatasetService(BaseModuleService):
    MODULE = "dataset"
    ENTITY = "数据集"
    OPERATION_TERM = "登记数据集"
    ACTION_HOLD = None
    LIST_FIELDS = ["数据集名称", "来源系统", "行数估计", "格式类型", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["数据集名称", "来源系统", "行数估计"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"登记数据集": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
