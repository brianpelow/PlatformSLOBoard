"""Tests for Dynatrace and PagerDuty collectors."""

import httpx
import pytest

from sloboard.collectors import CollectorError
from sloboard.collectors.dynatrace import DynatraceCollector, _mock_slos
from sloboard.collectors.pagerduty import PagerDutyCollector, _mock_incidents
from sloboard.core.engine import classify_slo_status


def test_dynatrace_returns_mock_when_no_token() -> None:
    collector = DynatraceCollector(base_url="", token="")
    slos = collector.get_slos()
    assert len(slos) > 0


def test_mock_slos_have_valid_status() -> None:
    slos = _mock_slos()
    for slo in slos:
        assert slo.status in ("healthy", "warning", "critical", "breached")


def test_mock_slos_have_required_fields() -> None:
    slos = _mock_slos()
    for slo in slos:
        assert slo.name
        assert slo.service
        assert slo.target > 0


def test_pagerduty_returns_mock_when_no_token() -> None:
    collector = PagerDutyCollector(token="")
    incidents = collector.get_incidents()
    assert len(incidents) > 0


def test_mock_incidents_have_required_fields() -> None:
    incidents = _mock_incidents()
    for i in incidents:
        assert i.id
        assert i.title
        assert i.service


def test_incident_duration_resolved() -> None:
    incidents = _mock_incidents()
    resolved = [i for i in incidents if i.is_resolved]
    assert len(resolved) > 0
    for i in resolved:
        assert i.duration_hours > 0


def test_pagerduty_active_count() -> None:
    collector = PagerDutyCollector(token="")
    count = collector.get_active_count()
    assert isinstance(count, int)
    assert count >= 0


def test_failed_reads_raise() -> None:
    down = httpx.MockTransport(lambda request: httpx.Response(503))
    with pytest.raises(CollectorError):
        DynatraceCollector("https://dt.example.com", "t", transport=down).get_slos()
    with pytest.raises(CollectorError):
        PagerDutyCollector("t", transport=down).get_active_count()


def test_dynatrace_response_is_parsed_from_the_documented_fields() -> None:
    slo = {
        "name": "Payments",
        "target": 95,
        "evaluatedPercentage": 96.25,
        "errorBudget": 1.25,
        "errorBudgetBurnRate": {"burnRateValue": 1.25},
        "filter": 'type("SERVICE"),entityId("SERVICE-1")',
    }

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["evaluate"] == "true"
        return httpx.Response(200, json={"slo": [slo]})

    parsed = DynatraceCollector(
        "https://dt.example.com", "t", transport=httpx.MockTransport(handler)
    ).get_slos()[0]
    assert (parsed.service, parsed.error_budget_remaining, parsed.burn_rate, parsed.status) == (
        "SERVICE-1",
        25.0,
        1.25,
        "healthy",
    )


def test_sample_statuses_follow_the_published_rule() -> None:
    for s in _mock_slos():
        assert s.status == classify_slo_status(
            s.evaluated_percentage, s.target, s.error_budget_remaining, s.burn_rate
        ), s.name
