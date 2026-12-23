"""What is worth a message: compares each status with what was reported before."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .api import Service, worst
from .const import (
    EVENT_MAINTENANCE,
    EVENT_OUTAGE,
    EVENT_RESTORED,
    PROBLEM_STATES,
    STATE_MAINTENANCE,
    STATE_MAJOR_OUTAGE,
    STATE_OPERATIONAL,
    STATES,
)


@dataclass(kw_only=True)
class Known:
    """What is known about a service since it last worked."""

    state: str
    # The worst outage that was reported since then.
    outage: str | None = None
    since: str | None = None


class Reports:
    """Finds outages, maintenance and services that work again.

    A service seen for the first time is only learned. One without a status keeps what is known:
    no answer is neither an outage nor the end of one.
    """

    def __init__(self) -> None:
        """Start without knowing any service."""
        self._known: dict[str, Known] = {}

    def load(self, stored: Any, keys: tuple[str, ...]) -> None:
        """Restore the chosen services; any other is learned anew when it is chosen again."""
        for key, raw in (stored if isinstance(stored, dict) else {}).items():
            if key not in keys or not isinstance(raw, dict) or raw.get("state") not in STATES:
                continue
            outage, since = raw.get("outage"), raw.get("since")
            self._known[key] = Known(
                state=raw["state"],
                outage=outage if outage in PROBLEM_STATES else None,
                since=since if isinstance(since, str) else None,
            )

    def as_dict(self) -> dict[str, Any]:
        """What to store."""
        return {key: asdict(known) for key, known in self._known.items()}

    def update(self, services: list[Service], now: datetime) -> dict[str, list[dict[str, Any]]]:
        """The news by event type, each with the services it is about."""
        news: dict[str, list[dict[str, Any]]] = {}
        for service in services:
            if service.state is None:
                continue
            before = self._known.get(service.key)
            after = self._known[service.key] = _next(before, service, now)
            if before is not None and (event := _event(before, after)):
                news.setdefault(event, []).append(_describe(event, service, before, now))
        return news


def _next(before: Known | None, service: Service, now: datetime) -> Known:
    state = service.state
    assert state is not None
    if state == STATE_OPERATIONAL:
        return Known(state=state)
    outage = before.outage if before else None
    if state in PROBLEM_STATES:
        outage = worst([outage, state])
    since = (before.since if before else None) or service.since or now.isoformat()
    return Known(state=state, outage=outage, since=since)


def _event(before: Known, after: Known) -> str | None:
    if after.state == STATE_OPERATIONAL:
        return None if before.state == STATE_OPERATIONAL else EVENT_RESTORED
    if after.state == STATE_MAINTENANCE:
        return None if before.state == STATE_MAINTENANCE else EVENT_MAINTENANCE
    if before.outage is None:
        return EVENT_OUTAGE
    # Reported already; once more when it has become a major outage.
    worse = after.outage == STATE_MAJOR_OUTAGE and before.outage != STATE_MAJOR_OUTAGE
    return EVENT_OUTAGE if worse else None


def _describe(event: str, service: Service, before: Known, now: datetime) -> dict[str, Any]:
    result: dict[str, Any] = {
        "service": service.key,
        "state": service.state,
        "features": [feature.name for feature in service.affected],
    }
    if event == EVENT_RESTORED:
        result["previous"] = EVENT_OUTAGE if before.outage else EVENT_MAINTENANCE
        begin = dt_util.parse_datetime(before.since) if before.since else None
        if begin is not None and begin.tzinfo is not None:
            result["minutes"] = max(0, round((now - begin).total_seconds() / 60))
        return result
    incident = service.main_incident
    result["since"] = service.since
    result["estimated_end"] = incident.estimated_end if incident else None
    result["message"] = incident.message if incident else None
    return result
