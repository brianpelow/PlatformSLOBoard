# PlatformSLOBoard

> Executive-grade platform SLO dashboard aggregating PagerDuty and Dynatrace reliability signals.

![CI](https://github.com/brianpelow/PlatformSLOBoard/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)

## Overview

`PlatformSLOBoard` is a FastAPI service that aggregates SLO data from Dynatrace
and incident data from PagerDuty into a single executive-grade reliability
dashboard. It computes error budget burn rates, classifies SLO health status,
and generates AI-powered reliability narratives for leadership reporting.

Built for platform and SRE teams in regulated financial services and
manufacturing where SLO compliance is a contractual and regulatory obligation.

## API endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Service health check |
| `GET /slos` | All SLOs with current status and burn rates |
| `GET /slos/{name}` | One SLO by name |
| `GET /services` | Service reliability overview |
| `GET /services/{name}/reliability` | Per-service reliability score |
| `GET /summary` | Executive reliability summary with AI narrative |
| `GET /budget` | Error budget consumption across all SLOs |

## Quick start

```bash
pip install git+https://github.com/brianpelow/PlatformSLOBoard

export DYNATRACE_URL=https://your-env.live.dynatrace.com
export DYNATRACE_TOKEN=your_token
export PAGERDUTY_TOKEN=your_token

platform-slo-board
# API available at http://localhost:8000
```

## Where the numbers come from

Without `DYNATRACE_URL` and `DYNATRACE_TOKEN` the service runs on sample data and every list response says `"source": "sample"`. With them, a failed read returns HTTP 502. Sample data never stands in for a failed read.

An SLO is `breached` when its evaluated percentage is below target, `critical` at a burn rate of 10 or 2% of budget left, `warning` at a burn rate of 2 or 20% left, and `healthy` otherwise. The service has no authentication, so it binds to localhost by default. Put it behind a proxy that authenticates before you expose it.

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `DYNATRACE_URL` | Dynatrace environment URL | No |
| `DYNATRACE_TOKEN` | Dynatrace API token | No |
| `PAGERDUTY_TOKEN` | PagerDuty API token | No |
| `OPENROUTER_API_KEY` | Lets a model write the summary prose | No |
| `SLO_HOST` | Bind address, default `127.0.0.1` | No |
| `SLO_INDUSTRY` | Industry context | No |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache 2.0 — see [LICENSE](LICENSE).