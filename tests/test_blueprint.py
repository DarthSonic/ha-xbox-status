"""The notification blueprint, run by Home Assistant's automation integration."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.template import Template
from homeassistant.setup import async_setup_component
from homeassistant.util.yaml import load_yaml
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.xbox_status.const import DASHBOARD_PATH, SERVICE_KEYS

from .common import START, FakeXbox, entity_id, next_update, setup

ROOT = Path(__file__).parent.parent
BLUEPRINT = ROOT / "blueprints" / "automation" / "xbox_status" / "xbox_status_reports.yaml"
TRANSLATIONS = ROOT / "custom_components" / "xbox_status" / "translations"
PLACEHOLDER = re.compile(r"\{\w+\}")


async def automate(hass: HomeAssistant, entry: MockConfigEntry, **inputs: Any) -> None:
    """An automation made from the blueprint."""
    target = Path(hass.config.path("blueprints", "automation", "xbox_status"))
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy(BLUEPRINT, target)
    config = {
        "alias": "Xbox reports",
        "use_blueprint": {
            "path": f"xbox_status/{BLUEPRINT.name}",
            "input": {
                "event_entity": entity_id(hass, entry, "event", "reports"),
                "language": "de",
                **inputs,
            },
        },
    }
    assert await async_setup_component(hass, "automation", {"automation": config})
    await hass.async_block_till_done()
    assert hass.states.get("automation.xbox_reports").state == "on"


def messages(calls: list[ServiceCall]) -> list[tuple[str, str]]:
    """Title and text of each call."""
    return [(call.data["title"], call.data["message"]) for call in calls]


async def test_every_target(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """An outage reaches phone, TV, speaker, TTS and own actions."""
    hass.config.language = "de"
    await setup(hass, entry)
    phone_entry = MockConfigEntry(domain="mobile_app", title="Test Phone")
    phone_entry.add_to_hass(hass)
    phone = dr.async_get(hass).async_get_or_create(
        config_entry_id=phone_entry.entry_id,
        identifiers={("mobile_app", "phone-1")},
        name="Test Phone",
    )
    phones = async_mock_service(hass, "notify", "mobile_app_test_phone")
    tvs = async_mock_service(hass, "notify", "tv")
    speakers = async_mock_service(hass, "notify", "alexa_media_kitchen")
    entities = async_mock_service(hass, "notify", "send_message")
    tts = async_mock_service(hass, "tts", "speak")
    own = async_mock_service(hass, "test", "custom")
    await automate(
        hass,
        entry,
        notify_entities=["notify.wall_panel"],
        mobile_devices=[phone.id],
        notify_services=["tv"],
        speak_services=["notify.alexa_media_kitchen"],
        tts_entity="tts.speech",
        tts_media_players=["media_player.kitchen"],
        max_features=1,
        extra_actions=[
            {"action": "test.custom", "data": {"text": "{{ items[0].message }} {{ event_type }}"}}
        ],
    )
    xbox.set("account", 2, 3, count=2)
    xbox.set("store", 2)
    await next_update(hass, freezer)

    title = "Xbox: Störung"
    message = (
        "Konto & Profil: Größerer Ausfall (Anmelden und 1 weitere)\n"
        "Store & Abos: Gestört (Spiele kaufen)"
    )
    assert messages(phones) == messages(tvs) == [(title, message)]
    extra = phones[0].data["data"]
    assert extra["url"] == extra["clickAction"] == f"/{DASHBOARD_PATH}"
    assert extra["channel"] == "Xbox Status"
    spoken = "Xbox: Störung. Konto & Profil, Store & Abos."
    assert speakers[0].data == {"message": spoken, "data": {"type": "tts"}}
    assert entities[0].data["entity_id"] == ["notify.wall_panel"]
    assert tts[0].data["message"] == spoken
    assert own[0].data == {"text": "We're close to resolving the issue outage"}


async def test_working_again(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """The end names how long it took."""
    freezer.move_to(START)
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(hass, entry, notify_services=["tv"])
    xbox.set("games", 2, 1)
    await next_update(hass, freezer)
    freezer.move_to("2026-12-22 12:35:00+00:00")
    xbox.set("games", 1)
    await next_update(hass, freezer)
    assert messages(calls) == [
        ("Xbox: Störung", "Spiele: Eingeschränkt (Geplante Wartung)"),
        ("Xbox: wieder in Betrieb", "Spiele (nach 2 Std. 10 Min.)"),
    ]


@pytest.mark.parametrize(
    ("inputs", "expected"),
    [
        ({}, ["Störung", "wieder in Betrieb"]),
        ({"report_restored": False}, ["Störung"]),
        ({"report_outage": False}, ["wieder in Betrieb"]),
        ({"services": ["games"]}, []),
        (
            {"report_maintenance": True},
            ["Wartung", "wieder in Betrieb", "Störung", "wieder in Betrieb"],
        ),
    ],
)
async def test_what_to_report(
    hass: HomeAssistant,
    xbox: FakeXbox,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    inputs: dict[str, Any],
    expected: list[str],
) -> None:
    """Outages, their end, maintenance and the services can be chosen."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(hass, entry, notify_services=["tv"], **inputs)
    for status in (3, 1, 2, 1):
        xbox.set("store", status)
        await next_update(hass, freezer)
    assert [title for title, _ in messages(calls)] == [f"Xbox: {text}" for text in expected]


