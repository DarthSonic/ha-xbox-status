"""Constants of the Xbox Status integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "xbox_status"

CONF_SERVICES: Final = "services"
CONF_DASHBOARD: Final = "dashboard"
DEFAULT_DASHBOARD: Final = True

# Microsoft's status page reads the status again after the same time.
SCAN_INTERVAL: Final = timedelta(minutes=5)

# The services by Microsoft's category id, in the order of the status page. The keys name the
# entities and stand in the options, the events and the blueprint.
SERVICES: Final[dict[int, str]] = {
    23: "account",
    13: "safety",
    22: "store",
    24: "social",
    21: "sharing",
    20: "devices",
    25: "multiplayer",
    14: "cloud_gaming",
    26: "support",
    16: "games",
    15: "apps",
}
SERVICE_KEYS: Final[tuple[str, ...]] = tuple(SERVICES.values())

STATE_OPERATIONAL: Final = "operational"
STATE_LIMITED: Final = "limited"
# An outage for which Microsoft gives no level of impact.
STATE_DISRUPTED: Final = "disrupted"
STATE_MAJOR_OUTAGE: Final = "major_outage"
STATE_MAINTENANCE: Final = "maintenance"
STATES: Final = [
    STATE_OPERATIONAL,
    STATE_LIMITED,
    STATE_DISRUPTED,
    STATE_MAJOR_OUTAGE,
    STATE_MAINTENANCE,
]
PROBLEM_STATES: Final = (STATE_LIMITED, STATE_DISRUPTED, STATE_MAJOR_OUTAGE)

OVERALL_KEY: Final = "overall"
PROBLEM_KEY: Final = "problem"
REPORTS_KEY: Final = "reports"

# What the event entity reports.
EVENT_OUTAGE: Final = "outage"
EVENT_MAINTENANCE: Final = "maintenance"
EVENT_RESTORED: Final = "restored"
EVENT_TYPES: Final = [EVENT_OUTAGE, EVENT_MAINTENANCE, EVENT_RESTORED]

STORE_VERSION: Final = 1

# Full locales for Home Assistant's languages. The service translates the names of the features
# into these; it answers in English for a locale it does not know.
LOCALES: Final[dict[str, str]] = {
    "cs": "cs-CZ",
    "da": "da-DK",
    "de": "de-DE",
    "el": "el-GR",
    "en": "en-US",
    "en-gb": "en-GB",
    "es": "es-ES",
    "es-419": "es-MX",
    "fi": "fi-FI",
    "fr": "fr-FR",
    "hu": "hu-HU",
    "it": "it-IT",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "nb": "nb-NO",
    "nl": "nl-NL",
    "pl": "pl-PL",
    "pt": "pt-PT",
    "pt-br": "pt-BR",
    "ru": "ru-RU",
    "sk": "sk-SK",
    "sv": "sv-SE",
    "tr": "tr-TR",
    "zh-hans": "zh-CN",
    "zh-hant": "zh-TW",
}

STRATEGY_URL: Final = "/xbox_status_frontend"
STRATEGY_FILE: Final = "xbox-status-strategy.js"
# The footer of the dashboard, a file of the template.
SUPPORT_FILE: Final = "support-footer.js"
STRATEGY_TYPE: Final = "custom:xbox-status"
# The dashboard in the sidebar, at the address the dialog for a new one suggests, too.
DASHBOARD_PATH: Final = "xbox-status"
DASHBOARD_TITLE: Final = "Xbox Status"
DASHBOARD_ICON: Final = "mdi:lan-check"
