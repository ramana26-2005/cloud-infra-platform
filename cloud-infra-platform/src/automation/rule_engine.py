"""
Automation Rule Engine
Loads rules from config and executes remediation actions.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Rule:
    rule_id: str
    description: str
    trigger: dict[str, Any]
    action: str
    action_params: dict[str, Any]
    enabled: bool = True


@dataclass
class ExecutionResult:
    rule_id: str
    success: bool
    dry_run: bool
    message: str
    affected_resources: list[str]


class RuleEngine:
    """Load rules from config and execute matching remediation actions."""

    SUPPORTED_ACTIONS = {
        "restart_instance",
        "stop_instance",
        "scale_down",
        "take_snapshot",
        "send_alert",
        "run_script",
    }

    def __init__(self, config: dict):
        self.config = config
        self.rules: dict[str, Rule] = {}
        self._load_rules()

    def _load_rules(self) -> None:
        """Load rules from configuration."""
        raw_rules = self.config.get("rules", [])
        for raw in raw_rules:
            rule = Rule(
                rule_id=raw["id"],
                description=raw.get("description", ""),
                trigger=raw.get("trigger", {}),
                action=raw.get("action", ""),
                action_params=raw.get("params", {}),
                enabled=raw.get("enabled", True),
            )
            self.rules[rule.rule_id] = rule
        logger.info("Loaded %d automation rules.", len(self.rules))

    def list_rules(self) -> list[Rule]:
        return list(self.rules.values())

    def execute(self, rule_id: str, dry_run: bool = False) -> ExecutionResult:
        """Execute a rule by ID."""
        if rule_id not in self.rules:
            return ExecutionResult(
                rule_id=rule_id,
                success=False,
                dry_run=dry_run,
                message=f"Rule '{rule_id}' not found.",
                affected_resources=[],
            )

        rule = self.rules[rule_id]
        if not rule.enabled:
            return ExecutionResult(
                rule_id=rule_id,
                success=False,
                dry_run=dry_run,
                message=f"Rule '{rule_id}' is disabled.",
                affected_resources=[],
            )

        if rule.action not in self.SUPPORTED_ACTIONS:
            return ExecutionResult(
                rule_id=rule_id,
                success=False,
                dry_run=dry_run,
                message=f"Unsupported action: '{rule.action}'",
                affected_resources=[],
            )

        logger.info("%s rule '%s' (action=%s)", "DRY RUN:" if dry_run else "Executing", rule_id, rule.action)

        if dry_run:
            return ExecutionResult(
                rule_id=rule_id,
                success=True,
                dry_run=True,
                message=f"[DRY RUN] Would execute action '{rule.action}' with params {rule.action_params}",
                affected_resources=[],
            )

        # TODO: dispatch to src.automation.actions based on rule.action
        return ExecutionResult(
            rule_id=rule_id,
            success=True,
            dry_run=False,
            message=f"Action '{rule.action}' executed successfully.",
            affected_resources=[],  # populated by action handler
        )
