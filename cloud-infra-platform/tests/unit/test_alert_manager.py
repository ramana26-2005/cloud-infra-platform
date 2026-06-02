"""Unit tests for AlertManager."""
import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))

from alerts.alert_manager import AlertManager, Severity


@pytest.fixture
def config():
    return {
        "thresholds": {
            "cpu_percent": 85,
            "memory_percent": 80,
            "disk_percent": 90,
        }
    }


@pytest.fixture
def manager(config):
    return AlertManager(config)


class TestAlertManagerEvaluate:
    def test_no_alert_below_threshold(self, manager):
        alert = manager.evaluate("i-123", "cpu_percent", 50.0)
        assert alert is None

    def test_alert_fired_above_threshold(self, manager):
        alert = manager.evaluate("i-123", "cpu_percent", 90.0)
        assert alert is not None
        assert alert.resource_id == "i-123"
        assert alert.severity in (Severity.WARNING, Severity.CRITICAL)

    def test_critical_severity_when_10pct_over(self, manager):
        # 85 * 1.1 = 93.5
        alert = manager.evaluate("i-123", "cpu_percent", 94.0)
        assert alert.severity == Severity.CRITICAL

    def test_warning_severity_at_threshold(self, manager):
        alert = manager.evaluate("i-123", "cpu_percent", 86.0)
        assert alert.severity == Severity.WARNING

    def test_notifier_called_on_new_alert(self, manager):
        notifier = MagicMock()
        manager.register_notifier(notifier)
        manager.evaluate("i-123", "cpu_percent", 90.0)
        notifier.assert_called_once()

    def test_alert_not_refired_if_already_active(self, manager):
        notifier = MagicMock()
        manager.register_notifier(notifier)
        manager.evaluate("i-123", "cpu_percent", 90.0)
        manager.evaluate("i-123", "cpu_percent", 92.0)
        assert notifier.call_count == 1  # only fired once

    def test_alert_auto_resolved(self, manager):
        manager.evaluate("i-123", "cpu_percent", 90.0)
        assert len(manager.active_alerts()) == 1
        manager.evaluate("i-123", "cpu_percent", 50.0)
        assert len(manager.active_alerts()) == 0

    def test_unknown_metric_returns_none(self, manager):
        alert = manager.evaluate("i-123", "unknown_metric", 999.0)
        assert alert is None


class TestAlertManagerSilence:
    def test_silence_suppresses_dispatch(self, manager):
        notifier = MagicMock()
        manager.register_notifier(notifier)
        manager.evaluate("i-999", "cpu_percent", 90.0)
        # Silence the alert
        alert = manager.active_alerts()[0]
        manager.silence(alert.alert_id, datetime.now(timezone.utc) + timedelta(hours=2))
        # Re-evaluate; notifier should not be called again (already active & silenced)
        notifier.reset_mock()
        manager._dispatch(alert)
        notifier.assert_not_called()
