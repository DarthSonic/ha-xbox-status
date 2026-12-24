# Xbox Status für Home Assistant

[English](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.md) · **Deutsch** · [Français](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-xbox-status/blob/main/README.it.md)

Liegt es an deiner Konsole, oder ist das Xbox-Netzwerk gestört? Home Assistant zeigt, was Microsoft zu jedem
Dienst meldet, vom Anmelden bis zum Cloud-Gaming, und sagt dir, wenn etwas ausfällt und wenn es wieder läuft.

<!-- ha-marketplace:exclude-start -->
[![Öffne deine Home-Assistant-Instanz und dieses Repository im Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-xbox-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Öffne deine Home-Assistant-Instanz und richte Xbox Status ein.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=xbox_status)
[![Öffne deine Home-Assistant-Instanz und importiere den Blueprint für Benachrichtigungen.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-xbox-status%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fxbox_status%2Fxbox_status_reports.yaml)

![Das Dashboard bei einer Beispiel-Störung: was betroffen ist, seit wann und auf welchen Geräten, darunter alle elf Dienste mit ihrem Status](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/dashboard.jpg)

> [!TIP]
> **Kostenlos und Open Source.** Wenn dir die Integration nützt, kannst du ihre Entwicklung unterstützen, auf GitHub oder ohne Konto auf Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Kein Konto, kein API-Schlüssel, ein Klick.** Die Integration liest dieselben Daten wie die [Statusseite von Microsoft](https://support.xbox.com/xbox-live-status).
- **Ein Sensor je Dienst.** Konto, Store, Freunde, Multiplayer, Cloud-Gaming und mehr: elf Dienste, die betroffenen Funktionen stehen im Attribut. Du wählst, welche dich interessieren.
- **Wissen, wann es vorbei ist.** Ein Blueprint meldet Störungen und wenn der Dienst wieder läuft, mit der Dauer. Auf Wunsch auch Wartungen.
- **Benachrichtigungen überallhin.** Handys, Notify-Entitäten, Fernseher, Alexa, Sprachausgabe, dauerhafte Benachrichtigung oder eigene Aktionen.
- **Kein falscher Alarm.** Antwortet der Statusdienst von Microsoft nicht, ist das weder eine Störung noch ihr Ende. Ein Neustart von Home Assistant meldet nichts doppelt.
- **Dashboard inklusive.** Es steht gleich nach der Einrichtung in der Seitenleiste.
- **In fünf Sprachen.** Deutsch, Englisch, Französisch, Spanisch und Italienisch. Korrekturen sind willkommen, als [Issue](https://github.com/DarthSonic/ha-xbox-status/issues).

Braucht Home Assistant 2026.11 oder neuer.

**Ist das PlayStation Network gestört?** [PSN Status für Home Assistant](https://github.com/DarthSonic/ha-psn-status) zeigt den Status aller PSN-Dienste und meldet Störungen.

**Welche Spiele sind neu?** [Xbox Game Pass für Home Assistant](https://github.com/DarthSonic/ha-game-pass) und [PlayStation Plus für Home Assistant](https://github.com/DarthSonic/ha-playstation-plus) zeigen neue, angekündigte und entfernte Spiele.

## Installation

**Marketplace:** Nimm den ersten Knopf oben, oder öffne *Einstellungen → Marketplace* und füge
`https://github.com/DarthSonic/ha-xbox-status` als benutzerdefiniertes Repository vom Typ *Integration* hinzu. Der Marketplace
verlangt zuerst ein verbundenes GitHub-Konto. Dann *Xbox Status* installieren und Home
Assistant neu starten.

**Von Hand:** Kopiere `custom_components/xbox_status` in den Ordner `custom_components` deiner
Konfiguration und starte Home Assistant neu.

## Einrichtung

*Einstellungen → Geräte & Dienste → Integration hinzufügen → Xbox Status*, oder der zweite Knopf oben. Auszufüllen
gibt es nichts. *Konfigurieren* auf der Seite der Integration ändert diese Werte:

| Option | Vorgabe | Was sie bewirkt |
| --- | --- | --- |
| Dienste | alle | Sie bekommen einen Sensor und zählen für Gesamtstatus, Störungssensor und Meldungen. |
| Dashboard in der Seitenleiste | an | Zeigt das fertige Dashboard. |

## Entitäten

| Entität | Zeigt |
| --- | --- |
| *Gesamtstatus* | Den schlechtesten Status deiner Dienste; `affected_services` nennt die betroffenen |
| *Störung* (Binärsensor) | An, solange Microsoft bei einem deiner Dienste eine Störung meldet, aber nicht bei Wartung |
| *Konto & Profil*, *Multiplayer* und neun weitere | Den Status des Dienstes, mit `affected_features`, `incidents` und `features` |
| *Meldungen (Ereignis)* | Meldet `outage`, `maintenance` oder `restored`, mit den Diensten in `names` und `services` |

Der Status ist einer von diesen:

| Status | Bedeutung |
| --- | --- |
| `operational` | In Betrieb |
| `limited` | Eine Störung, die Microsoft als gering oder mittel einstuft |
| `disrupted` | Eine Störung ohne solche Einstufung |
| `major_outage` | Eine Störung, die Microsoft als schwer einstuft |
| `maintenance` | Geplante Wartung |

`incidents` und `features` kommen nicht in die Recorder-Datenbank.

## Gut zu wissen

- **Es zeigt, was Microsoft meldet.** Eine Störung erscheint, sobald Microsoft sie auf seine Statusseite setzt, und das kann später sein, als du sie bemerkst. Probleme deines eigenen Anschlusses stehen dort nicht.
- **Geprüft wird alle fünf Minuten,** so oft wie auf der Statusseite selbst.
- **Was schon gestört ist, wird nicht gemeldet.** Eine Störung, die beim Einrichten der Integration schon da ist, zeigen Sensoren und Dashboard, eine Meldung schickt aber erst ihr Ende.
- **Die Namen kommen von Microsoft.** Die betroffenen Funktionen und die Hinweise stehen in der Sprache von Home Assistant, wo Microsoft sie anbietet, sonst auf Englisch.
- **Die Schnittstelle ist nicht dokumentiert.** Microsoft kann sie jederzeit ändern. Dann sind die Entitäten nicht verfügbar, und das Protokoll nennt den Fehler, bis ein Update der Integration kommt.
- **Was dein Netz verlässt:** eine Anfrage an `xnotify.xboxlive.com` mit Land und Sprache von Home Assistant, sonst nichts über dich.

## Benachrichtigungen

Importiere den Blueprint mit dem dritten Knopf oben oder unter *Einstellungen → Automationen & Szenen →
Blueprints* mit dieser Adresse:

```
https://github.com/DarthSonic/ha-xbox-status/blob/main/blueprints/automation/xbox_status/xbox_status_reports.yaml
```

Lege daraus eine Automation an, wähle die Dienste, was gemeldet wird und beliebige Ziele, und stelle die Sprache
der Meldungen ein. *Ausführen* im Automations-Editor schickt eine Testmeldung.

Ohne den Blueprint löst du selbst auf die Ereignis-Entität aus. Ihre ID richtet sich nach der Sprache, die Home
Assistant beim Einrichten hatte, auf Deutsch also `event.xbox_status_meldungen`:

```yaml
triggers:
  - trigger: event.received
    target:
      entity_id: event.xbox_status_reports
    options:
      event_type: [outage, restored]
actions:
  - action: notify.notify
    data:
      title: "Xbox: {{ trigger.to_state.attributes.event_type }}"
      message: "{{ trigger.to_state.attributes.names | join(', ') }}"
```

## Dashboard

*Xbox Status* erscheint in der Seitenleiste, sobald die Integration eingerichtet ist. Oben steht, was Microsoft
gerade meldet: die betroffenen Funktionen, seit wann, bis wann es dauern kann, und die Geräte. Darunter stehen
deine Dienste; ein Klick öffnet die Liste ihrer Funktionen.

Steht dort stattdessen *Timeout waiting for strategy element*, war die Seite beim Einrichten schon offen, oder sie
wurde geladen, während Home Assistant noch startete. Lade sie einmal neu; die App schließt und öffnest du neu.

![Auf dem Handy: alles in Betrieb, und eine Beispiel-Störung mit den Funktionen eines Dienstes](https://raw.githubusercontent.com/DarthSonic/ha-xbox-status/main/docs/images/phone.jpg)

Die Fußzeile enthält zwei kleine Links zur Unterstützung des Projekts. Das *x* darin blendet sie für 30 Tage
aus.

Dieses Dashboard lässt sich nicht bearbeiten. Für ein eigenes schalte in den Optionen *Dashboard in der
Seitenleiste* aus und wähle dann *Einstellungen → Dashboards → Dashboard hinzufügen → Xbox Status* (unter
*Community-Dashboards*). Das passt du in seiner Rohkonfiguration an: `title` ändert den Titel, und
`sponsor: false` lässt die Fußzeile weg:

```yaml
strategy:
  type: custom:xbox-status
  sponsor: false
```

Die Übersicht und die Dienste (`custom:xbox-status-services`) gibt es auch als eigene Karten für jedes Dashboard:

```yaml
type: custom:xbox-status-overview
```

## Hilfe

Einen Fehler gefunden oder eine Idee? [Öffne ein Issue](https://github.com/DarthSonic/ha-xbox-status/issues) und hänge bei einem
Fehler die Diagnose an (*Einstellungen → Geräte & Dienste → Xbox Status → ⋮ → Diagnose
herunterladen*).

Wenn dir die Integration nützt, kannst du ihre Entwicklung unterstützen, über
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) oder, ohne GitHub-Konto,
auf [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Entwicklung

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Unter Linux `pytest` ausführen. `sideload.ps1` kopiert die Integration für einen Test vor einem
Release per SSH auf ein Home Assistant. Diese README gibt es in mehreren Sprachen; eine Änderung
kommt in alle, und `tests/test_repo_consistency.py` schlägt fehl, solange einer ein Abschnitt, Link,
Bild, eine Tabelle oder ein Code-Block der anderen fehlt.

## Lizenz

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
