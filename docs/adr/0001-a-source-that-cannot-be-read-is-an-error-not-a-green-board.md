# ADR 0001: A source that cannot be read is an error, not a green board

**Status:** Accepted
**Date:** 2026-12-30

## Context

The dashboard fell back to sample data when Dynatrace or PagerDuty failed. During an outage, the moment it matters, it could show healthy numbers that belonged to nobody.

## Decision

1. With a token configured, a failed call returns 502 and names the source.
2. Without a token the board shows sample data, labelled as sample on every row.

## Consequences

The board is blank when its sources are down. That is accurate.
