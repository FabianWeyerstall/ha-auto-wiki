# Auto Wiki für Home Assistant (`ha_auto_wiki`)

> **Status: erster Entwurf (0.1.0).** Ein Blueprint zum Ausprobieren und gemeinsamen Weiterentwickeln, keine fertige Version.

Auto Wiki erzeugt aus deiner Home-Assistant-Installation ein **verständliches, selbstaktualisierendes Wiki**, damit jemand anderes (oder du in einem Jahr) versteht, was die Installation macht und wie man sie weiterführt. Alles läuft **100 % lokal**, standardmäßig ohne KI/LLM zur Laufzeit (optional zuschaltbar, siehe unten): Die Texte entstehen deterministisch aus den Registries und den geladenen Konfigurationen.

_English: Auto Wiki turns your Home Assistant setup into a self-updating Markdown wiki with plain-language explanations of automations, scripts and dashboards. German and English output._

## Was drin ist

| Bereich | Was das Wiki zeigt |
|---|---|
| **Automationen** | Eine Seite pro Automation (Dateiname = Automation-ID, bleibt beim Umbenennen stabil): Zweck (Beschreibung), „Kurz gesagt“-Satz, Auslöser, Bedingungen und Ablauf in Klartext, Eigenheiten, beteiligte Entitäten mit Bereich und Integration, zugehörige Dashboards, YAML zum Aufklappen |
| **Skripte** | Wie Automationen, plus Übergabeparameter (`fields`) und „Wird aufgerufen von“ |
| **Lesbarkeit** | Geräte-IDs und Registry-Hashes werden zu Geräte-, Entitäts- und Raumnamen aufgelöst (Geräte-Aktionen, -Trigger und -Bedingungen inklusive). Gleichartige Aktionen werden zusammengefasst („öffne 12 Rollläden ganz“), Zeiten und Zustände in Alltagssprache („1 Stunde nach Sonnenaufgang“, „an/aus“). Ohne Beschreibung wird ein Zweck-Satz abgeleitet (was wird gesteuert, wann läuft es, welche Räume, welches Projekt) und unter „Was wird beeinflusst?“ nach Räumen gruppiert |
| **Verständlichkeit** | Pro Automation/Skript: Zweck, erkanntes Muster (Bewegungslicht mit Nachlauf, Alarm bei Schwellwert, Zeitplan, Rollladen nach Sonne, Heizung nach Fenster, Batterie-Warnung, Mehrtasten-Fernbedienung, Anwesenheitssimulation …), „So läuft es ab“ in zusammenhängenden Sätzen (inkl. Verzweigungen, Wartezeiten, einfachen Templates in Klartext), „Was wird beeinflusst?“ nach Räumen, „Wie hängt es zusammen?“ (was gelesen/gesteuert wird, was du als Helfer einstellen kannst und wo, wer es startet). Kennungen stehen nur unter „Technische Details“ |
| **Systemgeschichte** | Projekt- und Dashboard-Seiten erzählen „So funktioniert das System“: Bedienung, Messwerte, Einstellungen, reagierende Automationen (gleichartige gebündelt), Zusammenspiel von Knöpfen und Skripten |
| **Glossar** | Kurze Erklärungen für Helfer, Modus, Trigger-ID, Template, Szene, Label usw.; jede Seite verlinkt die Begriffe, die sie braucht |
| **Eigenheiten** | Modus (`single`/`restart`/`queued`/`parallel`), Trigger-IDs, `choose`/`if`, `delay`/`wait_*`, `for:`-Dauern, Templates, Schleifen, `continue_on_error`, deaktivierte Schritte, genutzte Helfer, aufgerufene Skripte, Blueprints |
| **Dashboards** | Tabs, Sections und Karten (auch verschachtelt und Custom Cards), Tippen/Halten-Aktionen, Sichtbarkeitsregeln und bedingte Karten, plus alle zugehörigen Automationen und Skripte |
| **Projekte (Labels)** | Eine Seite pro HA-Label, z. B. „BBQ“: alles, was das Label trägt, plus Automationen, die mit diesen Entitäten arbeiten |
| **Bereiche / Integrationen** | Geräte, Entitäten und betroffene Automationen pro Raum bzw. Integration |
| **Seitenleiste** | Panel „Wiki“ (nur Admins) im Look & Feel von Home Assistant (Theme-Farben, Hell/Dunkel, mdi-Icons, Karten, Hinweisboxen, mobil mit Zurück-Pfeil): Volltextsuche, Filter-Chips nach Seitentyp, Brotkrumen, Knopf „In Home Assistant öffnen“ zur passenden Einstellungsseite, „Neu erzeugen“ |

