"""
AWS Infrastructure Monitor
Polls EC2, RDS, Lambda, and CloudWatch metrics.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class ResourceHealth:
    resource_id: str
    resource_type: str
    region: str
    status: str  # "healthy" | "degraded" | "unhealthy"
    metrics: dict[str, Any] = field(default_factory=dict)
    alerts: list[str] = field(default_factory=list)


class AWSMonitor:
    """Monitor AWS resources across one or more regions."""

    def __init__(self, config: dict, regions: list[str] | None = None):
        self.config = config
        self.regions = regions or config.get("cloud", {}).get("aws", {}).get("regions", ["us-east-1"])
        self._session = None  # boto3 session, lazily initialized

    def _get_session(self):
        """Return (or create) a boto3 session."""
        if self._session is None:
            try:
                import boto3
                profile = self.config.get("cloud", {}).get("aws", {}).get("profile", "default")
                self._session = boto3.Session(profile_name=profile)
            except ImportError:
                raise RuntimeError("boto3 is not installed. Run: pip install boto3")
        return self._session

    # ── EC2 ──────────────────────────────────────────────────────────────────

    def check_ec2_instances(self, region: str) -> list[ResourceHealth]:
        """Return health status for all EC2 instances in a region."""
        session = self._get_session()
        ec2 = session.client("ec2", region_name=region)
        results: list[ResourceHealth] = []

        paginator = ec2.get_paginator("describe_instances")
        for page in paginator.paginate():
            for reservation in page["Reservations"]:
                for instance in reservation["Instances"]:
                    instance_id = instance["InstanceId"]
                    state = instance["State"]["Name"]
                    health = ResourceHealth(
                        resource_id=instance_id,
                        resource_type="ec2:instance",
                        region=region,
                        status="healthy" if state == "running" else "degraded",
                        metrics={"state": state, "type": instance.get("InstanceType")},
                    )
                    results.append(health)

        logger.info("Checked %d EC2 instances in %s", len(results), region)
        return results

    # ── CloudWatch ────────────────────────────────────────────────────────────

    def get_cpu_utilization(self, instance_id: str, region: str, period_minutes: int = 5) -> float | None:
        """Return average CPU utilization % for an EC2 instance."""
        from datetime import datetime, timezone, timedelta
        session = self._get_session()
        cw = session.client("cloudwatch", region_name=region)

        end = datetime.now(timezone.utc)
        start = end - timedelta(minutes=period_minutes)

        response = cw.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=start,
            EndTime=end,
            Period=period_minutes * 60,
            Statistics=["Average"],
        )
        datapoints = response.get("Datapoints", [])
        if not datapoints:
            return None
        return datapoints[-1]["Average"]

    # ── Main entrypoint ───────────────────────────────────────────────────────

    def run(self) -> list[ResourceHealth]:
        """Run all checks across all configured regions."""
        all_results: list[ResourceHealth] = []
        for region in self.regions:
            logger.info("Monitoring AWS region: %s", region)
            try:
                all_results.extend(self.check_ec2_instances(region))
                # TODO: add check_rds_instances, check_lambda_functions, check_elb_targets
            except Exception as exc:
                logger.error("Failed to monitor region %s: %s", region, exc)
        return all_results
