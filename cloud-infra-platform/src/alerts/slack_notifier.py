"""
Slack Notifier
Sends alert notifications to a Slack webhook.
"""
from __future__ import annotations
import logging
import requests

logger = logging.getLogger(__name__)

SEVERITY_EMOJI = {
    "info": "ℹ️",
    "warning": "⚠️",
    "critical": "🚨",
}

SEVERITY_COLOR = {
    "info": "#36a64f",
    "warning": "#ffcc00",
    "critical": "#ff0000",
}


class SlackNotifier:
    def __init__(self, webhook_url: str):
        if not webhook_url:
            raise ValueError("Slack webhook URL is required.")
        self.webhook_url = webhook_url

    def send(self, alert) -> bool:
        """Send an alert to Slack as a formatted message."""
        emoji = SEVERITY_EMOJI.get(alert.severity.value, "🔔")
        color = SEVERITY_COLOR.get(alert.severity.value, "#cccccc")

        payload = {
            "attachments": [
                {
                    "color": color,
                    "title": f"{emoji} [{alert.severity.value.upper()}] {alert.title}",
                    "text": alert.message,
                    "fields": [
                        {"title": "Resource", "value": alert.resource_id, "short": True},
                        {"title": "Time", "value": alert.timestamp.strftime("%Y-%m-%d %H:%M UTC"), "short": True},
                    ],
                    "footer": "cimp · Cloud Infra Monitor",
                }
            ]
        }

        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Slack alert sent: %s", alert.alert_id)
            return True
        except requests.RequestException as exc:
            logger.error("Failed to send Slack alert: %s", exc)
            return False

    def test(self) -> bool:
        """Send a test message to verify the webhook."""
        payload = {"text": "✅ *cimp* — Slack notification test successful!"}
        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            return True
        except requests.RequestException as exc:
            logger.error("Slack test failed: %s", exc)
            return False