### Das System im Überblick

- **Das große Ganze** (`overview/big-picture.md`, Startseite des Reiters „Übersicht“): erklärt Einsteigern in Alltagssprache, was die Installation insgesamt macht: Zahlen, was sie für die Bewohner erledigt (Komfort, Energie, Sicherheit, Überwachen, eigene Hobbys), die Hauptbausteine, wie man sie bedient und was sie zum Laufen braucht. Oben steht der Abschnitt **„Idee und Vision“**, den du selbst ausfüllst und der beim Neu-Generieren erhalten bleibt (wie „Notizen“). Optional kann die KI (auch per MCP) den Gesamtzweck aus den Themen formulieren.
- **Themen-Landkarte** (`overview/topics.md`): gruppiert Automationen, Skripte, Dashboards, Räume, Geräte und Helfer nach Funktionsbereichen. Sicher sind Themen aus **Labels**; ohne Label rät Auto Wiki (Automationen, die überwiegend Entitäten eines Labels beobachten, kommen dorthin, sonst nach gesteuerter Geräteart wie Licht oder Heizung). Jedes Thema nennt, wie sicher die Zuordnung ist, und wo es andere Themen berührt.
- **Tagesablauf** (`overview/day.md`): morgens, tagsüber, abends, nachts, bei Anwesenheit, regelmäßig, beim Start und „jederzeit bei Ereignissen“, abgeleitet aus Uhrzeit-, Sonnen- und Anwesenheits-Auslösern.
- **Diagramm** (Reiter „Diagramm“ im Panel): interaktive Karte aus Themen, Automationen, Skripten, Dashboards und Geräten (Helfer und Bereiche lassen sich zuschalten). Ziehen, zoomen, suchen, Knoten anklicken zeigt die Verbindungen und führt zur Wiki-Seite. Das Panel hat drei Reiter: Übersicht, Landkarte (Themen und Tagesablauf), Diagramm. Geräte ohne Automation stehen unter „Geräte ohne Thema“ oder, wenn ihr Name ein Label enthält (z. B. „BBQ Thermometer“), beim passenden Thema (als „wegen des Namens zugeordnet“ markiert).

### Labels sauber setzen

Die Themen-Landkarte ist nur so gut wie deine Labels. Automationen und Skripte ohne Label rät Auto Wiki und listet sie im Abschnitt „Ohne Label“. Im Panel (Reiter Landkarte) kannst du dort ein Label wählen oder neu tippen und mit „Setzen“ speichern, oder „Alle Vorschläge übernehmen“ nutzen. Das Label wird in Home Assistant selbst gesetzt (Entity-Registry), nicht nur im Wiki. Das geht nur für Automationen/Skripte mit eindeutiger ID (YAML ohne `id:` haben keine); dort bleibt der Link zur Bearbeitung. Dienst für Claude: `ha_auto_wiki.set_label` (`entity_id`, `label`, `create`).

### Wie Dashboards und Automationen zusammengeführt werden

1. **Labels sind die explizite Projektzuordnung.** Trägt eine Automation das Label „BBQ“ und passt das Label zum Dashboard (Name steckt im Titel/der URL, z. B. „BBQ Grill“, oder mindestens ein Drittel der Dashboard-Entitäten trägt es), gehört sie sicher dazu.
2. **Sonst entscheidet die gemeinsame Entitäts-Menge, gewichtet:** Helfer (`input_*`, `timer`, `schedule`, `counter`) und Skripte zählen doppelt, normale Entitäten einfach, `sun.sun`, `person.*`, `zone.*`, `device_tracker.*` und `weather.*` kaum. Nur „nutzt auch die Sonne“ reicht also nicht für eine Zuordnung.

