# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/PlatformSLOBoard/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

Serves a dashboard with no login of its own, so it listens on localhost by default. Put it behind an authenticating proxy before setting `SLO_HOST` to anything else. Tokens for Dynatrace and PagerDuty should be read-only.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
