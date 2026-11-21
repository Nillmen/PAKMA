"""
Package `pme.rules`: Dong co cham luat su kien khong code (No-code RuleEngine).
Khong import `gui/` (giao tiep widget qua duck-typing + WidgetWrapper).
"""
from pme.rules.action_executor import RuleActionContext, execute_actions
from pme.rules.rule_engine import RuleEngine

__all__ = ["RuleActionContext", "RuleEngine", "execute_actions"]

