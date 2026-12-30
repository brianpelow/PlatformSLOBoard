"""Dynatrace SLO collector."""

from __future__ import annotations

import re
from typing import Any

import httpx

from sloboard.collectors import CollectorError
from sloboard.core.engine import classify_slo_status
from sloboard.models.slo import SLODefinition


class DynatraceCollector:
    """Collects evaluated SLOs from the Dynatrace Environment API v2."""

    def __init__(
        self,
        base_url: str,
        token: str,
        timeout: int = 30,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.transport = transport

    @property
    def source(self) -> str:
        return "dynatrace" if self.token and self.base_url else "sample"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Api-Token {self.token}", "Accept": "application/json"}

    def get_slos(self) -> list[SLODefinition]:
        """Retrieve all SLOs, evaluated."""
        if self.source == "sample":
            return _mock_slos()
        # Without evaluate=true Dynatrace returns -1 for every calculated value.
        # Evaluated pages hold at most 25 SLOs.
        params: dict[str, Any] = {"evaluate": "true", "pageSize": 25}
        slos: list[SLODefinition] = []
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                while True:
                    response = client.get(
                        f"{self.base_url}/api/v2/slo", headers=self._headers(), params=params
                    )
                    response.raise_for_status()
                    data = response.json()
                    slos += [_parse_slo(s) for s in data.get("slo", [])]
                    if not data.get("nextPageKey"):
                        return slos
                    params = {"nextPageKey": data["nextPageKey"]}
        except (httpx.HTTPError, ValueError, TypeError) as exc:
            raise CollectorError(f"Dynatrace could not be read: {exc}") from exc

    def get_slo_by_name(self, name: str) -> SLODefinition | None:
        """Get a single SLO by name."""
        return next((s for s in self.get_slos() if s.name.lower() == name.lower()), None)


_ENTITY = re.compile(r'entityName\.?\w*\(\s*"?([^")]+)|entityId\(\s*"?([^")]+)')


def _parse_slo(data: dict[str, Any]) -> SLODefinition:
    evaluated = float(data.get("evaluatedPercentage", -1))
    target = float(data.get("target", 99.9))
    # errorBudget is in percentage points above the target. Convert it to the
    # share of the whole budget (100 - target) that is left.
    allowance = 100.0 - target
    remaining = float(data.get("errorBudget", 0)) / allowance * 100 if allowance > 0 else 0.0
    remaining = max(0.0, min(100.0, remaining))
    burn = float((data.get("errorBudgetBurnRate") or {}).get("burnRateValue") or 0)
    status = (
        "unknown" if evaluated < 0 else classify_slo_status(evaluated, target, remaining, burn)
    )
    entity = _ENTITY.search(data.get("filter", ""))
    return SLODefinition(
        name=data.get("name", ""),
        service=(entity.group(1) or entity.group(2)) if entity else "unknown",
        target=target,
        evaluated_percentage=round(evaluated, 4),
        error_budget_remaining=round(remaining, 2),
        burn_rate=round(burn, 2),
        status=status,
    )


def _mock_slos() -> list[SLODefinition]:
    return [
        SLODefinition(
            name="Payments API Availability",
            service="payments-service",
            target=99.9,
            evaluated_percentage=99.942,
            error_budget_remaining=42.0,
            burn_rate=0.8,
            status="healthy",
        ),
        SLODefinition(
            name="Payments API Latency P99",
            service="payments-service",
            target=99.5,
            evaluated_percentage=99.59,
            error_budget_remaining=18.0,
            burn_rate=2.1,
            status="warning",
        ),
        SLODefinition(
            name="FX Rate Service Availability",
            service="fx-rate-service",
            target=99.9,
            evaluated_percentage=99.902,
            error_budget_remaining=2.0,
            burn_rate=3.8,
            status="critical",
        ),
        SLODefinition(
            name="Trading Engine Throughput",
            service="trading-engine",
            target=99.0,
            evaluated_percentage=99.55,
            error_budget_remaining=55.0,
            burn_rate=0.5,
            status="healthy",
        ),
        SLODefinition(
            name="Audit Service Availability",
            service="audit-service",
            target=99.99,
            evaluated_percentage=99.993,
            error_budget_remaining=30.0,
            burn_rate=0.7,
            status="healthy",
        ),
        SLODefinition(
            name="Auth Service Latency P95",
            service="auth-service",
            target=99.5,
            evaluated_percentage=98.90,
            error_budget_remaining=0.0,
            burn_rate=12.5,
            status="breached",
        ),
    ]
