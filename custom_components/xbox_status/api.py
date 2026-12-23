"""Client for the Xbox network status, as Microsoft's own status page reads it.

The page https://support.xbox.com/xbox-live-status loads one JSON document per market and
language. It lists categories (called services here), each with its features, and per feature the
incidents. The interface is not documented; the numbers below come from the code of the page.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import aiohttp

from .const import (
    LOCALES,
    SERVICES,
    STATE_DISRUPTED,
    STATE_LIMITED,
    STATE_MAINTENANCE,
    STATE_MAJOR_OUTAGE,
    STATE_OPERATIONAL,
)

STATUS_URL = "https://xnotify.xboxlive.com/servicestatusv6"
RETRIES = 3
TIMEOUT = aiohttp.ClientTimeout(total=30)
HEADERS = {"User-Agent": "HomeAssistant-XboxStatus", "Accept": "application/json"}

# Status.Id of a category, a feature and an incident; 0 is unknown.
_NONE = 1
_IMPACTED = 2
_MAINTENANCE = 3
# LevelOfImpact.Id of an incident: 1 low, 2 medium, 3 high.
_HIGH = 3

# Names Microsoft translated wrongly in some languages (Discord is "Zwietracht" in German).
_FEATURE_NAMES = {37893: "Discord"}

# A text from the service longer than this is cut.
_MAX_TEXT = 500


class XboxStatusError(Exception):
    """The service could not be read."""


@dataclass(frozen=True, kw_only=True)
class Incident:
    """Something Microsoft reports about one feature."""

    state: str
    since: str | None = None
    estimated_end: str | None = None
    message: str | None = None
    devices: tuple[str, ...] = ()


@dataclass(frozen=True, kw_only=True)
class Feature:
    """One thing a service does, such as signing in."""

    name: str
    state: str | None
    incidents: tuple[Incident, ...] = ()


@dataclass(frozen=True, kw_only=True)
class Service:
    """A service, with the worst state of its features; None when Microsoft gives none."""

    key: str
    state: str | None
    features: tuple[Feature, ...] = ()

    @property
    def is_affected(self) -> bool:
        """Whether there is an outage or maintenance."""
        return self.state not in (None, STATE_OPERATIONAL)

    @property
    def affected(self) -> list[Feature]:
        """The features that do not work as they should."""
        return [f for f in self.features if f.state not in (None, STATE_OPERATIONAL)]

    @property
    def main_incident(self) -> Incident | None:
        """The worst incident, the first one of several."""
        incidents = [i for feature in self.affected for i in feature.incidents]
        return max(incidents, key=lambda i: _ORDER.index(i.state), default=None)

    @property
    def since(self) -> str | None:
        """When the first of the incidents began."""
        begins = [i.since for f in self.affected for i in f.incidents if i.since]
        return min(begins, default=None)


@dataclass(frozen=True, kw_only=True)
class NetworkStatus:
    """The answer of the service."""

    updated: str | None = None
    services: dict[str, Service] = field(default_factory=dict)
    # Categories this version does not know, for the log and the diagnostics.
    unknown: tuple[str, ...] = ()


def locale_for(language: str | None) -> str:
    """The locale to ask for; the service only knows full ones and answers others in English."""
    tag = (language or "en").replace("_", "-")
    base = tag.split("-")[0].lower()
    return LOCALES.get(tag.lower()) or LOCALES.get(base) or LOCALES["en"]


def _dicts(value: Any) -> Iterator[dict[str, Any]]:
    """The objects of a list; anything else is skipped."""
    if isinstance(value, list):
        yield from (item for item in value if isinstance(item, dict))


def _id(value: Any) -> int | None:
    """The Id of an object such as {"Name": "Impacted", "Id": 2}."""
    number = value.get("Id") if isinstance(value, dict) else None
    return number if isinstance(number, int) and not isinstance(number, bool) else None


def _text(value: Any) -> str | None:
    """A text of the service, or None when it is empty or something else."""
    if not isinstance(value, str) or not (text := " ".join(value.split())):
        return None
    return text if len(text) <= _MAX_TEXT else f"{text[: _MAX_TEXT - 1]}…"


def _time(value: Any) -> str | None:
    """A time as UTC in one form, so that times compare as text; None when it is none."""
    if not isinstance(value, str):
        return None
    try:
        moment = datetime.fromisoformat(value.strip())
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    try:
        return moment.astimezone(UTC).replace(microsecond=0).isoformat()
    except OverflowError:
        return None


def _incident(raw: dict[str, Any], devices: dict[int, str], feature_status: int | None) -> Incident:
    """An incident. The level of impact is missing in some answers."""
    status = _id(raw.get("Status")) or feature_status
    level = _id(raw.get("LevelOfImpact")) or 0
    if status == _MAINTENANCE:
        state = STATE_MAINTENANCE
    elif level >= _HIGH:
        state = STATE_MAJOR_OUTAGE
    else:
        state = STATE_LIMITED if level > 0 else STATE_DISRUPTED
    stage = raw.get("Stage")
    impacted = raw.get("ImpactedDevices")
    return Incident(
        state=state,
        since=_time(raw.get("Begin")),
        estimated_end=_time(raw.get("EstimatedEndTime")),
        message=_text(stage.get("Message")) if isinstance(stage, dict) else None,
        devices=tuple(
            devices[device]
            for device in (impacted if isinstance(impacted, list) else [])
            if isinstance(device, int) and device in devices
        ),
    )


def _feature(raw: dict[str, Any]) -> Feature | None:
    """A feature. Its status decides whether it works, the incidents how bad it is."""
    number = _id(raw)
    name = _FEATURE_NAMES.get(number or 0) or _text(raw.get("Name"))
    if name is None:
        return None
    status = _id(raw.get("Status"))
    if status not in (_IMPACTED, _MAINTENANCE):
        return Feature(name=name, state=STATE_OPERATIONAL if status == _NONE else None)
    devices = {
        key: text
        for device in _dicts(raw.get("Devices"))
        if (key := _id(device)) is not None and (text := _text(device.get("Name")))
    }
    incidents = tuple(_incident(item, devices, status) for item in _dicts(raw.get("Incidents")))
    if status == _MAINTENANCE:
        state = STATE_MAINTENANCE
    else:
        state = worst([i.state for i in incidents if i.state != STATE_MAINTENANCE])
    return Feature(name=name, state=state or STATE_DISRUPTED, incidents=incidents)


def _service(key: str, raw: dict[str, Any]) -> Service:
    """A service, as bad as its worst feature or as the service itself says."""
    features = tuple(f for item in _dicts(raw.get("Scenarios")) if (f := _feature(item)))
    status = _id(raw.get("Status"))
    state = worst([f.state for f in features if f.state != STATE_OPERATIONAL])
    if status == _IMPACTED and state in (None, STATE_MAINTENANCE):
        state = STATE_DISRUPTED
    elif status == _MAINTENANCE and state is None:
        state = STATE_MAINTENANCE
    elif status == _NONE and state is None:
        state = STATE_OPERATIONAL
    return Service(key=key, state=state, features=features)


# From good to bad. An outage without a level counts as more than a limitation: it may be one.
_ORDER = (
    STATE_OPERATIONAL,
    STATE_MAINTENANCE,
    STATE_LIMITED,
    STATE_DISRUPTED,
    STATE_MAJOR_OUTAGE,
)


def worst(states: list[str | None]) -> str | None:
    """The worst of some states; None when none is known."""
    known = [state for state in states if state is not None]
    return max(known, key=_ORDER.index) if known else None


def parse_status(data: Any) -> NetworkStatus:
    """Read the answer. One without any known service is an error, not good news."""
    if not isinstance(data, dict):
        raise XboxStatusError("Unexpected response")
    services: dict[str, Service] = {}
    unknown: list[str] = []
    for part in ("CoreServices", "Titles"):
        for raw in _dicts(data.get(part)):
            number = _id(raw)
            key = SERVICES.get(number) if number is not None else None
            if key is None:
                unknown.append(f"{number} {_text(raw.get('Name'))}")
            else:
                services[key] = _service(key, raw)
    if not any(service.state for service in services.values()):
        raise XboxStatusError("Unexpected response: no service with a status")
    status = data.get("Status")
    overall = status.get("Overall") if isinstance(status, dict) else None
    return NetworkStatus(
        updated=_text(overall.get("LastUpdated")) if isinstance(overall, dict) else None,
        # In the order of const.SERVICES, whatever the answer's is.
        services={key: services[key] for key in SERVICES.values() if key in services},
        unknown=tuple(unknown),
    )


class XboxStatusClient:
    """Reads the Xbox network status for one market and language.

    Takes Home Assistant's aiohttp session (async_get_clientsession). It tries IPv6 and IPv4
    side by side, so a host with a dead IPv6 route does not wait minutes for a timeout, as
    libraries built on requests do.
    """

    def __init__(
        self, session: aiohttp.ClientSession, country: str | None, language: str | None
    ) -> None:
        """Create a client."""
        self._session = session
        self._url = f"{STATUS_URL}/{(country or 'US').upper()}/{locale_for(language)}"

    async def _request(self, url: str) -> Any:
        """Ask the service, with a few retries when it is busy or unreachable."""
        last_error: Exception | None = None
        for attempt in range(RETRIES):
            try:
                async with self._session.get(url, timeout=TIMEOUT, headers=HEADERS) as response:
                    if response.status >= 500 or response.status == 429:
                        last_error = XboxStatusError(f"{url} returned {response.status}")
                    else:
                        response.raise_for_status()
                        return await response.json(content_type=None)
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                last_error = err
            if attempt < RETRIES - 1:
                await asyncio.sleep(2**attempt)
        # Without the country and language at its end: the text is in the diagnostics.
        text = str(last_error).replace(url, STATUS_URL)
        raise XboxStatusError(text or type(last_error).__name__) from last_error

    async def async_get_status(self) -> NetworkStatus:
        """The status of all services."""
        return parse_status(await self._request(self._url))
