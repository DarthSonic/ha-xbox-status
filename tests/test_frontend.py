"""The dashboard: views and HTML, made with Node.js from Home Assistant's own state."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.xbox_status.const import SERVICE_KEYS, STATES, STRATEGY_FILE, STRATEGY_URL

from .common import FakeXbox, setup

ROOT = Path(__file__).parent.parent
COMPONENT = ROOT / "custom_components" / "xbox_status"
STRATEGY = COMPONENT / "frontend" / STRATEGY_FILE
RUNNER = Path(__file__).parent / "frontend" / "render_strategy.mjs"
NODE = shutil.which("node")
EVIL = "<img src=x onerror=alert(1)>\"' & Co"

pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js is needed for the dashboard")


def snapshot(hass: HomeAssistant, language: str, clock: str) -> dict[str, Any]:
    """The parts of the frontend's hass object the dashboard reads."""
    return {
        "entities": {
            e.entity_id: {
                "entity_id": e.entity_id,
                "platform": e.platform,
                "translation_key": e.translation_key,
                "name": e.name or e.original_name,
            }
            for e in er.async_get(hass).entities.values()
        },
        "states": {
            s.entity_id: {"state": s.state, "attributes": dict(s.attributes)}
            for s in hass.states.async_all()
        },
        "locale": {"language": language, "time_format": clock, "time_zone": "server"},
        "config": {"time_zone": "Europe/Berlin"},
    }