Tipp: Gib allen Teilen eines großen Eigenbaus (Dashboard-Entitäten, Automationen, Skripte) dasselbe Label. Dann bekommt das Projekt eine eigene Seite unter „Projekte“.

### Deine Notizen bleiben erhalten

Im Panel gibt es auf jeder Seite den Knopf **„Notizen bearbeiten“** (auf „Das große Ganze“ zusätzlich **„Idee und Vision bearbeiten“**): Textfeld, Markdown, Speichern oder Abbrechen. Der Text landet in der Markdown-Datei, wird vorher von Geheimnissen (secrets.yaml, Passwörter, Tokens) bereinigt und kann nur für Seiten gespeichert werden, die das Wiki selbst erzeugt hat. Dein Assistent kann mit dem Dienst `ha_auto_wiki.save_note` (bzw. dem Werkzeug `wiki_save_note`) Notizen **anhängen**; sie sind als „✍️ Notiz von Claude (Datum)“ gekennzeichnet, überschreiben nie deine Notizen und sind keine KI-Erklärung.

Jede Seite endet mit `## Notizen`. Alles, was du dort hineinschreibst, bleibt beim Neu-Generieren erhalten (auch wenn du die Sprache wechselst). Verschwindet eine Automation, wird ihre Seite gelöscht, außer sie enthält Notizen: dann wandert sie nach `wiki/_verwaist/`. Dateien, die nicht von Auto Wiki stammen, werden nie angefasst.

### Datenschutz

- Werte aus `secrets.yaml` werden auf jeder Seite durch `***` ersetzt (Home Assistant hat `!secret` beim Laden schon aufgelöst, daher dieser Schritt).
- Zusätzlich werden Zeilen mit `password`, `token`, `api_key`, `webhook_id` u. Ä. geschwärzt; Webhook-IDs erscheinen auch im Klartext nie.
- Das Panel ist nur für Admins sichtbar.
- **Schwärzen passiert vor dem Schreiben**, nicht erst bei der Nutzung: Die Schreibfunktion schwärzt jede Seite als letzten Schritt (auch erhaltene Notizen, verwaiste Seiten und vom Panel oder von Claude gespeicherte Texte). Ältere Dateien werden beim nächsten Neuaufbau nachträglich gesäubert. Auch KI-Cache, Diagramm-Daten, Logs und Fehlermeldungen laufen durch denselben Schwärzer (`redaction.py`). Zusätzlich wird alles vor dem Versand an eine KI nochmals geschwärzt.

**Restrisiko (ehrlich):** Ein Schwärzer erkennt Muster, keine Absichten. Nicht zuverlässig erkannt werden: Geheimnisse in frei formuliertem Text oder in Notizen ohne Schlüsselwort davor („mein WLAN ist Sommer2024“), kurze oder nur mit Wörtern gebildete Passwörter ohne Schlüsselname (z. B. in einem Template-Text), Werte, die der Schlüsselname nicht verrät (`foo: hunter2`), Geheimnisse, die zerlegt oder verändert wurden (Teile in verschiedenen Feldern, Base64 mit Zeilenumbrüchen), und Zugangsdaten, die nirgends in `secrets.yaml` stehen und kein erkennbares Muster haben. Als Faustregel: Alles, was in `secrets.yaml` steht oder `password`/`token`/`api_key` heißt, ist sicher geschwärzt; alles andere nicht garantiert. Schau vor dem Teilen des Wiki-Ordners (Git, Cloud, KI) kurz drüber und schreibe keine Passwörter in Notizen.

## Optional: KI-Erklärung (Standard: aus)

Der lokale, regelbasierte Text ist immer die Basis. Zusätzlich kann eine KI pro Automation/Skript einen kurzen Abschnitt **„KI-Erklärung“** ergänzen („Idee“ und „Gut zu wissen“). Aktivieren: Integration → Konfigurieren → „KI-Erklärungen ergänzen“.

