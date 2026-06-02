"""
Config Loader
Loads and validates YAML config files, resolving environment variable substitutions.
"""
from __future__ import annotations
import os
import re
import logging
import yaml

logger = logging.getLogger(__name__)

ENV_VAR_PATTERN = re.compile(r"\$\{([^}]+)\}")


def _resolve_env_vars(value: str) -> str:
    """Replace ${VAR_NAME} placeholders with environment variable values."""
    def replacer(match):
        var_name = match.group(1)
        resolved = os.environ.get(var_name)
        if resolved is None:
            logger.warning("Environment variable '%s' is not set.", var_name)
            return match.group(0)
        return resolved
    return ENV_VAR_PATTERN.sub(replacer, value)


def _resolve_dict(obj):
    """Recursively resolve env vars in nested dicts/lists."""
    if isinstance(obj, dict):
        return {k: _resolve_dict(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_dict(item) for item in obj]
    elif isinstance(obj, str):
        return _resolve_env_vars(obj)
    return obj


def load_config(path: str = "config/config.yaml") -> dict:
    """Load a YAML config file and resolve environment variable substitutions."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Config file not found: {path}\n"
            f"Copy config/config.example.yaml to {path} and edit it."
        )
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    config = _resolve_dict(raw)
    logger.info("Config loaded from: %s", path)
    return config


def validate_config(config: dict) -> list[str]:
    """Return a list of validation errors (empty = valid)."""
    errors = []
    required_keys = ["platform", "cloud", "alerts", "thresholds"]
    for key in required_keys:
        if key not in config:
            errors.append(f"Missing required top-level key: '{key}'")

    cloud = config.get("cloud", {})
    if not any(cloud.get(p, {}).get("enabled") for p in ("aws", "gcp", "azure")):
        errors.append("At least one cloud provider must be enabled.")

    return errors
