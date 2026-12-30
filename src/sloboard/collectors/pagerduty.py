"""PagerDuty incident collector for SLO correlation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from sloboard.collectors import CollectorError


@dataclass
class IncidentSummary:
    """Summary of a PagerDuty incident."""

    id: str
    title: str
    service: str
    status: str
    severity: str
    created_at: str
    resolved_at: str = ""

    @property
    def is_resolved(self) -> bool:
        return self.status == "resolved"

    @property
    def duration_hours(self) -> float:
        if not self.resolved_at or not self.created_at:
            return 0.0
        try:
            created = datetime.fromisoformat(self.created_at)
            resolved = datetime.fromisoformat(self.resolved_at)
        except ValueError:
            return 0.0
        return round((resolved - created).total_seconds() / 3600, 2)


class PagerDutyCollector:
    """Collects incident data from PagerDuty."""

    BASE_URL = "https://api.pagerduty.com"

    def __init__(
        self, token: str, timeout: int = 30, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.token = token
        self.timeout = timeout
        self.transport = transport

    @property
    def source(self) -> str:
        return "pagerduty" if self.token else "sample"

    def _fetch(self, params: dict[str, Any]) -> list[IncidentSummary]:
        headers = {
            "Authorization": f"Token token={self.token}",
            "Accept": "application/vnd.pagerduty+json;version=2",
        }
        found: list[IncidentSummary] = []
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                for page in range(20):
                    response = client.get(
                        f"{self.BASE_URL}/incidents",
                        headers=headers,
                        params={**params, "limit": 100, "offset": page * 100},
                    )
                    response.raise_for_status()
                    data = response.json()
                    found += [_parse_incident(i) for i in data.get("incidents", [])]
                    if not data.get("more"):
                        break
        except (httpx.HTTPError, ValueError) as exc:
            raise CollectorError(f"PagerDuty could not be read: {exc}") from exc
        return found

    def get_incidents(self, lookback_days: int = 30) -> list[IncidentSummary]:
        """Retrieve incidents created in the lookback window."""
        if not self.token:
            return _mock_incidents()
        since = datetime.now(UTC) - timedelta(days=lookback_days)
        return self._fetch({"since": since.strftime("%Y-%m-%dT%H:%M:%SZ")})

    def get_active_count(self) -> int:
        """Count every open incident, however long it has been open."""
        if not self.token:
            return sum(1 for i in _mock_incidents() if not i.is_resolved)
        return len(
            self._fetch({"statuses[]": ["triggered", "acknowledged"], "date_range": "all"})
        )


def _parse_incident(data: dict[str, Any]) -> IncidentSummary:
    return IncidentSummary(
        id=data.get("id", ""),
        title=data.get("title", ""),
        service=data.get("service", {}).get("summary", ""),
        status=data.get("status", ""),
        severity=(data.get("priority") or {}).get("summary") or data.get("urgency", "unknown"),
        created_at=data.get("created_at", ""),
        resolved_at=data.get("resolved_at") or "",
    )


def _mock_incidents() -> list[IncidentSummary]:
    return [
        IncidentSummary(
            id="INC001",
            title="Auth service latency spike",
            service="auth-service",
            status="resolved",
            severity="high",
            created_at="2026-04-10T14:00:00Z",
            resolved_at="2026-04-10T15:45:00Z",
        ),
        IncidentSummary(
            id="INC002",
            title="FX rate feed degraded",
            service="fx-rate-service",
            status="resolved",
            severity="medium",
            created_at="2026-04-09T08:00:00Z",
            resolved_at="2026-04-09T09:30:00Z",
        ),
        IncidentSummary(
            id="INC003",
            title="Payment processing slow",
            service="payments-service",
            status="triggered",
            severity="high",
            created_at="2026-04-12T01:00:00Z",
            resolved_at="",
        ),
    ]
