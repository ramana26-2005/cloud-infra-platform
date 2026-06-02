# ☁️ Cloud Infrastructure Monitoring & Automation Platform

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)
![CLI](https://img.shields.io/badge/Interface-CLI-black?style=flat-square)

A Python-based CLI platform for **monitoring cloud infrastructure**, **automating remediation tasks**, and **alerting on anomalies** across AWS, GCP, and Azure environments — all from your terminal.

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [CLI Reference](#-cli-reference)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 **Multi-Cloud Monitoring** | Monitor resources across AWS, GCP, and Azure simultaneously |
| ⚡ **Automated Remediation** | Define rules to auto-fix common infra issues (restart, scale, snapshot) |
| 🚨 **Smart Alerting** | Threshold-based and anomaly alerts via Slack, email, or PagerDuty |
| 📊 **Resource Reporting** | Generate cost, utilization, and health reports as CSV or JSON |
| 🔒 **Secrets Management** | Integrates with AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault |
| 🕐 **Scheduled Jobs** | Cron-style task scheduler for recurring automation jobs |
| 📝 **Audit Logging** | Structured JSON logs for every action and remediation event |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                   CLI Layer                      │
│         (click-based command interface)          │
└────────────────────┬────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │      Core Engine        │
        │  monitors / automation  │
        │  alerts / scheduler     │
        └────┬──────────┬─────────┘
             │          │
    ┌─────────▼──┐  ┌───▼──────────┐
    │  Cloud      │  │  Notification │
    │  Providers  │  │  Channels     │
    │  AWS/GCP/AZ │  │  Slack/Email  │
    └─────────────┘  └──────────────┘
```

---

## 🚀 Installation

### Prerequisites

- Python 3.10+
- `pip` or `pipenv`
- Cloud provider credentials configured (AWS CLI, GCP SDK, Azure CLI)

### Clone & Install

```bash
git clone https://github.com/ramana26-2005/cloud-infra-platform.git
cd cloud-infra-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install CLI globally (editable mode)
pip install -e .
```

### Verify Installation

```bash
cimp --version
cimp --help
```

---

## ⚙️ Configuration

Copy the example config and edit it:

```bash
cp config/config.example.yaml config/config.yaml
```

```yaml
# config/config.yaml
platform:
  name: "my-infra-platform"
  log_level: "INFO"
  log_dir: "./logs"

cloud:
  aws:
    enabled: true
    regions: ["us-east-1", "eu-west-1"]
    profile: "default"
  gcp:
    enabled: false
    project_id: "your-gcp-project"
  azure:
    enabled: false
    subscription_id: "your-subscription-id"

alerts:
  slack:
    enabled: true
    webhook_url: "${SLACK_WEBHOOK_URL}"
  email:
    enabled: false
    smtp_host: "smtp.gmail.com"
    recipients: ["ops@yourcompany.com"]

thresholds:
  cpu_percent: 85
  memory_percent: 80
  disk_percent: 90
  cost_daily_usd: 500
```

Set secrets via environment variables:

```bash
export SLACK_WEBHOOK_URL="https://hooks.slack.com/..."
export AWS_PROFILE="prod"
```

---

## 🖥️ Usage

### Monitor Resources

```bash
# Monitor all enabled cloud resources
cimp monitor --all

# Monitor specific provider
cimp monitor --provider aws --region us-east-1

# Watch mode (continuous, 60s interval)
cimp monitor --all --watch --interval 60
```

### Run Automation Jobs

```bash
# List available automation rules
cimp automate list

# Run a specific automation rule
cimp automate run --rule restart-unhealthy-instances

# Dry run (preview without executing)
cimp automate run --rule scale-down-idle --dry-run
```

### Generate Reports

```bash
# Cost report for last 7 days
cimp report cost --days 7 --format csv --output ./reports/

# Utilization summary
cimp report utilization --provider aws --format json

# Full health report
cimp report health --all
```

### Manage Alerts

```bash
# Check current alert status
cimp alerts status

# Silence an alert for 2 hours
cimp alerts silence --id alert-001 --duration 2h

# Test notification channels
cimp alerts test --channel slack
```

---

## 📖 CLI Reference

```
cimp [OPTIONS] COMMAND [ARGS]

Commands:
  monitor     Monitor cloud resources and infrastructure health
  automate    Manage and run automation rules
  report      Generate infrastructure reports
  alerts      Manage alerts and notification channels
  config      View and validate platform configuration
  schedule    Manage scheduled automation jobs
  logs        View and query audit logs

Options:
  --version   Show version and exit
  --config    Path to config file (default: config/config.yaml)
  --verbose   Enable verbose/debug output
  --help      Show this message and exit
```

---

## 📁 Project Structure

```
cloud-infra-platform/
├── src/
│   ├── monitors/           # Cloud resource monitors
│   │   ├── aws_monitor.py
│   │   ├── gcp_monitor.py
│   │   └── azure_monitor.py
│   ├── automation/         # Remediation & automation rules
│   │   ├── rule_engine.py
│   │   └── actions.py
│   ├── alerts/             # Alert management
│   │   ├── alert_manager.py
│   │   ├── slack_notifier.py
│   │   └── email_notifier.py
│   └── utils/              # Shared utilities
│       ├── config_loader.py
│       ├── logger.py
│       └── scheduler.py
├── cli/
│   └── main.py             # Click CLI entrypoint
├── config/
│   ├── config.example.yaml
│   └── rules.example.yaml
├── tests/
│   ├── unit/
│   └── integration/
├── docs/
│   ├── setup.md
│   └── automation-rules.md
├── scripts/
│   ├── install.sh
│   └── run_tests.sh
├── requirements.txt
├── setup.py
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run only unit tests
python -m pytest tests/unit/
```

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch: `git checkout -b feat/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push to the branch: `git push origin feat/amazing-feature`
5. Open a Pull Request

Please follow [Conventional Commits](https://www.conventionalcommits.org/) for commit messages.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

> Built with ☁️ + 🐍 for platform and DevOps engineers who live in the terminal.
