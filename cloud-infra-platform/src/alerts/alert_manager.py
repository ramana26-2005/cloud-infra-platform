"""
Alert Manager
Evaluates thresholds and dispatches notifications to configured channels.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Callable

logger = logging.getLogger(__name__)


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Alert:
    alert_id: str
    title: str
    message: str
    severity: Severity
    resource_id: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    resolved: bool = False
    silenced_until: datetime | None = None

    def is_silenced(self) -> bool:
        if self.silenced_until and datetime.now(timezone.utc) < self.silenced_until:
            return True
        return False


class AlertManager:
    """Evaluate metrics against thresholds and fire notifications."""

    def __init__(self, config: dict):
        self.config = config
        self.thresholds = config.get("thresholds", {})
        self._active_alerts: dict[str, Alert] = {}
        self._notifiers: list[Callable[[Alert], None]] = []

    def register_notifier(self, notifier: Callable[[Alert], None]) -> None:
        """Register a notification callback (Slack, email, etc.)."""
        self._notifiers.append(notifier)

    def evaluate(self, resource_id: str, metric: str, value: float) -> Alert | None:
        """Check a metric value against configured thresholds."""
        threshold = self.thresholds.get(metric)
        if threshold is None:
            return None

        if value >= threshold:
            alert_id = f"{resource_id}:{metric}"
            if alert_id not in self._active_alerts:
                severity = Severity.CRITICAL if value >= threshold * 1.1 else Severity.WARNING
                alert = Alert(
                    alert_id=alert_id,
                    title=f"{metric} threshold breached",
                    message=f"{resource_id} — {metric} is {value:.1f}% (threshold: {threshold}%)",
                    severity=severity,
                    resource_id=resource_id,
                )
                self._active_alerts[alert_id] = alert
                self._dispatch(alert)
                return alert
        else:
            # Auto-resolve if previously active
            if (alert_id := f"{resource_id}:{metric}") in self._active_alerts:
                self._active_alerts[alert_id].resolved = True
                del self._active_alerts[alert_id]
                logger.info("Alert resolved: %s", alert_id)

        return None

    def _dispatch(self, alert: Alert) -> None:
        """Send alert to all registered notifiers."""
        if alert.is_silenced():
            logger.info("Alert %s is silenced, skipping dispatch.", alert.alert_id)
            return
        for notifier in self._notifiers:
            try:
                notifier(alert)
            except Exception as exc:
                logger.error("Notifier failed for alert %s: %s", alert.alert_id, exc)

    def silence(self, alert_id: str, until: datetime) -> bool:
        """Silence an active alert until a given time."""
        if alert_id in self._active_alerts:
            self._active_alerts[alert_id].silenced_until = until
            logger.info("Silenced alert %s until %s", alert_id, until)
            return True
        return False

    def active_alerts(self) -> list[Alert]:
        return list(self._active_alerts.values())