- **Anbieter (vier Wege, ohne eigenen Schlüssel geht es über MCP oder die HA-KI):**
  - **MCP (Standard bei Aktivierung):** Auto Wiki sendet selbst nichts, dein KI-Assistent holt sich die Seiten und speichert seine Texte (gekennzeichnet, nochmals von Geheimnissen bereinigt, 10 bis 4000 Zeichen). Es gibt zwei Wege, je nachdem, wie dein Assistent angebunden ist:
    - **A: HAs „Model Context Protocol Server“** (Integration `mcp_server`): dort zusätzlich die LLM-API **„Auto Wiki“** auswählen. Werkzeuge: `wiki_pending_explanations`, `wiki_get_page`, `wiki_search`, `wiki_save_explanation`.
    - **B: ha-mcp-Add-on oder jeder andere MCP-Server, der HA-Dienste aufrufen kann:** nichts weiter einzurichten. Auto Wiki bietet dieselben Funktionen als Dienste an: `ha_auto_wiki.pending_explanations`, `ha_auto_wiki.get_page` (`path`), `ha_auto_wiki.search` (`query`, optional `kind`), alle mit Antwort, und `ha_auto_wiki.save_explanation` (`path`, `text`, optional `model`; ohne Angabe steht „KI-generiert (über MCP, Datum)“). `pending_explanations` und `save_explanation` melden einen Fehler mit Hinweis, wenn die KI-Erklärung ausgeschaltet ist.
    - **Beispiel-Prompt:** „Rufe den Home-Assistant-Dienst `ha_auto_wiki.pending_explanations` auf. Lies jede offene Seite mit `ha_auto_wiki.get_page`, schreibe auf Deutsch für Einsteiger zwei kurze Absätze („Idee:“ und „Gut zu wissen:“, höchstens 120 Wörter, keine Passwörter oder Webhook-IDs) und speichere sie mit `ha_auto_wiki.save_explanation`.“ (Bei Weg A: dieselben Schritte mit den Werkzeugen `wiki_*`.)
  - **Home-Assistant-KI (AI Task):** nutzt die in HA eingerichtete KI (optional eine bestimmte AI-Task-Entität).
  - **Anthropic** (Claude, eigener API-Schlüssel, Standardmodell `claude-haiku-5-5`) oder ein lokales, OpenAI-kompatibles Modell wie Ollama (`http://localhost:11434/v1`, kein Schlüssel nötig, die Daten verlassen dein Netzwerk nicht).
- **Datenschutz:** Gesendet werden Name, Beschreibung, Konfiguration (YAML) und der lokale Text der einen Seite. Vorher werden Werte aus `secrets.yaml`, Passwörter, Tokens, API-Schlüssel und Webhook-IDs entfernt. Bei Anthropic verlassen die übrigen Inhalte (Entitätsnamen, Aktionen) dein Haus, bei einem lokalen Modell nicht.
- **Zwischenspeicher:** Ergebnisse liegen pro Seite im Cache (`.storage/ha_auto_wiki_ai`) und werden nur neu erzeugt, wenn sich Konfiguration, Sprache oder Modell ändern. Pro Lauf werden höchstens so viele neue Erklärungen angefragt, wie eingestellt (Standard 25), damit die erste Runde bei vielen Automationen nicht ausufert.
- **Kennzeichnung:** Jeder KI-Abschnitt ist als „🤖 KI-generiert (Modell, Datum)“ markiert und kann Fehler enthalten. Fällt die KI aus (Netzwerk, Schlüssel, Limit), bleibt die Seite unverändert lokal; fehlgeschlagene Seiten werden erst nach einer Stunde erneut versucht.
- Der API-Schlüssel liegt wie bei allen HA-Integrationen unverschlüsselt in `.storage/core.config_entries`.

## Versionen

Aktuelle Version steht im Panel (Fußzeile) und in `manifest.json`; Änderungen stehen im [CHANGELOG](CHANGELOG.md). Jedes Update erhöht die Version (0.2.1, 0.2.2 …, größere Schritte 0.3.0) und wird als GitHub-Release veröffentlicht, daran erkennt HACS neue Versionen.

