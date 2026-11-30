from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from sk_ta_perf.thresholds import Thresholds, k6_options, load, locust_args, passed

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("stage", ["local", "ci", "stg", "prod"])
def test_every_stage_loads(stage: str) -> None:
    t = load(stage, ROOT / "thresholds")
    assert t.users >= 1
    assert t.enabled is (stage != "prod")


def test_stg_is_stricter_than_ci() -> None:
    ci, stg = load("ci", ROOT / "thresholds"), load("stg", ROOT / "thresholds")
    assert stg.p95_ms <= ci.p95_ms
    assert stg.users > ci.users


def test_tool_arguments() -> None:
    t = Thresholds(enabled=True, users=20, duration_seconds=60, p95_ms=300, max_error_rate=0.01)
    assert k6_options(t)["thresholds"] == {"http_req_duration": ["p(95)<300"], "http_req_failed": ["rate<0.01"]}
    assert locust_args(t)[:3] == ["--headless", "--users", "20"]
    assert passed(250, 0.0, t)
    assert not passed(350, 0.0, t)


def test_validation() -> None:
    with pytest.raises(ValidationError):
        Thresholds(enabled=True, users=0, duration_seconds=60, p95_ms=300, max_error_rate=0.01)
