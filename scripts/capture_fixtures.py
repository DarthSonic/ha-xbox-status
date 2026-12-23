"""Capture a small, trimmed answer of the Xbox network status as a test fixture.

Run it when Microsoft changes the answer, then re-run the tests:

    .venv/Scripts/python.exe -I scripts/capture_fixtures.py tests/fixtures

It keeps every service with its first features, and Discord, whose name is translated wrongly.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path
from typing import Any

URL = "https://xnotify.xboxlive.com/servicestatusv6/DE/de-DE"
FEATURES = 3
ALWAYS = {37893}  # Discord


def main(out: Path) -> None:
    request = urllib.request.Request(
        URL, headers={"User-Agent": "HomeAssistant-XboxStatus", "Accept": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data: dict[str, Any] = json.loads(response.read().decode("utf-8-sig"))
    data["Status"]["SelectedScenarios"] = None
    for service in [*data["CoreServices"], *data["Titles"]]:
        service["Scenarios"] = [
            feature
            for index, feature in enumerate(service["Scenarios"])
            if index < FEATURES or feature["Id"] in ALWAYS
        ]
        for feature in service["Scenarios"]:
            feature["Description"] = ""
    out.mkdir(parents=True, exist_ok=True)
    path = out / "status_de.json"
    text = json.dumps(data, indent=1, ensure_ascii=False)
    path.write_text(text + "\n", "utf-8", newline="\n")
    print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures"))
