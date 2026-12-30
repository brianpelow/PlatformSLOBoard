# Changelog

## [Unreleased]

## 2026-12-30

### Fixed
- Dynatrace and PagerDuty responses were parsed with field names those APIs do not use.
- A service exactly at its target was shown as breached.
- The model key was read from the wrong variable.

### Changed
- Listens on localhost by default.

### Added
- First architecture decision record: a source that cannot be read is an error, not a green board.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.1.0] - 2026-04-12

### Added
- FastAPI backend with SLO aggregation engine
- Dynatrace SLO collector
- PagerDuty incident collector
- Error budget burn rate calculator
- SLO status classification (healthy/warning/critical/breached)
- Executive summary endpoint with AI narrative
- REST API with /health, /slos, /services, /summary endpoints
- Nightly agent workflow