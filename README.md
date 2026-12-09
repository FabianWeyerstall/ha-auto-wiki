<p align="right"><b>Deutsch</b> · <a href="README.en.md">English</a></p>

<p align="center"><img src="custom_components/ha_auto_wiki/brand/logo@2x.png" alt="Auto Wiki" width="128"></p>

# Auto Wiki für Home Assistant (`ha_auto_wiki`)

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![Release](https://img.shields.io/github/v/release/FabianWeyerstall/ha-auto-wiki)](https://github.com/FabianWeyerstall/ha-auto-wiki/releases)
[![Validate](https://github.com/FabianWeyerstall/ha-auto-wiki/actions/workflows/validate.yml/badge.svg)](https://github.com/FabianWeyerstall/ha-auto-wiki/actions/workflows/validate.yml)
[![Lizenz: MIT](https://img.shields.io/github/license/FabianWeyerstall/ha-auto-wiki)](LICENSE)

**Direkt in Home Assistant installieren:**

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=FabianWeyerstall&repository=ha-auto-wiki&category=integration)
[![Integration hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_auto_wiki)

_Erst der linke Knopf (öffnet das Repository in HACS, dort „Herunterladen“, danach Home Assistant neu starten), dann der rechte (richtet Auto Wiki ein)._

> **Status: Vorabversion (0.x).** Wird aktiv weiterentwickelt; Rückmeldungen sind willkommen ([Issues](https://github.com/FabianWeyerstall/ha-auto-wiki/issues)).

Auto Wiki erzeugt aus deiner Home-Assistant-Installation ein **verständliches, selbstaktualisierendes Wiki**, damit jemand anderes (oder du in einem Jahr) versteht, was die Installation macht und wie man sie weiterführt. Alles läuft **100 % lokal**, standardmäßig ohne KI/LLM zur Laufzeit (optional zuschaltbar, siehe unten): Die Texte entstehen deterministisch aus den Registries und den geladenen Konfigurationen.

> **Gut zu wissen:** Das Wiki wird bei jedem Neustart von Home Assistant und nach jeder Änderung an Automationen, Skripten, Dashboards oder Geräten automatisch neu erstellt. Deine Notizen, „Idee und Vision“, die Notfallseite und eigene Seiten bleiben dabei erhalten.

## Warum es Auto Wiki gibt

Ein Smart Home wächst über Jahre: Hier eine Automation, dort ein Skript, dazu Dashboards, Helfer und Geräte. Irgendwann weiß nur noch eine Person, wie alles zusammenhängt, und selbst die hat nach einem Jahr vergessen, warum etwas so gebaut wurde. Home Assistant selbst zeigt zu jeder Automation nur ihre Einstellungen oder YAML-Code, aber nirgends „Was macht mein System eigentlich insgesamt?“.

Auto Wiki entstand, damit das System **auch ohne den Erbauer verständlich bleibt**: für Partner, Familie oder Hinterbliebene ohne Technikwissen, für Helfer, die einspringen, und für dich selbst in einem Jahr.

### Welche Probleme es löst

| Problem | Was Auto Wiki daraus macht |
|---|---|
| „Was macht diese Automation überhaupt?“ | Eine Seite pro Automation in Alltagssprache: Zweck, Auslöser, Bedingungen und Ablauf als Sätze statt YAML |
| „Warum ist das so gebaut?“ | Platz für „Idee und Vision“ und Notizen, die beim Neuerzeugen nie überschrieben werden |
| „Was hängt wovon ab?“ | Zusammenhänge: welche Dashboards, Helfer, Räume und Skripte zu einer Automation gehören, plus Diagramm |
| „Das Wiki ist veraltet, bevor es fertig ist“ | Es entsteht automatisch aus Home Assistant und aktualisiert sich bei jeder Änderung |
| „Etwas geht nicht, wo fange ich an?“ | Auf jeder Automation eine Prüfliste „Wenn es nicht klappt“ ohne Fachwissen |
| „Ich will nichts in die Cloud schicken“ | Alles läuft lokal, KI ist optional und standardmäßig aus; Passwörter und Tokens werden vor dem Schreiben geschwärzt |

## So sieht es aus

_Die Bilder zeigen die Demo-Daten aus den Tests des Projekts (ein Grill-Projekt, ein paar Alltags-Automationen), keine echte Installation. Das Panel läuft dabei im Browser mit nachgebauter Home-Assistant-Oberfläche, die Seiten stammen unverändert aus dem Auto-Wiki-Code._

**Übersicht: „Das große Ganze“** mit Seitenleiste, Suche und Gliederung der Seite:

![Übersicht](docs/screenshots/uebersicht.png)

**Themen-Landkarte:** alles nach Themen sortiert, mit Hinweis, wie sicher die Zuordnung ist:

![Themen-Landkarte](docs/screenshots/landkarte.png)

**Diagramm:** Themen, Automationen, Skripte, Dashboards und Geräte als Karte (Ziehen, Zoomen, Klick auf einen Knoten zeigt die Verbindungen):

![Diagramm](docs/screenshots/diagramm.png)

### Vergleich: normale Automation und Automation mit Auto Wiki

Als Beispiel dient eine echte Automation aus der Demo, der „BBQ Garraum-Wächter“.

**1. So sieht sie in Home Assistant aus (YAML, Ausschnitt):**

```yaml
triggers:
- trigger: numeric_state
  entity_id: sensor.grill_garraum
  above: 160
  id: zu_heiss
- trigger: numeric_state
  entity_id: sensor.grill_garraum
  below: 90
  id: zu_kalt
  for: 00:05:00
actions:
- choose:
  - conditions:
    - condition: trigger
      id: zu_heiss
    sequence:
    - action: notify.mobile_app_pixel
      data:
        message: Garraum zu heiß!
  # … weitere Fälle, if, wait_template …
```

Das kann nur lesen, wer YAML, `choose`, Trigger-IDs und Entitäts-Kennungen kennt.

**2. So erklärt sie Auto Wiki lokal, ohne KI** (erzeugt aus dem YAML, Auszug der Seite):

> **Zweck:** Warnt, wenn der Garraum zu heiß oder zu kalt wird und schaltet abends das Terrassenlicht ein.
>
> **So läuft es ab:** Als Erstes unterscheidet sie die Fälle: falls der Auslöser „zu_heiss“ war, sendet sie eine Benachrichtigung an das Handy „pixel“: „Garraum zu heiß!“; falls der Auslöser „zu_kalt“ war, … Danach prüft sie: falls die Sonne „unter dem Horizont“ ist, schaltet sie Terrassenlicht ein (Helligkeit 60 %). Zum Schluss wartet sie, bis Grillthermometer online „an“ ist (höchstens 10 Minuten).

Dazu kommen Wenn/Dann-Kacheln, „Wann läuft sie?“, „Wenn es nicht klappt“, Eigenheiten und die Geräte-Tabelle. Dieser Text ist immer die verlässliche Basis.

**3. Mit optionaler KI** (oben „Worum geht es?“ und „Was dabei passiert“, klar als KI-generiert gekennzeichnet; der automatische Text bleibt eingeklappt darunter):

![Automation mit KI-Erklärung](docs/screenshots/automation-ki.png)

Die KI erklärt das **Warum** in einem Satz und fasst gleichartige Schritte zu Gruppen zusammen („Erdgeschoss: 8 Rollläden öffnen“), die lokale Erklärung bleibt das **Was genau**. Das Bild zeigt noch die frühere Darstellung als eigener Abschnitt „KI-Erklärung“ (bis 0.12); der Text darauf ist ein von Hand geschriebenes Beispiel. Zum Vergleich ohne KI: [Seite ohne KI](docs/screenshots/automation-lokal.png).

| | Normale Automation | Auto Wiki lokal | Auto Wiki + KI (optional) |
|---|---|---|---|
| Verständlich ohne Vorwissen | nein (YAML) | ja, Satz für Satz | ja, zusätzlich mit Sinn und Hintergrund |
| Aktuell nach Änderungen | – | automatisch | wird bei Änderung neu erklärt |
| Kann sich irren | – | nein, regelbasiert, aber nüchtern | ja, deshalb gekennzeichnet |
| Daten verlassen das Haus | – | nie | mit MCP nie von Auto Wiki aus; mit AI Task nur, wenn die HA-KI in der Cloud läuft, vorher geschwärzt |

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

Jede Seite endet mit `## Notizen`. Alles, was du dort hineinschreibst, bleibt beim Neu-Generieren erhalten (auch wenn du die Sprache wechselst). Verschwindet eine Automation, wird ihre Seite gelöscht, außer sie enthält Notizen: dann wandert sie nach `wiki/_verwaist/` (siehe „Verwaiste Seiten aufräumen“). Dateien, die nicht von Auto Wiki stammen, werden nie angefasst.

### Datenschutz

- **Liest Auto Wiki meine `secrets.yaml`?** Ja, aber nur zum Schwärzen. Home Assistant liest die Datei ohnehin selbst und setzt die Werte in Automationen und Konfiguration ein (`!secret` ist beim Laden schon aufgelöst). Auto Wiki lädt die Werte nur kurz in den Arbeitsspeicher und ersetzt sie dann in Seiten, Notizen, Export und KI-Texten durch `***`. Angezeigt, gespeichert oder verschickt werden sie nie. Wer das nicht möchte, schaltet in den Einstellungen **„secrets.yaml zum Schwärzen abgleichen“** aus: Dann öffnet Auto Wiki die Datei gar nicht, schwärzt aber nur nach Mustern (Passwort, Token …), und ein Geheimnis kann durchrutschen.
- Zusätzlich werden Zeilen mit `password`, `token`, `api_key`, `webhook_id` u. Ä. geschwärzt; Webhook-IDs erscheinen auch im Klartext nie.
- Das Panel ist nur für Admins sichtbar.
- **Schwärzen passiert vor dem Schreiben**, nicht erst bei der Nutzung: Die Schreibfunktion schwärzt jede Seite als letzten Schritt (auch erhaltene Notizen, verwaiste Seiten und vom Panel oder von Claude gespeicherte Texte). Ältere Dateien werden beim nächsten Neuaufbau nachträglich gesäubert. Auch KI-Cache, Diagramm-Daten, Logs und Fehlermeldungen laufen durch denselben Schwärzer (`redaction.py`). Zusätzlich wird alles vor dem Versand an eine KI nochmals geschwärzt.

**Restrisiko (ehrlich):** Ein Schwärzer erkennt Muster, keine Absichten. Nicht zuverlässig erkannt werden: Geheimnisse in frei formuliertem Text oder in Notizen ohne Schlüsselwort davor („mein WLAN ist Sommer2024“), kurze oder nur mit Wörtern gebildete Passwörter ohne Schlüsselname (z. B. in einem Template-Text), Werte, die der Schlüsselname nicht verrät (`foo: hunter2`), Geheimnisse, die zerlegt oder verändert wurden (Teile in verschiedenen Feldern, Base64 mit Zeilenumbrüchen), und Zugangsdaten, die nirgends in `secrets.yaml` stehen und kein erkennbares Muster haben. Auto Wiki liest `secrets.yaml` im Konfigurationsordner und in Unterordnern (bis 4 Ebenen). Kurze, einfache Werte aus `secrets.yaml` (unter 8 Zeichen, nur Buchstaben oder nur Ziffern, z. B. `home` oder `1883`) werden nicht überall im Text ersetzt, sonst würden Wörter und Zahlen zerstört; sie werden nur hinter Schlüsselwörtern wie `password` oder in URL-Zugangsdaten geschwärzt. Als Faustregel: Alles, was in `secrets.yaml` steht oder `password`/`token`/`api_key` heißt, ist sicher geschwärzt; alles andere nicht garantiert. Schau vor dem Teilen des Wiki-Ordners (Git, Cloud, KI) kurz drüber und schreibe keine Passwörter in Notizen.

## Einstellungen

Alle Optionen stehen unter Einstellungen → Geräte & Dienste → Auto Wiki → Konfigurieren.

| Option | Bedeutung | Standard |
|---|---|---|
| Wiki-Sprache | Deutsch oder Englisch für alle erzeugten Seiten | Sprache von Home Assistant |
| Ausgabeordner | Ordner unterhalb von `/config` | `wiki` |
| Wiki in der Seitenleiste zeigen | Panel „Wiki“ für Administratoren | an |
| KI-Erklärungen ergänzen | siehe „Optional: KI-Erklärung“ | aus |
| Alle Benutzer dürfen das Wiki lesen | siehe „Lesezugang für alle Benutzer“ | aus |
| secrets.yaml zum Schwärzen abgleichen | siehe „Datenschutz“ | an |
| Ordner für eine Kopie | siehe „Kopie außerhalb von Home Assistant“ | leer (keine Kopie) |
| Verwaiste Seiten nach 30 Tagen löschen | siehe „Verwaiste Seiten aufräumen“ | aus |

## Ablauf in Alltagssprache: Absicht und Gruppen

Auf jeder Automations- und Skriptseite steht der automatisch erzeugte Text als verlässliche Basis. Ein Assistent (Claude, Gemini …) kann darüber eine kurze Zusammenfassung legen: eine **Absicht** („Worum geht es?“, ein bis zwei Sätze) und **Gruppen** gleichartiger Schritte („Erdgeschoss: 8 Rollläden öffnen“). Statt jede Zeile einzeln zu erklären, fasst er zusammen.

- Ablauf für den Assistenten: `ha_auto_wiki.get_steps` (`path`) zeigt die nummerierten Schritte, die gespeicherte Zusammenfassung und die Schritte, die noch keine Gruppe haben. Danach speichert `ha_auto_wiki.save_flow` (`path`, `intent`, `groups`, optional `model`) die Zusammenfassung. Jede Gruppe hat `title`, `text` und die Schrittnummern `steps`.
- Die Gruppen hängen an ihren Schritten (Name, sonst Inhalt), nicht an der Position. Ändert sich ein Schritt, wird nur seine Gruppe als „bitte prüfen“ markiert, der Rest bleibt.
- **Wo es steht:** Sind Absicht und Gruppen gespeichert und nichts ist als „bitte prüfen“ markiert, steht die Zusammenfassung ganz oben. Sie ersetzt dort „Kurz gesagt“ und „Was passiert dann?“. Die automatisch erzeugten Abschnitte (Zweck mit Muster, Kurz gesagt, So läuft es ab, Was passiert dann?, Was wird beeinflusst?) stehen dann eingeklappt unter „Automatisch erzeugte Beschreibung“ vor den technischen Details. Eine selbst geschriebene Beschreibung der Automation bleibt oben.
- **Wenn etwas „bitte prüfen“ ist:** Dann kommt der automatische Text wieder nach oben, und die Zusammenfassung steht darunter. So liest niemand einen veralteten Satz als Erstes.
- Der Assistent kann die automatischen Abschnitte nicht ändern, nur die eigene Zusammenfassung.
- Die Kennzeichnung (Modell und Datum) steht einmal am Ende der Zusammenfassung, nicht pro Zeile. Haben einzelne Schritte noch keine Gruppe, steht dort, wie viele es sind.
- Die Erklärungen pro Schritt aus Version 0.11.0 werden nicht übernommen. Der Assistent schreibt die Zusammenfassung einmal neu.
- `save_flow` ersetzt den früheren Dienst `save_step_explanations`.

## Verwaiste Seiten aufräumen

Verschwindet eine Automation, ein Skript oder ein Dashboard, aber die Seite enthält Notizen, wird sie nicht gelöscht, sondern nach `wiki/_verwaist/` verschoben. Die Seite „Technik › Verwaiste Seiten“ listet sie mit Datum und Löschdatum.

- **Selbst löschen:** `ha_auto_wiki.orphans` listet die verwaisten Seiten, `ha_auto_wiki.delete_orphans` löscht sie endgültig (ohne Angabe alle, sonst nur die Pfade aus `paths`).
- **Automatisch:** Die Option **„Verwaiste Seiten nach 30 Tagen löschen“** (Standard aus) löscht sie 30 Tage nach dem Verwaisen. Wer seine Notizen noch braucht, schaltet sie aus oder kopiert sie vorher heraus.
- Kehrt die Automation zurück, kommen ihre Notizen automatisch zurück.

## Optional: KI-Erklärung (Standard: aus)

Der lokale, regelbasierte Text ist immer die Basis. Zusätzlich kann eine KI pro Automation/Skript **ein** Ergebnis ergänzen: die Absicht in ein, zwei Sätzen („Worum geht es?“) und gleichartige Schritte als Gruppen („Was dabei passiert“). Ändert sich ein Schritt, bleibt die Gruppe stehen und wird als „bitte prüfen“ markiert. Die Seite „Das große Ganze“ bekommt stattdessen einen kurzen Einleitungstext. Aktivieren: Integration → Konfigurieren → „KI-Erklärungen ergänzen“.

- **Zwei Wege, beide ohne eigenen API-Schlüssel im Wiki:**
  - **MCP (Standard bei Aktivierung):** Auto Wiki sendet selbst nichts, dein KI-Assistent holt sich die Seiten und speichert Absicht und Gruppen (gekennzeichnet, nochmals von Geheimnissen bereinigt). Es gibt zwei Wege, je nachdem, wie dein Assistent angebunden ist:
    - **A: HAs „Model Context Protocol Server“** (Integration `mcp_server`): dort zusätzlich die LLM-API **„Auto Wiki“** auswählen. Werkzeuge: `wiki_changes`, `wiki_pending_explanations`, `wiki_get_steps`, `wiki_save_flow`, `wiki_get_page`, `wiki_search`, `wiki_save_explanation` (nur „Das große Ganze“; alle weiteren siehe „Mit Claude arbeiten“).
    - **B: ha-mcp-Add-on oder jeder andere MCP-Server, der HA-Dienste aufrufen kann:** nichts weiter einzurichten. Auto Wiki bietet dieselben Funktionen als Dienste an: `ha_auto_wiki.changes` (was ist neu oder offen), `ha_auto_wiki.pending_explanations`, `ha_auto_wiki.get_page` (`path`), `ha_auto_wiki.search` (`query`, optional `kind`), `ha_auto_wiki.get_steps` (`path`), alle mit Antwort, und `ha_auto_wiki.save_flow` (`path`, `intent`, `groups`, optional `model`; ohne Angabe steht „🤖 über MCP, Datum“), für „Das große Ganze“ `ha_auto_wiki.save_explanation` (`path`, `text`). `pending_explanations` und `save_explanation` melden einen Fehler mit Hinweis, wenn die KI-Erklärung ausgeschaltet ist.
    - **Beispiel-Prompt:** siehe „Der Kurzbefehl zum Loslegen“ unter „Mit Claude arbeiten“.
  - **Home-Assistant-KI (AI Task):** nutzt die in HA eingerichtete KI (optional eine bestimmte AI-Task-Entität). Auto Wiki bittet sie um Absicht und Gruppen als JSON; kommt keine brauchbare Antwort, bleibt der lokale Text und es wird erst nach einer Stunde erneut versucht. Welcher Anbieter dahinter steckt (Cloud oder lokal, z. B. Ollama), stellst du in Home Assistant ein.
- **Datenschutz:** Gesendet werden Name, Beschreibung, Konfiguration (YAML) und der lokale Text der einen Seite. Vorher werden Werte aus `secrets.yaml`, Passwörter, Tokens, API-Schlüssel und Webhook-IDs entfernt. Gesendet wird nur beim Weg AI Task, an die KI, die du in Home Assistant eingerichtet hast. Ob die Daten dabei dein Haus verlassen, hängt von dieser KI ab.
- **Zwischenspeicher:** Ergebnisse liegen pro Seite im Cache (`.storage/ha_auto_wiki_ai`) und werden nur neu erzeugt, wenn sich Konfiguration, Sprache oder Modell ändern. Pro Lauf werden höchstens so viele neue Erklärungen angefragt, wie eingestellt (Standard 25), damit die erste Runde bei vielen Automationen nicht ausufert.
- **Kennzeichnung:** Jeder KI-Abschnitt ist als „🤖 KI-generiert (Modell, Datum)“ markiert und kann Fehler enthalten. Fällt die KI aus (Netzwerk, Limit), bleibt die Seite unverändert lokal; fehlgeschlagene Seiten werden erst nach einer Stunde erneut versucht.
- Bis Version 0.11 gab es zusätzlich die direkten Anbieter Anthropic und OpenAI-kompatibel. Beim Update wird ein dort gespeicherter API-Schlüssel aus der Konfiguration gelöscht und der Weg auf MCP umgestellt. Wer weiter automatisch erklären lassen will, wählt „Home-Assistant-KI (AI Task)“.

## Sicherung und Verlauf

- **Export:** Im Panel oben auf das Download-Symbol (ZIP, nochmals geschwärzt) oder Dienst `ha_auto_wiki.export` (legt die Datei unter `/config/ha_auto_wiki_exports/` ab, die letzten 5 bleiben).
- **Änderungsverlauf:** Seite „Technik › Änderungsverlauf“, nur Seitentitel und Zeitpunkt, kein Inhalt.

## Kopie außerhalb von Home Assistant

Unter „Konfigurieren“ kannst du einen **Ordner für eine Kopie** angeben, z. B. `/share/wiki-kopie` oder eine eingebundene Netzwerkfreigabe wie `/media/nas`. Auto Wiki legt dort einmal pro Woche eine ZIP-Datei des Wikis ab (nochmals geschwärzt, die letzten 8 bleiben). Oben im Panel steht, wann die letzte Kopie entstand, und eine Warnung, wenn sie fehlschlug. Sofort erzeugen: Dienst `ha_auto_wiki.backup_now`. Ohne Eintrag passiert nichts, es gibt keinen Cloud-Zwang.

## Lesezugang für alle Benutzer

Standardmäßig sehen nur Administratoren das Wiki. Mit der Option **„Alle Benutzer dürfen das Wiki lesen“** erscheint es in der Seitenleiste jedes Benutzers, zum Beispiel für Partner oder Hinterbliebene mit normalem Konto. Sie können nur lesen: ohne technische Details, YAML und „Ohne Label“-Liste, ohne Bearbeiten, Export und Einrichtungsassistent. Die Dienste bleiben Administratoren vorbehalten.

## Mit Claude arbeiten

Claude kann das Wiki lesen, durchsuchen, ergänzen und eigene Seiten anlegen. Dafür braucht er nur Zugriff auf Home Assistant.

### 1. Claude verbinden

- **ha-mcp-Add-on (oder ein anderer MCP-Server, der HA-Dienste aufrufen kann):** nichts einzurichten. Auto Wiki stellt seine Funktionen als Dienste `ha_auto_wiki.*` bereit, Claude ruft sie über das Werkzeug „Dienst aufrufen“ auf.
- **Home Assistants eigener MCP-Server** (Integration `mcp_server`): dort zusätzlich die LLM-API **„Auto Wiki“** auswählen (Werkzeuge `wiki_search`, `wiki_get_page`, `wiki_changes`, `wiki_pending_explanations`, `wiki_get_steps`, `wiki_save_flow`, `wiki_save_explanation`, `wiki_save_note`, `wiki_create_page`, `wiki_update_page`, `wiki_project_log`, `wiki_delete_page`).
- Alles, was Claude schreibt, wird vor dem Speichern geschwärzt. Claude kann nur Seiten ändern, die er selbst angelegt hat. Von dir von Hand geschriebene Seiten und deine Notizen sind für Claudes Änderungen und Löschen gesperrt (an Notizen kann er nur anhängen, markiert als „Notiz von Claude“).

### 2. Alle Dienste und Werkzeuge

| Dienst | Zweck | Beispielaufruf |
|---|---|---|
| `ha_auto_wiki.search` | Seiten nach Wörtern suchen (liefert Pfad, Titel, Art). Optional `kind`: automation, script, dashboard, project, area, integration, custom | `query: "wechselrichter"` |
| `ha_auto_wiki.get_page` | Eine Seite lesen (Geheimnisse sind schon entfernt) | `path: "automations/flurlicht.md"` |
| `ha_auto_wiki.changes` | **Einstiegspunkt für Claude:** Was braucht Arbeit (`pending`, höchstens `limit`, bis 50) und was hat sich zuletzt im Wiki geändert (`recent_changes`: neu, geändert, entfernt, auch Dashboards, Projekte, Räume). Optional `since`. Gespeicherte Erklärungen und Notizen bleiben bestehen, nur `pending` ist offen | `limit: 50` |
| `ha_auto_wiki.pending_explanations` | Seiten, die noch KI-Arbeit brauchen: Automationen/Skripte ohne gültigen Ablauf und ggf. „Das große Ganze“ (nur mit aktivierter KI) | `limit: 10` |
| `ha_auto_wiki.get_steps` | Nummerierte Schritte einer Automation/eines Skripts mit gespeicherter Zusammenfassung (Absicht, Gruppen, Schritte ohne Gruppe) | `path: "automations/flurlicht.md"` |
| `ha_auto_wiki.save_flow` | Absicht und Gruppen gleichartiger Schritte in Alltagssprache speichern (ersetzt die ganze Zusammenfassung der Seite) | `path: "…"`, `intent: "Schaltet abends das Flurlicht."`, `groups: [{title: "Erdgeschoss", text: "8 Rollläden öffnen", steps: [1, 2]}]` |
| `ha_auto_wiki.save_explanation` | Einleitungstext für „Das große Ganze“ speichern (Automationen und Skripte nutzen `save_flow`) | `path: "overview/big-picture.md"`, `text: "…"`, `model: "Claude"` |
| `ha_auto_wiki.orphans` | Verwaiste Seiten (Ordner `_verwaist`) mit Datum und Löschdatum auflisten | – |
| `ha_auto_wiki.delete_orphans` | Verwaiste Seiten endgültig löschen (ohne `paths` alle) | `paths: ["_verwaist/flurlicht.md"]` |
| `ha_auto_wiki.save_note` | Notiz an eine Seite anhängen, oder `section: vision` für „Idee und Vision“ | `path: "overview/big-picture.md"`, `text: "…"` |
| `ha_auto_wiki.create_page` | Eigene Seite anlegen (`custom/`, markiert „von Claude angelegt“) | `title: "Wechselrichter neu starten"`, `text: "…"`, `category: "Technik"`, `labels: ["Energie"]` |
| `ha_auto_wiki.project_log` | Verlaufseintrag zu einem Projekt (Seite „Projekte“, wird bei Bedarf angelegt, neue Einträge oben, alte unverändert) | `project: "Garagensteuerung"`, `text: "Kontaktsensor statt Laufzeit"`, optional `version`, `why`, `author`, `summary`, `status`, `parts` |
| `ha_auto_wiki.update_page` | Von Claude angelegte Seite ändern | `path: "custom/wechselrichter-neu-starten.md"`, `text: "…"` |
| `ha_auto_wiki.delete_page` | Von Claude angelegte Seite löschen | `path: "custom/wechselrichter-neu-starten.md"` |
| `ha_auto_wiki.set_label` | Label an eine Automation/ein Skript in Home Assistant setzen | `entity_id: "automation.flurlicht"`, `label: "Licht"`, `create: true` |
| `ha_auto_wiki.rebuild_now` | Wiki sofort neu erzeugen | – |
| `ha_auto_wiki.export` | ZIP des Wikis nach `/config/ha_auto_wiki_exports/` schreiben | – |
| `ha_auto_wiki.backup_now` | Kopie in den eingestellten Kopie-Ordner sofort erzeugen | – |

Verweise in eigenen Seiten schreibst du als `[[Titel]]`, `[[Titel|Beschriftung]]` oder `[[automation.entity_id]]`. Mit `labels` taucht eine eigene Seite im passenden Thema der Themen-Landkarte und im Diagramm auf.

### 3. Fertige Aufträge zum Kopieren

- **Der Kurzbefehl zum Loslegen:** „Update das Wiki, höchstens 50 Seiten auf einmal: Rufe `ha_auto_wiki.changes` mit `limit: 50` auf. Für jede Automation oder jedes Skript aus `pending`: lies mit `get_steps` die Schritte, schreibe eine kurze Absicht für Laien und fasse gleichartige Schritte zu Gruppen zusammen (ohne Fachwörter, keine Passwörter), speichere es mit `save_flow`. Steht „Das große Ganze“ in `pending`, lies es mit `get_page` und speichere eine kurze Einleitung mit `save_explanation`. Wenn `pending_total` größer als 50 war, ruf `changes` danach erneut auf und mach weiter. Sag mir am Ende, was du aktualisiert hast und was sich sonst im Wiki geändert hat (`recent_changes`).“ Schick das nach größeren Änderungen an Automationen, dann bleibt alles aktuell.
- „Fasse die Automation [Name] für Laien zusammen: lies mit `ha_auto_wiki.get_steps` die Schritte, schreibe eine kurze Absicht und fasse gleichartige Schritte zu Gruppen zusammen, ohne Fachwörter. Speichere es mit `save_flow`.“
- „Trag in Auto Wiki beim Projekt ‚Bewässerung‘ einen Verlaufseintrag ein: Version 4, heute haben wir die Regenpause eingebaut, weil sonst bei Regen bewässert wurde. Nutze `project_log`.“ Am Ende einer langen Sitzung: „Fasse zusammen, was wir heute gemacht haben, und trag es als Projektverlauf ein.“
- „Lege eine Wiki-Seite über [Thema] an: suche zuerst mit `ha_auto_wiki.search` nach passenden Seiten, lies sie und lege dann mit `create_page` eine Seite an, die auf sie verweist ([[…]]).“
- „Suche im Wiki nach [Begriff] und fasse zusammen, was das System damit macht und welche Automationen beteiligt sind.“
- „Dokumentiere die neue Automation [Name]: lies ihre Wiki-Seite, schreibe mit `save_note` die Hintergründe dazu (warum sie existiert, was man beachten muss).“
- „Prüfe, welche Automationen noch kein Label haben (Themen-Landkarte, Abschnitt „Ohne Label“), und schlage Labels vor. Setze sie erst nach meinem OK mit `set_label`.“

### 4. Anweisungstext für Claude (Projekt-Anweisungen oder CLAUDE.md)

```text
Das Home-Assistant-Wiki liegt unter /config/wiki (Markdown) und wird automatisch von der
Integration „Auto Wiki“ gepflegt. Nutze die Dienste ha_auto_wiki.* über ha-mcp, statt Dateien direkt zu ändern.
- Lies zuerst die Seite „Das große Ganze“ (overview/big-picture.md) und die Themen-Landkarte (overview/topics.md).
- Suche mit ha_auto_wiki.search, lies mit ha_auto_wiki.get_page.
- Schreibe nie in automatisch erzeugte Seiten, außer über save_note (Notiz anhängen), save_flow (Ablauf einer
  Automation) oder save_explanation (Einleitung von „Das große Ganze“).
- Wissen, das nirgends automatisch erfasst wird (Eigenheiten, Zugangswege, Anleitungen), legst du mit
  ha_auto_wiki.create_page als eigene Seite an. Schreibe verständlich für Einsteiger, ohne technische IDs im Fließtext.
- Schreibe niemals Passwörter, Tokens, API-Schlüssel oder Webhook-IDs ins Wiki.
- Ändere Labels nur nach ausdrücklichem OK (ha_auto_wiki.set_label).
```

### 5. Wo liegt was im Wiki-Ordner?

```text
wiki/
├── index.md             Startseite mit allen Bereichen
├── overview/            Das große Ganze, Themen-Landkarte, Tagesablauf
├── automations/         eine Seite pro Automation (erzeugt, Notizen bleiben erhalten)
├── scripts/             eine Seite pro Skript
├── dashboards/          eine Seite pro Dashboard
├── projects/            eine Seite pro Label (zusammengehörige Teile)
├── areas/, integrations/  Räume und Integrationen
├── technical/           „Nicht zugeordnet“: IDs, die Home Assistant nicht kennt
├── custom/              deine eigenen Seiten (werden nie überschrieben oder gelöscht)
└── _verwaist/           Seiten, deren Automation verschwand, aber Notizen hatten (siehe „Verwaiste Seiten aufräumen“)
```

Erzeugte Seiten tragen in der ersten Zeile eine Markierung. Nur so markierte Dateien fasst Auto Wiki an. Eigene Seiten in `custom/` haben eine eigene Markierung und werden nur von dir, im Panel oder durch Claude geändert.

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

Neue Layouts werden zuerst als Vorabversion (Testzweig `beta/<Name>`, Tag `v<Version>-beta.<Nr>`) bereitgestellt. In HACS: Repository öffnen, ⋮, „Erneut herunterladen“, „Betaversionen anzeigen“ einschalten und die Vorabversion wählen. Nur Panel-Änderungen brauchen keinen Neustart: Datei `frontend/ha-auto-wiki-panel.js` ersetzen und den Browser hart neu laden. Änderungen an Python-Dateien brauchen einen Neustart des HA-Kerns.

## Benutzung

- Das Wiki wird kurz nach dem Start erzeugt und danach **automatisch**, sobald Automationen, Skripte, Dashboards, Entitäten, Geräte, Bereiche oder Labels geändert werden. Mehrere Änderungen innerhalb von 10 Sekunden werden gebündelt.
- Sofort neu erzeugen: Dienst **`ha_auto_wiki.rebuild_now`** oder Button im Panel.
- Die Markdown-Dateien liegen unter `/config/wiki/` (Startseite `index.md`) und lassen sich z. B. mit dem File-Editor, VS Code oder Obsidian lesen. Die Ordnerstruktur steht unter „Wo liegt was im Wiki-Ordner?“.

## Aufbau des Codes

| Datei | Aufgabe |
|---|---|
| `__init__.py` | Einrichten und Entfernen der Integration, Panel anmelden |
| `manager.py` | `WikiManager`: baut das Wiki neu, hält den gespeicherten Zustand (`PERSISTED_STATE`), KI, Notizen, eigene Seiten, Kopie |
| `services.py` | Dienste `ha_auto_wiki.*` |
| `websocket.py` | Befehle für das Panel |
| `mcp_tools.py` | Werkzeuge für KI-Clients (MCP), dieselben auch als Dienste |
| `collector.py` | Liest Registries, geladene Automationen/Skripte (`raw_config`) und Lovelace-Dashboards in ein HA-unabhängiges `Snapshot` |
| `explain.py` | Klartext für Auslöser, Bedingungen und Aktionen (alte und neue Syntax) |
| `quirks.py` | Eigenheiten-Scanner und Entitäts-Extraktion (inkl. Templates) |
| `dashboards.py` | Karten-Analyse und gewichtete Zuordnung von Automationen/Skripten |
| `renderer_markdown.py` | Erzeugt alle Seiten |
| `storage.py` | Schreibt Dateien (im Executor), erhält Notizen, schwärzt Geheimnisse, räumt auf |
| `i18n.py` | Übersetzer `t("schlüssel")` |
| `texts_de.py`, `texts_en.py` | Alle Texte, eine Datei pro Sprache. Neue Texte immer in beiden anlegen (`tests/test_texts.py` prüft fehlende, doppelte und ungenutzte Schlüssel) |
| `frontend/ha-auto-wiki-panel.js` | Seitenleisten-Panel ohne Build-Schritt. Abschnitte (Technik, Notizen …) erkennt es an den Überschriften, die `websocket.py` im Feld `sections` aus den Textdateien mitschickt |

Tests: `pip install -r requirements_test.txt && pytest`. Die Mock-Daten in `tests/mock_data.py` bilden ein Grillthermometer-Projekt mit 4 Fühlern, Zielwert-Helfern, Alarm-Schaltern, Automationen und Dashboard nach.
