"""调度窗口领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class WindowService(BaseModuleService):
    MODULE = "window"
    ENTITY = "调度窗口"
    OPERATION_TERM = "确认窗口"
    ACTION_HOLD = None
    LIST_FIELDS = ["窗口名称", "开始时间", "结束时间", "并发上限", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["窗口名称", "开始时间", "结束时间"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认窗口": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