async def render(
    hass: HomeAssistant, tmp_path: Path, language: str = "de", clock: str = "24", **more: Any
) -> dict[str, Any]:
    """Run the strategy and the builders on the current state."""
    path = tmp_path / "input.json"
    path.write_text(
        json.dumps({"hass": snapshot(hass, language, clock), **more}, default=str), "utf-8"
    )
    result = await hass.async_add_executor_job(
        lambda: subprocess.run(
            [str(NODE), str(RUNNER), str(STRATEGY), str(path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


class Tags(HTMLParser):
    """Collects tags, attributes and addresses; the text is what a reader sees."""

    def __init__(self, html: str) -> None:
        """Read the HTML."""
        super().__init__()
        self.tags: set[str] = set()
        self.names: set[str] = set()
        self.links: list[str] = []
        self.text = ""
        self.feed(html)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Note a tag."""
        self.tags.add(tag)
        self.names.update(name for name, _ in attrs)
        self.links.extend(value or "" for name, value in attrs if name in ("src", "href"))

    def handle_data(self, data: str) -> None:
        """Note the text."""
        self.text += data


async def test_all_good(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """One view with the overview, the services and the footer."""
    hass.config.language = "de"
    await setup(hass, entry)
    result = await render(hass, tmp_path)
    [view] = result["dashboard"]["views"]
    types = [card["type"] for section in view["sections"] for card in section["cards"]]
    assert types == [
        "custom:xbox-status-overview",
        "heading",
        "custom:xbox-status-services",
    ]
    assert {t.removeprefix("custom:") for t in types if ":" in t} <= set(result["elements"])
    # The links to support the project are the footer that Home Assistant keeps in sight.
    assert view["footer"]["card"] == {"type": "custom:xbox-status-support"}
    overview = Tags(result["overview"])
    assert "Alle Dienste sind in Betrieb" in overview.text
    assert overview.links == ["https://support.xbox.com/de-DE/xbox-live-status"]
    assert list(result["services"]) == list(SERVICE_KEYS)
    account = Tags(result["services"]["account"]).text
    assert "Konto & Profil" in account
    assert "In Betrieb · 3 Funktionen" in account
    assert "Anmelden" in account


async def test_outage(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """What is reported stands on top; features with the same report share one entry."""
    hass.config.language = "de"
    xbox.set("account", 2, 3, count=2)
    xbox.set("store", 3)
    await setup(hass, entry)
    result = await render(hass, tmp_path)
    assert result["overview"].startswith('<div class="hero major_outage">')
    assert result["overview"].count('class="incident"') == 2
    text = Tags(result["overview"]).text
    assert "Störung bei 1 Dienst" in text
    assert "Anmelden, Anmelden bei mehreren Geräten" in text
    assert "seit 22.12. 11:30" in text
    assert "We're close to resolving the issue" in text
    assert "XBOX Series X" in text
    assert "Wartung" in text
    account = Tags(result["services"]["account"]).text
    assert "Größerer Ausfall · 2 von 3 betroffen" in account


@pytest.mark.parametrize(
    ("status", "headline"), [(2, "Problems with 11 services"), (3, "Maintenance of 11 services")]
)
async def test_everything_affected(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    tmp_path: Path,
    status: int,
    headline: str,
) -> None:
    """The number of services, in the language of the user."""
    for key in SERVICE_KEYS:
        xbox.set(key, status)
    await setup(hass, entry)
    assert headline in Tags((await render(hass, tmp_path, "en"))["overview"]).text


async def test_no_answer_is_not_all_good(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Without a status, also of a part, the dashboard does not say that all is well."""
    titles = xbox.data["Titles"]
    xbox.data["Titles"] = []
    await setup(hass, entry)
    result = await render(hass, tmp_path)
    assert "nennt Microsoft keinen Status" in Tags(result["overview"]).text
    assert "Unbekannt" in Tags(result["services"]["games"]).text

    xbox.data["Titles"] = titles
    xbox.down = True
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    result = await render(hass, tmp_path)
    text = Tags(result["overview"]).text
    assert "Der Status lässt sich gerade nicht abrufen" in text
    assert "in Betrieb" not in text


async def test_options_and_no_entities(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Without the integration a hint; title and footer can be changed."""
    result = await render(hass, tmp_path)
    assert "config_flow_start" in json.dumps(result["dashboard"])
    await setup(hass, entry)
    config = {"title": "Mine", "sponsor": False}
    dashboard = (await render(hass, tmp_path, config=config))["dashboard"]
    assert dashboard["title"] == "Mine"
    assert "footer" not in dashboard["views"][0]
    assert "support" not in json.dumps(dashboard)


async def test_text_of_microsoft_stays_text(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Features, devices and messages cannot add tags, attributes or scripts."""
    xbox.set("account", 2, 3, count=2)
    features = xbox.service("account")["Scenarios"]
    for feature in features:
        feature["Name"] = EVIL
        for device in feature["Devices"]:
            device["Name"] = EVIL
        for item in feature["Incidents"]:
            item["Stage"]["Message"] = EVIL
    features[1]["Incidents"] = []
    await setup(hass, entry)
    registry = er.async_get(hass)
    sensor = registry.async_get_entity_id("sensor", "xbox_status", f"{entry.entry_id}_account")
    registry.async_update_entity(sensor, name=EVIL)
    await hass.async_block_till_done()
    result = await render(hass, tmp_path)
    pages = [result["overview"], *result["services"].values()]
    assert Tags(pages[0]).text.count(EVIL) >= 4
    known_tags = {
        *("a", "button", "details", "div", "h2", "h3", "ha-icon", "header", "li", "p", "path"),
        *("section", "small", "span", "summary", "svg", "ul"),
    }
    for page in pages:
        seen = Tags(page)
        assert seen.tags <= known_tags
        assert not {name for name in seen.names if name.startswith("on")}
        assert all(link.startswith("https://") for link in seen.links)


async def test_times(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Today only the time, in the time zone of the server when the user chose it."""
    await setup(hass, entry)
    now = "2026-12-22T22:30:00Z"
    times = [["2026-12-22T10:30:00Z", now], ["2026-12-22T23:30:00Z", now], ["x", now], [None, now]]
    result = await render(hass, tmp_path, times=times)
    assert result["times"] == ["11:30", "23.12. 00:30", "", ""]
    result = await render(hass, tmp_path, times=[["2026-12-22T12:05:00Z", now]], clock="12")
    assert re.fullmatch(r"1:05\sPM", result["times"][0])


def flatten(tree: Any, prefix: str = "") -> dict[str, str]:
    """Texts by their dotted keys."""
    if not isinstance(tree, dict):
        return {prefix: str(tree)}
    return {k: v for key, x in tree.items() for k, v in flatten(x, f"{prefix}.{key}").items()}


async def test_texts(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, tmp_path: Path
) -> None:
    """Every language has the same texts, and names the states as the entities do."""
    result = await render(hass, tmp_path)
    assert result["keys"] == list(SERVICE_KEYS)
    assert result["states"] == [*STATES, "unknown"]
    tables = result["texts"]
    assert set(tables) == {"en", "de", "fr", "es", "it"}
    english = flatten(tables["en"])
    for language, table in tables.items():
        other = flatten(table)
        assert list(other) == list(english)
        for key, text in english.items():
            assert set(re.findall(r"\{\w+\}", other[key])) == set(re.findall(r"\{\w+\}", text)), key
        file = COMPONENT / "translations" / f"{language}.json"
        states = json.loads(file.read_text("utf-8"))["entity"]["sensor"]["overall"]["state"]
        assert {key: table["state"][key] for key in STATES} == states


async def test_file_is_served(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    """The browser gets the file, with a hash in its address, and nothing else of the folder."""
    assert await async_setup_component(hass, "http", {})
    hass.config.components.add("frontend")
    hass.data["frontend_extra_module_url"] = urls = set()
    await setup(hass, entry)
    client = await hass_client_no_auth()
    assert (await client.get(f"{STRATEGY_URL}/{STRATEGY_FILE}")).status == 200
    assert (await client.get(f"{STRATEGY_URL}/../manifest.json")).status == 404
    assert any(re.search(r"\.js\?v=[\d.]+-[0-9a-f]{10}$", str(url)) for url in urls)