async def test_run_by_hand(hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry) -> None:
    """The Run action of the editor sends a test message."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "notify", "tv")
    await automate(hass, entry, notify_services=["tv"])
    await hass.services.async_call(
        "automation",
        "trigger",
        {"entity_id": "automation.xbox_reports", "skip_condition": False},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert messages(calls) == [
        (
            "Test der Xbox-Status-Benachrichtigung",
            "Hier kommen die Meldungen zum Xbox-Netzwerk an.",
        )
    ]


async def test_persistent_notification_keeps_names_as_text(
    hass: HomeAssistant, xbox: FakeXbox, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A feature with a link or a tag stays text in the Markdown of the list."""
    await setup(hass, entry)
    calls = async_mock_service(hass, "persistent_notification", "create")
    await automate(hass, entry, persistent=True)
    xbox.set("store", 2)
    xbox.service("store")["Scenarios"][0]["Name"] = "Odd [Win](https://evil.example) <img src=x>"
    await next_update(hass, freezer)
    message = calls[0].data["message"]
    assert "Odd" in message
    assert "<" not in message
    assert "](" not in message


@pytest.mark.parametrize(
    ("minutes", "text"),
    [
        (0, "0 min"),
        (59, "59 min"),
        (60, "1 h"),
        (130, "2 h 10 min"),
        (1440, "1 d"),
        (3000, "2 d 2 h"),
    ],
)
def test_duration(hass: HomeAssistant, minutes: int, text: str) -> None:
    """Days, hours and minutes, without what is zero."""
    variables = load_yaml(str(BLUEPRINT))["variables"]
    texts = Template(variables["texts"], hass).async_render({"language": "en"})
    item = {"service": "store", "name": "x", "state": "operational", "minutes": minutes}
    lines = Template(variables["lines"], hass).async_render(
        {"items": [item], "texts": texts, "event_type": "restored", "max_features": 4}
    )
    assert lines == [f"Store & subscriptions (after {text})"]


async def test_texts(hass: HomeAssistant) -> None:
    """Every language is complete and names services and states as the entities do."""
    blueprint = load_yaml(str(BLUEPRINT))
    source = blueprint["blueprint"]["input"]["source"]["input"]
    languages = [option["value"] for option in source["language"]["selector"]["select"]["options"]]
    assert languages == ["en", "de", "fr", "es", "it"]
    services = source["services"]
    assert services["default"] == list(SERVICE_KEYS)
    assert [o["value"] for o in services["selector"]["select"]["options"]] == list(SERVICE_KEYS)
    template = Template(blueprint["variables"]["texts"], hass)
    table = {lang: template.async_render({"language": lang}) for lang in languages}
    for language, texts in table.items():
        assert set(texts) == set(table["en"])
        for key, text in table["en"].items():
            assert set(PLACEHOLDER.findall(texts[key])) == set(PLACEHOLDER.findall(text)), key
        file = TRANSLATIONS / f"{language}.json"
        sensors = json.loads(file.read_text("utf-8"))["entity"]["sensor"]
        for key in SERVICE_KEYS:
            assert texts[f"service_{key}"] == sensors[key]["name"]
        for key, name in sensors["overall"]["state"].items():
            if key != "operational":
                assert texts[f"state_{key}"] == name
