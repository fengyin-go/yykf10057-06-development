"""异常明细领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用；
管道路由：anomaly(异常明细) ← 校验失败行记录。"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService
from app.store import store


class AnomalyService(BaseModuleService):
    MODULE = "anomaly"
    ENTITY = "异常明细"
    OPERATION_TERM = "确认异常"
    ACTION_HOLD = None
    LIST_FIELDS = ["报告编号", "行号", "字段名", "异常原因", "登记编号", "负责人", "生效版本", "附注"]
    REQUIRED_FIELDS = ["报告编号", "行号", "字段名"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认异常": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]

    def record_pipeline_anomalies(
        self, report_ref: str, rule_results: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """将管道执行失败行记录为异常明细。"""
        anomalies = []
        with store.edit(self.MODULE):
            rows = store.rows(self.MODULE)
            next_id = max((int(r.get("id", 0)) for r in rows), default=0) + 1
            for result in rule_results:
                if result.get("passed"):
                    continue
                for issue in result.get("issues", []):
                    anomaly = {
                        "id": next_id,
                        "报告编号": report_ref,
                        "行号": str(result.get("row_index", "")),
                        "字段名": issue.get("field", ""),
                        "异常原因": f"规则[{issue.get('rule_name','')}]校验失败: {issue.get('check_type','')}",
                        "登记编号": f"ANOM-{report_ref}-{next_id}",
                        "负责人": "pipeline",
                        "生效版本": "1.0",
                        "附注": "",
                        "status": "已确认",
                        "pending": False,
                        "abnormal": True,
                    }
                    anomalies.append(anomaly)
                    rows.append(anomaly)
                    next_id += 1
        return {"ok": True, "count": len(anomalies), "anomalies": anomalies}