## Installation über HACS (Custom Repository)

1. In Home Assistant **HACS** öffnen.
2. Oben rechts **⋮ → Benutzerdefinierte Repositories**.
3. Repository: `https://github.com/FabianWeyerstall/ha-auto-wiki`, Typ: **Integration**, **Hinzufügen**.
4. In HACS nach **Auto Wiki** suchen, **Herunterladen**.
5. Home Assistant **neu starten**.
6. **Einstellungen → Geräte & Dienste → Integration hinzufügen → „Auto Wiki“**. Sprache, Ausgabeordner (Standard `wiki`, also `/config/wiki`) und Seitenleiste wählen.

Das Repository muss öffentlich sein, damit HACS es laden kann.

Manuell geht es auch: Ordner `custom_components/ha_auto_wiki` nach `/config/custom_components/` kopieren und neu starten.

### Vorabversionen testen

Neue Layouts werden zuerst als Vorabversion (Tag `v<Version>-design.<Nr>`) bereitgestellt. In HACS: Repository öffnen, ⋮, „Erneut herunterladen“, „Betaversionen anzeigen“ einschalten und die Vorabversion wählen. Nur Panel-Änderungen brauchen keinen Neustart: Datei `frontend/ha-auto-wiki-panel.js` ersetzen und den Browser hart neu laden. Änderungen an Python-Dateien brauchen einen Neustart des HA-Kerns.

## Benutzung

- Das Wiki wird kurz nach dem Start erzeugt und danach **automatisch**, sobald Automationen, Skripte, Dashboards, Entitäten, Geräte, Bereiche oder Labels geändert werden. Mehrere Änderungen innerhalb von 10 Sekunden werden gebündelt.
- Sofort neu erzeugen: Dienst **`ha_auto_wiki.rebuild_now`** oder Button im Panel.
- Die Markdown-Dateien liegen unter `/config/wiki/` (Startseite `index.md`) und lassen sich z. B. mit dem File-Editor, VS Code oder Obsidian lesen.

```
wiki/
├── index.md
├── automations/   index.md + <automation-id>.md
├── scripts/       index.md + <script-id>.md
├── dashboards/    index.md + <url>.md
├── projects/      index.md + <label>.md
├── areas/         index.md + <bereich>.md
└── integrations/  index.md + <domain>.md
```

## Aufbau des Codes

| Datei | Aufgabe |
|---|---|
| `collector.py` | Liest Registries, geladene Automationen/Skripte (`raw_config`) und Lovelace-Dashboards in ein HA-unabhängiges `Snapshot` |
| `explain.py` | Klartext für Auslöser, Bedingungen und Aktionen (alte und neue Syntax) |
| `quirks.py` | Eigenheiten-Scanner und Entitäts-Extraktion (inkl. Templates) |
| `dashboards.py` | Karten-Analyse und gewichtete Zuordnung von Automationen/Skripten |
| `renderer_markdown.py` | Erzeugt alle Seiten |
| `storage.py` | Schreibt Dateien (im Executor), erhält Notizen, schwärzt Geheimnisse, räumt auf |
| `i18n.py` | Alle Texte auf Deutsch und Englisch |
| `frontend/ha-auto-wiki-panel.js` | Seitenleisten-Panel ohne Build-Schritt |

Tests: `pip install -r requirements_test.txt && pytest`. Die Mock-Daten in `tests/mock_data.py` bilden ein Grillthermometer-Projekt mit 4 Fühlern, Zielwert-Helfern, Alarm-Schaltern, Automationen und Dashboard nach.

## Bewusst noch nicht drin (Runde 2)

- Energie-Dashboard (`.storage/energy`)
- ESPHome-Konfigurationen, `python_scripts`, AppDaemon/Pyscript
- Supervisor-Add-ons
- Template-Sensoren und Packages als eigene Seiten
- DokuWiki-Ausgabe
- Filter nach Bereich/Label im Panel
