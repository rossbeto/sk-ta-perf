"""Thresholds per stage (``thresholds/<stage>.json``): typed, validated, and turned into tool arguments."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field


class Thresholds(BaseModel):
    enabled: bool
    users: int = Field(ge=1, le=10_000)
    duration_seconds: int = Field(ge=5, le=3600)
    p95_ms: int = Field(ge=1)
    max_error_rate: float = Field(ge=0, le=1)


def load(stage: str, folder: Path = Path("thresholds")) -> Thresholds:
    return Thresholds.model_validate(json.loads((folder / f"{stage}.json").read_text(encoding="utf-8")))


def k6_options(t: Thresholds) -> dict[str, object]:
    """The k6 ``options`` object (written to ``results/k6-options.json`` by ``make load``)."""
    return {
        "vus": t.users,
        "duration": f"{t.duration_seconds}s",
        "thresholds": {"http_req_duration": [f"p(95)<{t.p95_ms}"], "http_req_failed": [f"rate<{t.max_error_rate}"]},
    }


def locust_args(t: Thresholds) -> list[str]:
    return [
        "--headless",
        "--users",
        str(t.users),
        "--spawn-rate",
        str(max(1, t.users // 10)),
        "--run-time",
        f"{t.duration_seconds}s",
    ]


def passed(p95_ms: float, error_rate: float, t: Thresholds) -> bool:
    return p95_ms < t.p95_ms and error_rate <= t.max_error_rate
