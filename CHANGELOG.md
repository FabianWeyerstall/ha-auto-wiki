# Changelog

Versionierung: `0.MINOR.PATCH`. Kleine Verbesserungen erhöhen die letzte Zahl (0.2.1, 0.2.2 …), größere Schritte die mittlere (0.3.0).
Versioning: `0.MINOR.PATCH`. Small improvements bump the last number (0.2.1, 0.2.2 …), bigger steps the middle one (0.3.0).

## 0.13.1

**Deutsch**
- Panel: Welche Abschnitte eingeklappt, in der einfachen Ansicht ausgeblendet oder als Notiz bearbeitbar sind, erkennt das Panel jetzt an den Überschriften, die Home Assistant aus den Textdateien mitschickt. Vorher standen eigene Kopien der deutschen und englischen Überschriften im Panel; wurde eine Überschrift umbenannt, ging das still kaputt.

**English**
- Panel: which sections are folded, hidden in the simple view or editable as notes is now recognised by the headings Home Assistant sends from the text files. Previously the panel kept its own copies of the German and English headings; renaming a heading silently broke this.

## 0.13.0

Ein KI-Ergebnis pro Seite statt zwei.

**Deutsch**
- Automationen und Skripte bekommen von der KI nur noch eines: Absicht und Gruppen („Worum geht es?“, „Was dabei passiert“). Der frühere zusätzliche Abschnitt „KI-Erklärung“ („Idee“ und „Gut zu wissen“) entfällt auf diesen Seiten. Der automatische Text bleibt wie bisher die Grundlage.
- Offene KI-Arbeit (`pending_explanations`, `changes`) heißt jetzt: kein Ablauf, Schritte geändert („bitte prüfen“) oder neue Schritte ohne Gruppe.
- Mit Home-Assistant-KI (AI Task) erzeugt Auto Wiki Absicht und Gruppen selbst (Antwort als JSON).
- `save_explanation` gilt nur noch für „Das große Ganze“. Für Automationen meldet es einen Fehler mit Hinweis auf `save_flow`. Der Kurzbefehl für Claude in der Anleitung ist angepasst.
- Bisher gespeicherte „KI-Erklärungen“ von Automationen werden nicht mehr angezeigt. Sie stehen als offen in `changes` und bekommen beim nächsten Durchlauf Absicht und Gruppen.

**English**
- Automations and scripts now get only one thing from the AI: intent and groups ("What is it about?", "What happens"). The former extra section "AI explanation" ("Idea" and "Good to know") is gone on these pages. The automatic text stays the basis as before.
- Open AI work (`pending_explanations`, `changes`) now means: no flow, steps changed ("please check") or new steps without a group.
- With Home Assistant AI (AI Task), Auto Wiki creates intent and groups itself (answer as JSON).
- `save_explanation` now only applies to "The big picture". For automations it reports an error pointing to `save_flow`. The quick start for Claude in the README is updated.
- Previously stored "AI explanations" of automations are no longer shown. They are listed as open in `changes` and get intent and groups on the next run.

## 0.12.0

Weniger Einstellungen, gleiche Wiki-Seiten.

**Deutsch**
- KI-Erklärungen gibt es nur noch über zwei Wege: MCP (dein KI-Assistent, nichts wird gesendet) und Home-Assistant-KI (AI Task). Die direkten Anbieter Anthropic und OpenAI-kompatibel sind entfallen, ebenso die Felder API-Schlüssel, Modell und Server-Adresse. Wer AI Task nutzt, wählt Cloud oder lokales Modell (z. B. Ollama) in Home Assistant selbst.
- Beim Update wird ein gespeicherter API-Schlüssel aus der Konfiguration gelöscht und ein direkter Anbieter auf MCP umgestellt (Hinweis im Log). Vorhandene KI-Texte bleiben sichtbar, bis sie neu erklärt werden.
- Panel: „Ansicht anpassen“ (Abschnitte je Seitentyp umsortieren oder ausblenden) entfällt. Der Schalter „Einfache Ansicht / Alle Details“ bleibt. Die Einstellung lag nur im jeweiligen Browser und war für Laien eher verwirrend.

**English**
- AI explanations now come only two ways: MCP (your AI assistant, nothing is sent) and Home Assistant AI (AI Task). The direct providers Anthropic and OpenAI-compatible are gone, as are the fields API key, model and server URL. With AI Task you choose a cloud or local model (e.g. Ollama) in Home Assistant itself.
- On update, a stored API key is deleted from the configuration and a direct provider is switched to MCP (note in the log). Existing AI texts stay visible until they are explained again.
- Panel: "Customize view" (reorder or hide sections per page type) is gone. The switch "Simple view / All details" stays. The setting was only stored in the browser and tended to confuse beginners.

## 0.11.5

**Deutsch**
- Fehler behoben: Das Datum, an dem eine Seite verwaist ist, wurde nicht gespeichert. Nach jedem Neustart begann die 30-Tage-Frist für „Verwaiste Seiten automatisch löschen“ von vorn.
- Neuer Hinweis im Log, wenn Auto Wiki keine Automationen, Skripte oder Dashboards lesen kann, weil ein Home-Assistant-Update eine interne Schnittstelle geändert hat. Vorher blieb das Wiki dann still leer.
- Code aufgeteilt: `__init__.py` (über 1.000 Zeilen) in `manager.py`, `services.py` und `websocket.py`. Die eine Auto-Wiki-Instanz wird an einer Stelle gesucht statt zwölfmal kopiert. Der gespeicherte Zustand ist in `PERSISTED_STATE` beschrieben.

**English**
- Fixed: the date a page became orphaned was not stored. After every restart the 30-day period for "delete orphaned pages automatically" started over.
- New log message when Auto Wiki cannot read automations, scripts or dashboards because a Home Assistant update changed an internal interface. Previously the wiki then stayed silently empty.
- Code split: `__init__.py` (over 1,000 lines) into `manager.py`, `services.py` and `websocket.py`. The single Auto Wiki instance is looked up in one place instead of twelve copies. The stored state is described in `PERSISTED_STATE`.

## 0.11.4

Aufräumen ohne sichtbare Änderung im Wiki (alle Seiten werden Zeichen für Zeichen gleich erzeugt).

**Deutsch**
- Texte neu geordnet: eine Datei pro Sprache (`texts_de.py`, `texts_en.py`), jeder Schlüssel genau einmal. Bisher wurden 12 Texte an späterer Stelle still überschrieben; 12 ungenutzte Texte entfernt. Ein neuer Test meldet fehlende, doppelte und ungenutzte Schlüssel.
- Ungenutzte Imports und leere f-Strings entfernt.
- Vorabversionen entstehen jetzt auf Testzweigen `beta/<Name>` (Tag `v<Version>-beta.<Nr>`) statt auf dem alten Zweig `design-v2`.

**English**
- Texts reorganised: one file per language (`texts_de.py`, `texts_en.py`), every key exactly once. Previously 12 texts were silently overwritten further down; 12 unused texts removed. A new test reports missing, duplicate and unused keys.
- Removed unused imports and empty f-strings.
- Pre-releases are now built from test branches `beta/<name>` (tag `v<version>-beta.<number>`) instead of the old `design-v2` branch.

## 0.11.3

**Deutsch**
- Gültige KI-Zusammenfassung (Absicht und Gruppen, nichts „bitte prüfen“) steht jetzt ganz oben und ersetzt dort „Kurz gesagt“ und „Was passiert dann?“. Der automatisch erzeugte Text (Zweck mit Muster, Kurz gesagt, So läuft es ab, Was passiert dann?, Was wird beeinflusst?) steht eingeklappt unter „Automatisch erzeugte Beschreibung“ vor den technischen Details. Die Ablauf-Kacheln im Panel entfallen dann.
- Ist etwas „bitte prüfen“, kommt der automatische Text wieder nach oben.
- Die Absicht wird als „bitte prüfen“ markiert, wenn nach einem Umbau keine Gruppe mehr passt.
- Der Hinweis „kann von KI erweitert werden“ steht nicht mehr neben jeder Zusammenfassung; offene Schritte werden gezählt.

**English**
- A valid AI summary (intent and groups, nothing "please check") is now at the very top and replaces "In short" and "What happens then?" there. The automatically generated text (purpose with pattern, In short, How it plays out, What happens then?, What does it affect?) is folded under "Automatic description" before the technical details. The flow tiles in the panel are then left out.
- If something is "please check", the automatic text moves back to the top.
- The intent is marked "please check" when no group matches any more after a rebuild of the automation.
- The hint "can be extended by AI" no longer appears next to every summary; open steps are counted instead.

## 0.11.2

**Deutsch**
- README aufgeteilt: `README.md` ist jetzt komplett Deutsch, `README.en.md` komplett Englisch, mit Sprachumschalter oben. Kein Sprachmix mehr innerhalb einer Seite.
- README auf Stand gebracht: Dienste `get_steps`, `save_flow`, `orphans`, `delete_orphans`, `export`, `backup_now`, Werkzeuge `wiki_changes`/`wiki_get_steps`/`wiki_save_flow`/`wiki_project_log`, Tabelle aller Einstellungen, Abschnitte „Ablauf in Alltagssprache“ und „Verwaiste Seiten aufräumen“.

**English**
- README split: `README.md` is now entirely German, `README.en.md` entirely English, with a language switch at the top. No more mixed languages within one page.
- README brought up to date: services `get_steps`, `save_flow`, `orphans`, `delete_orphans`, `export`, `backup_now`, tools `wiki_changes`/`wiki_get_steps`/`wiki_save_flow`/`wiki_project_log`, a table of all settings, sections "Flow in plain language" and "Cleaning up orphaned pages".

## 0.11.1

**Deutsch**
- Die Zeile-für-Zeile-Anzeige „Schritt für Schritt“ ist ersetzt: Claude oder Gemini schreibt jetzt eine kurze Absicht („Worum geht es?“) und fasst gleichartige Schritte zu Gruppen zusammen („Erdgeschoss: 8 Rollläden öffnen“), in Alltagssprache. Die Kennzeichnung steht einmal am Ende, nicht pro Zeile. Neuer Dienst/neues Werkzeug `save_flow` (ersetzt `save_step_explanations`), `get_steps` zeigt Schritte, Gruppen und noch nicht erklärte Schritte.
- Gruppen hängen an ihren Schritten und bleiben bei Änderungen erhalten; ein geänderter Schritt markiert nur seine Gruppe als „bitte prüfen“.

**English**
- The line-by-line "Step by step" view is replaced: Claude or Gemini now writes a short intent ("What is it about?") and groups similar steps ("Ground floor: open 8 shutters") in plain language. The label appears once at the end, not per line. New service/tool `save_flow` (replaces `save_step_explanations`); `get_steps` shows steps, groups and steps not explained yet.
- Groups stay attached to their steps and survive changes; a changed step marks only its own group "please check".

## 0.11.0

**Deutsch**
- Erklärungen pro Schritt: Claude oder Gemini kann über MCP jeden Schritt einer Automation oder eines Skripts in Alltagssprache erklären (neue Dienste/Werkzeuge `get_steps` und `save_step_explanations`). Die Seite zeigt dann „Schritt für Schritt“ mit dem automatischen Text als Fallback; Schritte ohne Erklärung tragen den Hinweis „kann von KI erweitert werden“.
- Die Erklärungen hängen am Schritt (Name, sonst Inhalt), nicht an der Position, und bleiben erhalten, wenn die Automation geändert wird. Nur ein geänderter Schritt wird als „bitte prüfen“ markiert.
- Verwaiste Seiten: neue Seite „Verwaiste Seiten“ (Technik) mit Datum und Löschdatum, Dienste `orphans` und `delete_orphans` zum Selbstlöschen, und die Option „Verwaiste Seiten nach 30 Tagen löschen“ (Standard aus).

**English**
- Per-step explanations: Claude or Gemini can explain every step of an automation or script in plain language via MCP (new services/tools `get_steps` and `save_step_explanations`). The page then shows "Step by step" with the automatic text as fallback; steps without an explanation carry the tag "can be extended by AI".
- Explanations belong to the step (name, otherwise content), not its position, and survive changes to the automation. Only a changed step is marked "please check".
- Orphaned pages: new page "Orphaned pages" (technical) with date and deletion date, services `orphans` and `delete_orphans` to delete them yourself, and the option "Delete orphaned pages after 30 days" (off by default).

## 0.10.1

**Deutsch**
- Neuer Schalter in den Einstellungen: „secrets.yaml zum Schwärzen abgleichen“ (Standard an). Die Beschreibung und die Anleitung erklären, dass Auto Wiki die Datei nur zum Schwärzen liest, weil Home Assistant sie ohnehin selbst einliest. Ausgeschaltet öffnet Auto Wiki die secrets.yaml nicht und schwärzt nur nach Mustern.

**English**
- New setting "Check secrets.yaml to redact values" (on by default). Its description and the README explain that Auto Wiki reads the file only for redaction, because Home Assistant reads it anyway. When off, Auto Wiki never opens secrets.yaml and redacts by patterns only.

## 0.10.0

**Deutsch**
- Projektseiten mit Verlauf für große Eigenentwicklungen (Garagensteuerung, Bewässerung …): neuer Dienst und neues Werkzeug `ha_auto_wiki.project_log` / `wiki_project_log`. Claude oder Gemini trägt per MCP ein, was wann gemacht wurde (optional Version, Grund, Wer, Beschreibung, Stand, beteiligte Teile). Die Seite (Kategorie „Projekte“) wird bei Bedarf angelegt, neue Einträge stehen oben, alte bleiben unverändert. Gespeichert wie eigene Seiten: übersteht Neustarts und Neuerzeugung.

**English**
- Project pages with a history for big self-built systems (garage control, irrigation …): new service and tool `ha_auto_wiki.project_log` / `wiki_project_log`. Claude or Gemini records via MCP what was done when (optional version, reason, author, description, state, parts involved). The page (category "Projects") is created on demand, new entries go on top, old ones stay unchanged. Stored like custom pages: survives restarts and regeneration.
## 0.9.4

**Deutsch**
- Seitenleiste: Themen und Oberpunkte, in denen man gerade ist, ließen sich nicht einklappen (sie klappten sofort wieder auf). Jetzt klappt ein Bereich nur beim Wechsel der Seite von selbst auf; Einklappen bleibt danach bestehen, auch wenn die App verlassen und wieder geöffnet wird (iPhone). Der Zustand der Themen wird gespeichert.

**English**
- Sidebar: groups and topics containing the current page could not be collapsed (they re-opened immediately). Now a section only opens by itself when you navigate to a page; collapsing it afterwards sticks, also after leaving and re-opening the app (iPhone). Topic state is now saved.

## 0.9.3

**Deutsch**
- Neuer Dienst und neues Werkzeug „Was hat sich geändert?“ (`ha_auto_wiki.changes` bzw. `wiki_changes`): zeigt Claude, was noch eine KI-Erklärung braucht (höchstens 50 pro Aufruf) und welche Seiten zuletzt neu, geändert oder entfernt wurden. Funktioniert auch ohne KI-Erklärungen. Gespeicherte Erklärungen und Notizen bleiben erhalten.
- Anleitung: fertiger Kurzbefehl „Update das Wiki, höchstens 50 Seiten auf einmal“ zum Kopieren.

**English**
- New service and tool "What changed?" (`ha_auto_wiki.changes` / `wiki_changes`): shows Claude what still needs an AI explanation (at most 50 per call) and which pages were added, changed or removed lately. Works without AI explanations too. Stored explanations and notes are kept.
- Guide: ready-made short command "Update the wiki, at most 50 pages at once" to copy.

## 0.9.2

**Deutsch**
- Im Panel (unten) und im README steht jetzt, dass das Wiki bei jedem Neustart und nach Änderungen automatisch neu erstellt wird und was dabei erhalten bleibt.

**English**
- The panel (at the bottom) and the README now say that the wiki is rebuilt automatically on every restart and after changes, and what is kept.

## 0.9.1

**Deutsch**
- README: Knöpfe „In HACS öffnen“ und „Integration hinzufügen“ zum direkten Installieren in Home Assistant.

**English**
- README: "Open in HACS" and "Add integration" buttons to install directly in Home Assistant.

## 0.9.0

**Deutsch**
- Einrichtungsassistent neu: ein echter Schritt-für-Schritt-Ablauf mit „Weiter“ und „Zurück“. Er fragt, für wen das Wiki ist und wozu das System da ist, geht dann jeden Abschnitt der Notfallseite einzeln durch (Router, Strom, Neustart, Wen anrufen, Passwörter-Fundort …) und bietet an, Automationen ohne Label einem Thema zuzuordnen. Am Ende stehen eine Zusammenfassung und ein Stand: was ausgefüllt ist und welche Automationen noch keine Notiz haben, mit Links.
- Alle Felder sind freiwillig. Die Antworten werden dauerhaft gespeichert und beim erneuten Öffnen vorausgefüllt.
- Wiederholtes Speichern ersetzt den früheren Text in „Idee und Vision“ und auf der Notfallseite, statt ihn erneut anzuhängen. Eigene Abschnitte und Notizen bleiben unberührt.
- Der Assistent erscheint nur beim ersten Start. Danach ist er über den Knopf „Einrichtung ändern“ auf der Startseite erreichbar.
- Landkarte: Ein Klick irgendwo auf eine Bubble oder Kachel öffnet direkt die Seite, nicht nur ein Klick auf den Namen.

**English**
- New setup assistant: a real step-by-step flow with "Next" and "Back". It asks who the wiki is for and what the system is for, then walks through each section of the emergency page (router, power, restart, who to call, where the passwords are …) and offers to assign automations without a label to a topic. It ends with a summary and a status: what is filled in and which automations still have no note, with links.
- All fields are optional. Answers are stored permanently and prefilled when reopened.
- Saving again replaces the earlier text in "Idea and vision" and on the emergency page instead of appending it again. Your own sections and notes are left alone.
- The assistant only appears on first start. Afterwards it is reachable via the "Change setup" button on the start page.
- Map: clicking anywhere on a bubble or tile opens the page, not only clicking the name.

## 0.8.2

**Deutsch**
- Formatierungsleiste über dem Textfeld, beim Bearbeiten von Notizen und eigenen Seiten: Überschrift, Fett, Kursiv, Liste, Link und Hinweisbox. Ein Tipp setzt das Markdown um die markierte Stelle, ein zweiter Tipp nimmt es wieder weg. Große Tasten für Touch, auf dem Handy nur mit Symbolen. Die Vorschau gibt es weiter.

**English**
- Formatting bar above the text field when editing notes and custom pages: heading, bold, italic, list, link and callout box. One tap adds the Markdown around the selection, a second tap removes it. Large touch targets, icons only on phones. The preview is unchanged.

## 0.8.1

**Deutsch**
- Mobil: Die Sicherheits-Punkte (●, ◐, ○) werden jetzt als gezeichnete Punkte angezeigt statt als Textzeichen, die auf dem iPhone unvollständig erschienen. Die Themenkacheln zeigen den Punkt vor dem Namen.
- Der Menü-Knopf oben (Seitenleiste ein-/ausklappen) und die Knöpfe Zurück, Export und Neu erzeugen sind jetzt eigene Knöpfe und funktionieren zuverlässig per Fingertipp.
- Einrichtungsassistent: zeigt „Wird gespeichert …“ und danach „Gespeichert.“, ein zweiter Tipp während des Speicherns wird ignoriert.
- Neu: Logo und Icon, LICENSE (MIT), Badges in der README.

**English**
- Mobile: the confidence dots (●, ◐, ○) are now drawn shapes instead of text characters, which rendered incompletely on iPhone. Topic tiles show the dot before the name.
- The top menu button (collapse/expand sidebar) and the Back, Export and Rebuild buttons are now plain buttons that respond reliably to touch.
- Setup assistant: shows "Saving …" and then "Saved."; a second tap while saving is ignored.
- New: logo and icon, LICENSE (MIT), README badges.

## 0.8.0

**Deutsch**
- Kopie außerhalb von Home Assistant: in den Optionen einen Ordner angeben (z. B. NAS-Freigabe). Wöchentlich entsteht dort eine geschwärzte ZIP-Kopie (die letzten 8 bleiben). Das Panel zeigt das Datum der letzten Kopie oder eine Warnung. Dienst `ha_auto_wiki.backup_now` für sofort.
- Lesezugang: neue Option „Alle Benutzer dürfen das Wiki lesen“ (standardmäßig aus). Nicht-Administratoren sehen das Wiki nur lesend, ohne technische Details, YAML und Bearbeiten.

**English**
- Copy outside Home Assistant: set a folder in the options (e.g. a NAS share). A redacted ZIP copy is written there weekly (the last 8 are kept). The panel shows the date of the last copy or a warning. Service `ha_auto_wiki.backup_now` for immediate.
- Read access: new option "Let all users read the wiki" (off by default). Non-administrators see the wiki read-only, without technical details, YAML and editing.

## 0.7.0

**Deutsch**
- Einfach / Alles: Seiten zeigen standardmäßig die einfache Ansicht für Menschen ohne Technikwissen (Zweck, Ablauf, Zusammenhänge, „Wenn es nicht klappt“, Notizen). Technische Details, Eigenheiten, beteiligte Entitäten und das Verbindungsdiagramm sind ausgeblendet. Der Knopf oben auf der Seite schaltet auf „Alle Details sichtbar“ um, die Wahl wird im Browser gemerkt.
- Seite „Wenn etwas nicht geht“: neue Abschnitte „Wo sind die Passwörter?“ (nur der Hinweis, wo sie liegen), „Abos und Konten“, „Datensicherung“ und „Wartung“. Bestehende Seiten bekommen sie einmal unten angehängt, nichts Vorhandenes wird verändert.

**English**
- Simple / All: pages show the simple view for people without technical knowledge by default (purpose, flow, connections, "If it does not work", notes). Technical details, quirks, entities involved and the connection diagram are hidden. The button at the top of the page switches to "All details visible"; the choice is remembered in the browser.
- "When something stops working" page: new sections "Where are the passwords?" (only the pointer to where they are), "Subscriptions and accounts", "Backups" and "Maintenance". Existing pages get them appended once at the bottom; nothing existing is changed.

## 0.6.2

**Deutsch**
- Schutz vor unvollständigen Läufen: Würden auf einmal auffällig viele Seiten entfallen (mehr als ein Drittel, mindestens 6), wird nichts verwaist oder gelöscht, nur ins Log geschrieben.
- Wurde beim Speichern einer Notiz oder eigenen Seite etwas als Geheimnis durch *** ersetzt, sagt das Panel jetzt, wie viele Stellen.
- „Idee und Vision“: Eigene `##`-Überschriften darin werden zu `###`, damit der Abschnitt nicht abgeschnitten wird.
- Ausgabeordner darf nicht in `www`, `.storage`, `custom_components`, `deps`, `backups` oder `tts` liegen (`www` ist ohne Anmeldung erreichbar).
- Gleichnamige YAML-Automationen ohne `id` überschreiben sich nicht mehr, die Notfallseite wird nicht doppelt angelegt, externe Links im Panel nur noch `http(s)` und `mailto`, Schwärzen ist schneller (Varianten werden einmal berechnet).

**English**
- Protection against incomplete runs: if suddenly many pages would disappear (more than a third, at least 6), nothing is orphaned or deleted, only logged.
- If something was replaced by *** as a possible secret while saving a note or custom page, the panel now says how many places.
- "Idea and vision": your own `##` headings inside it become `###` so the section is not cut off.
- The output folder must not be inside `www`, `.storage`, `custom_components`, `deps`, `backups` or `tts` (`www` is reachable without login).
- Same-named YAML automations without `id` no longer overwrite each other, the emergency page is not created twice, external links in the panel only allow `http(s)` and `mailto`, redaction is faster (variants computed once).

## 0.6.1

**Deutsch**
- Notizen gehen nicht mehr verloren: Verschwindet eine Seite mit Notiz ein zweites Mal, bleibt die ältere Kopie in `_verwaist` erhalten (neue Kopie als `name.2.md`). Kommt eine Seite zurück, werden Notiz und „Idee und Vision“ aus `_verwaist` wieder eingesetzt.
- Dienste (`ha_auto_wiki.*`) sind nur für Administratoren aufrufbar; Aufrufe ohne Benutzer (Automationen, Add-ons mit Systemrechten) bleiben erlaubt.
- Schwärzen: Kurze einfache Werte aus `secrets.yaml` (z. B. `home`, `1883`) zerstören keinen Text mehr, werden aber weiterhin hinter Schlüsselwörtern und in URL-Zugangsdaten geschwärzt. `secrets.yaml` in Unterordnern wird jetzt auch gelesen.
- „Notiz prüfen?“ meldet sich nicht mehr nach einem Update von Auto Wiki auf allen Seiten, nur bei echten Änderungen am System.

**English**
- Notes are no longer lost: if a page with a note disappears a second time, the older copy in `_verwaist` is kept (new copy as `name.2.md`). When a page returns, its note and "Idea and vision" are restored from `_verwaist`.
- Services (`ha_auto_wiki.*`) can only be called by administrators; calls without a user (automations, add-ons with system rights) stay allowed.
- Redaction: short simple values from `secrets.yaml` (e.g. `home`, `1883`) no longer wreck text, but are still redacted after key words and in URL credentials. `secrets.yaml` in sub folders is now read too.
- "Check your note?" no longer fires on all pages after an Auto Wiki update, only for real changes to the system.

## 0.6.0

**Deutsch**
- Einrichtungsassistent: Auf der Übersichtsseite erscheint beim ersten Mal eine kurze Karte mit Fragen: „Wer soll das Wiki später verstehen können?“ (Familie, Hinterbliebene, wer das Haus übernimmt, ich selbst), wer genau, wozu das System da ist und wer bei Problemen hilft. Die Antworten landen in „Idee und Vision“ und auf der Seite „Wenn etwas nicht geht“. „Später“ blendet die Karte aus, über den Knopf „Einrichtungsassistent“ auf der Übersicht lässt sie sich jederzeit wieder öffnen.

**English**
- Setup assistant: the overview page shows a short card the first time, asking "Who should be able to understand this wiki later?" (family, survivors, whoever takes over the house, myself), who exactly, what the system is for and who helps when something goes wrong. The answers go to "Idea and vision" and to the "When something stops working" page. "Later" hides the card; the "Setup assistant" button on the overview reopens it at any time.

## 0.5.1

**Deutsch**
- Glossar im Text: Fachwörter (Entität, Helfer, Auslöser, Template, Label …) sind beim ersten Vorkommen auf jeder Seite gepunktet unterstrichen. Antippen zeigt die Erklärung aus dem Glossar mit Link zum ganzen Glossar.
- „Notiz prüfen?“: Hat sich eine Seite geändert, nachdem du deine Notiz gespeichert oder bestätigt hast, erscheint oben ein Hinweis mit „Notiz passt noch“. Notizen, die vor diesem Update schon da waren, gelten ab dem ersten Lauf als aktuell. Neue KI-Erklärungen zählen ebenfalls als Änderung der Seite.

**English**
- Glossary in the text: technical terms (entity, helper, trigger, template, label …) are dotted-underlined at their first occurrence on each page. Tapping shows the explanation from the glossary with a link to the full glossary.
- "Check your note?": if a page changed after you saved or confirmed your note, a notice with "Note is still correct" appears at the top. Notes that existed before this update count as current from the first run. New AI explanations also count as a page change.

## 0.5.0

**Deutsch**
- Fehlersuche: Jede Automations- und Skriptseite hat den Abschnitt „Wenn es nicht klappt“ mit Prüfschritten in Laiensprache: eingeschaltet? lief sie? stimmt der Auslöser? sind die Bedingungen erfüllt? funktionieren die beteiligten Geräte? Dazu ein Link zum Ablauf des letzten Laufs in Home Assistant. Alles stammt aus der Automation selbst, nichts ist geraten, und der Abschnitt lässt sich wie die anderen ausblenden.

**English**
- Troubleshooting: every automation and script page has an "If it does not work" section with plain-language checks: switched on? did it run? is the trigger right? are the conditions met? do the devices involved work? Plus a link to the last run's trace in Home Assistant. Everything comes from the automation itself, nothing is guessed, and the section can be hidden like the others.

## 0.4.2

**Deutsch**
- Seite „Wenn etwas nicht geht“: zusätzlicher optionaler Abschnitt „Für Gäste“ (für neu angelegte Seiten).

**English**
- "When something stops working" page: additional optional "For guests" section (for newly created pages).

## 0.4.1

**Deutsch**
- Neue eigene Seite „Wenn etwas nicht geht“ (einmalig angelegt, unter „Eigene Seiten“): leere Abschnitte für Router/Internet, Strom, Home Assistant neu starten, Licht von Hand bedienen und „Wen anrufen“. Du trägst alles selbst ein, nichts wird geraten. Wird sie gelöscht, kommt sie nicht wieder.
- Überblick: kurze Anleitung „So bleibt das Wiki verständlich“ (Labels und Bereiche sauber pflegen) mit Links zur Label- und Bereichsverwaltung und zu „Ohne Label“.

**English**
- New custom page "When something stops working" (created once, under "Custom pages"): empty sections for router/internet, power, restarting Home Assistant, operating lights by hand and "Who to call". You fill everything in; nothing is guessed. If deleted it does not come back.
- Overview: short guide "How to keep the wiki understandable" (keep labels and areas tidy) with links to label and area management and to "No label".

## 0.4.0

**Deutsch**
- Änderungsverlauf: neue Seite „Technik › Änderungsverlauf“ zeigt, welche Seiten neu, geändert oder entfernt wurden (nach Tag). Gespeichert werden nur Pfad, Titel und ein Hash, kein Inhalt; Erzeugungszeit und letzte Auslösung zählen nicht als Änderung. Die Aufzeichnung beginnt mit dem ersten Lauf nach dem Update.
- Export: Knopf „Wiki als ZIP exportieren“ im Panel (Download, erneut geschwärzt) und Dienst `ha_auto_wiki.export` (schreibt nach `/config/ha_auto_wiki_exports/`, die letzten 5 bleiben).

**English**
- Change history: new page "Technical › Change history" lists new, changed and removed pages by day. Only path, title and a hash are stored, never content; generation time and last-triggered do not count as changes. Recording starts with the first run after the update.
- Export: "Export wiki as ZIP" button in the panel (download, redacted again) and the `ha_auto_wiki.export` service (writes to `/config/ha_auto_wiki_exports/`, the last 5 are kept).

## 0.3.2

**Deutsch**
- Überblick: installierte Add-ons (Home Assistant OS/Supervised) werden unter „Zusatzprogramme“ aufgelistet und gehen in die KI-Fakten ein. Ohne Supervisor steht ein Hinweis.
- Ansicht anpassen: Abschnitte lassen sich auch auf Touch-Geräten über den Griff ⠿ umsortieren (zusätzlich zu ‹ ›).

**English**
- Overview: installed add-ons (Home Assistant OS/Supervised) are listed under "Add-ons" and feed the AI facts. A note is shown without Supervisor.
- Customise view: sections can be reordered on touch devices via the ⠿ handle (in addition to ‹ ›).

## 0.3.1

**Deutsch**
- Eigene Seiten: Vorschau-Knopf im Editor (Markdown wird gerendert, `[[Links]]` hervorgehoben).
- Mehrere Automationen/Skripte auf einmal labeln: Auswahl-Kästchen und Sammel-Label in „Ohne Label“. Der Dienst `set_label` nimmt jetzt auch eine Liste von Entitäten (Antwort: `labelled`/`failed`).

**English**
- Custom pages: preview button in the editor (Markdown rendered, `[[links]]` highlighted).
- Label several automations/scripts at once: checkboxes and a bulk label under "No label". The `set_label` service now also accepts a list of entities (response: `labelled`/`failed`).

## 0.3.0

**Deutsch**
- Eigene Wiki-Seiten: im Seitenbaum unter „Eigene Seiten“ mit „Neue Seite“, Markdown-Editor (Titel, Kategorie, Themen-Labels, Text), Bearbeiten und Löschen (mit Rückfrage). Gespeichert in `custom/`, vom Generator nie überschrieben oder gelöscht, mit Schwärzen vor dem Speichern. Verweise mit `[[Titel]]`, Labels ordnen die Seite der Themen-Landkarte und dem Diagramm zu, Suche und Filter „Eigene Seiten“.
- Neue Dienste für Claude: `create_page`, `update_page`, `delete_page` (Claude ändert nur selbst angelegte Seiten, sie sind als „von Claude angelegt“ markiert).
- Ansicht anpassen: Abschnitte lassen sich per Ziehen oder mit ‹ › umsortieren, ein-/ausblenden und die Einstellungen gelten je Seitentyp (Automationen, Skripte, Projekte …).
- README: neuer Abschnitt „Mit Claude arbeiten“ mit Verbindung, allen Diensten mit Beispielen, Aufträgen zum Kopieren, Anweisungstext und Ordnerstruktur.

**English**
- Custom wiki pages: in the page tree under "Custom pages" with "New page", a Markdown editor (title, category, topic labels, text), edit and delete (with confirmation). Stored in `custom/`, never overwritten or deleted by the generator, redacted before saving. `[[Title]]` links, labels place the page in the topic map and diagram, search and the "Custom pages" filter.
- New services for Claude: `create_page`, `update_page`, `delete_page` (Claude only changes pages it created itself; they are marked "created by Claude").
- Customize view: sections can be reordered by dragging or with ‹ ›, shown or hidden, and settings apply per page type (automations, scripts, projects …).
- README: new section "Working with Claude" with connection, all services with examples, prompts to copy, instruction text and folder structure.

## 0.2.6

**Deutsch**
- Seitenleiste: Oberpunkte (Zuhause, Themen, Bereiche, Integrationen, Dashboards, Glossar, Technik) mit Icon, fett und einklappbar; der Bereich und der Eintrag, in dem du gerade bist, sind farbig mit Balken markiert, auch wenn der Bereich eingeklappt ist. Ein-/Ausgeklapptes bleibt gespeichert.
- Ansicht anpassen: Pro Seite einen Knopf „Ansicht anpassen“, mit dem man Abschnitte (Kurzfassung, Eigenheiten, Verbindungen, Technische Details …) ein- und ausblendet. Gilt für alle Seiten, bleibt im Browser gespeichert, das Inhaltsverzeichnis passt sich an. Die zuletzt gelesene Seite wird gemerkt.
- Listen, die nur aus Verweisen bestehen, erscheinen als Chips, mit Beschreibung als Kacheln.

**English**
- Sidebar: top-level items (Home, Topics, Areas, Integrations, Dashboards, Glossary, Technical) with icon, bold and collapsible; the section and entry you are in are highlighted with a bar, even when the section is collapsed. Expanded/collapsed state is remembered.
- Customize view: a "Customize view" button per page to show or hide sections (summary, quirks, connections, technical details …). Applies to all pages, is stored in the browser, and the table of contents follows. The last page read is remembered.
- Lists that only consist of links appear as chips, with a description as tiles.

## 0.2.5

**Deutsch**
- Neues Layout: Seitenbaum links (Zuhause, Themen mit Zähler, weitere Seiten, Technik), „Auf dieser Seite“ rechts, Strg+K für die Suche.
- Seitenkopf mit Chips (an/aus, zuletzt ausgelöst, Label, Hinweise), Kurzfassung als farbige Karte, Ablauf als Kacheln „Wenn → Und nur wenn → Dann“, Technik eingeklappt.
- Handy: Suche oben fest, ☰ öffnet den Seitenbaum, „Auf dieser Seite“ als Auswahlfeld, Kacheln untereinander.
- Nicht zuordenbare IDs stehen nur noch auf der Seite „Technik › Nicht zugeordnet“ (mit Verweis, wo sie vorkommen).
- Themenseiten zeigen einen kleinen Verbindungs-Graphen, Klick springt zur Seite.
- KI-Erklärungen gehen nie mehr verloren: der Cache wird nicht mehr aufgeräumt, und ändert sich eine Automation, bleibt die letzte Erklärung sichtbar (als „veraltet“ markiert), bis eine neue da ist.
- Diagramm: „Wiki-Seite öffnen“ führt bei einem Thema zur Themenseite (sonst zum Abschnitt in der Landkarte), bei Dashboards und Bereichen zur passenden Seite. Themen-Landkarte und Tagesablauf stehen nicht mehr doppelt im Seitenbaum, sie bleiben im Reiter „Landkarte“.
- Seitenbaum: Aufklappen eines Themas navigiert nicht mehr zur Landkarte, nur der Titel öffnet die Themenseite.
- Der Chip „Hinweise“ heißt jetzt „Eigenheiten“, hat eine Erklärung als Tooltip und springt zum Abschnitt.

**English**
- New layout: page tree on the left (Home, Topics with counts, more pages, Technical), "On this page" on the right, Ctrl+K for search.
- Page header with chips (on/off, last triggered, label, notes), summary as a coloured card, flow as tiles "When → Only if → Then", technical parts collapsed.
- Phone: search fixed at the top, ☰ opens the page tree, "On this page" as a select, tiles stacked.
- Unassignable IDs now only appear on "Technical › Unassigned" (with where they are used).
- Topic pages show a small connections graph; click jumps to the page.
- AI explanations are never lost any more: the cache is no longer pruned, and when an automation changes the last explanation stays visible (marked "outdated") until a new one exists.
- Diagram: "Open wiki page" leads to the topic page for a topic (otherwise to its section in the map), and to the matching page for dashboards and areas. Topic map and daily routine are no longer duplicated in the page tree; they stay in the "Map" tab.
- Page tree: expanding a topic no longer jumps to the map; only the title opens the topic page.
- The "notes" chip is now called "quirks", has an explanatory tooltip and jumps to the section.

## 0.2.4

**Deutsch**
- Handy im Hochformat: Das Suchfeld bleibt oben immer sichtbar, auch beim Lesen einer Seite. Beim Tippen erscheint die Trefferliste.
- Entitäten-IDs, die Home Assistant nicht kennt (gelöscht, umbenannt), stehen nicht mehr als Rohzeilen in den Tabellen, sondern eingeklappt unter „Nicht zuordenbar“ mit Erklärung.

**English**
- Phone in portrait: the search field stays visible at the top, also while reading a page. Typing shows the result list.
- Entity IDs that Home Assistant does not know (deleted, renamed) no longer appear as raw table rows but collapsed under "Unassigned" with an explanation.

## 0.2.3

**Deutsch**
- Themen-Landkarte: neuer Abschnitt „Ohne Label“ mit allen Automationen und Skripten ohne Label, dem Vorschlag von Auto Wiki (vorhandenes oder neues Label), einem Link zur Automation in Home Assistant und zur Label-Verwaltung.
- Panel (Reiter Landkarte): Labels direkt setzen, einzeln oder „Alle Vorschläge übernehmen“. Das Label wird in der Entity-Registry von Home Assistant gespeichert, vorhandene Labels bleiben, fehlende werden auf Wunsch angelegt.
- Neuer Dienst `ha_auto_wiki.set_label` (für Claude/ha-mcp) und Websocket-Befehl `ha_auto_wiki/set_label` (nur Admins).

**English**
- Topic map: new section "Without a label" listing automations and scripts without a label, Auto Wiki's suggestion (existing or new label), and links to the automation in Home Assistant and to label management.
- Panel (Map tab): set labels directly, one by one or "Apply all suggestions". The label is stored in Home Assistant's entity registry; existing labels stay, missing ones are created on request.
- New service `ha_auto_wiki.set_label` (for Claude/ha-mcp) and websocket command `ha_auto_wiki/set_label` (admins only).

## 0.2.2

**Deutsch**
- Diagramm: füllt jetzt die verfügbare Höhe (mindestens 500 px) statt nur 100–200 px auf dem Desktop, passt sich der Fenstergröße an und hat einen Vollbild-Knopf.

**English**
- Diagram: now fills the available height (at least 500 px) instead of only 100–200 px on desktop, follows window resizing and has a fullscreen button.

## 0.2.1

**Deutsch**
- Sicherheit: Alles, was Auto Wiki schreibt, wird jetzt als letzter Schritt der Schreibfunktion geschwärzt (Seiten, erhaltene Notizen, verwaiste Seiten, KI-Cache, Diagramm-Daten, Fehlermeldungen). Schon vorhandene Dateien aus älteren Versionen werden beim nächsten Neuaufbau nachträglich gesäubert.
- Neuer, zentraler Schwärzer (`redaction.py`): verschachtelte `secrets.yaml`-Werte (auch kodiert), Schlüsselnamen wie password/token/api_key/secret/authorization/webhook_id/psk/pin/serial, URLs mit `user:pass@`, Token in Query-Parametern, Webhook-Pfade, Bearer/JWT, bekannte Schlüsselpräfixe, MAC-Adressen, lange Zufallszeichenketten, mehrzeilige Blöcke.
- Logs und Fehlermeldungen enthalten keine YAML-Auszüge und keine Tracebacks mehr.
- README: ehrliche Angabe, was ein Schwärzer nicht zuverlässig erkennt.

**English**
- Security: everything Auto Wiki writes is now redacted as the very last step of the write function (pages, preserved notes, orphaned pages, AI cache, diagram data, error messages). Existing files from older versions are scrubbed on the next rebuild.
- New central redactor (`redaction.py`): nested `secrets.yaml` values (also encoded), key names like password/token/api_key/secret/authorization/webhook_id/psk/pin/serial, URLs with `user:pass@`, tokens in query strings, webhook paths, Bearer/JWT, known key prefixes, MAC addresses, long random strings, multi-line blocks.
- Logs and error messages no longer contain YAML excerpts or tracebacks.
- README: honest notes on what a redactor cannot reliably detect.

## 0.2.0

**Deutsch**
- Erklärungen in Alltagssprache: Zweck, „Kurz gesagt“, Muster, Glossar, Verbindungen, keine Hashes im Fließtext.
- Optionale KI-Erklärung (Standard aus): MCP, Home-Assistant-KI (AI Task), Anthropic oder lokales Modell; Dienste `search`, `get_page`, `pending_explanations`, `save_explanation` für ha-mcp.
- Panel im Home-Assistant-Look mit den Reitern Übersicht, Landkarte und Diagramm; Notizen und „Idee und Vision“ direkt im Panel bearbeiten (`save_note`).
- Überblick: „Das große Ganze“, Themen-Landkarte, Tagesablauf, interaktives Diagramm.

**English**
- Plain-language explanations: purpose, "In short", patterns, glossary, connections, no hashes in prose.
- Optional AI explanations (off by default): MCP, Home Assistant AI (AI Task), Anthropic or a local model; services `search`, `get_page`, `pending_explanations`, `save_explanation` for ha-mcp.
- Panel in Home Assistant look with the tabs Overview, Map and Diagram; edit notes and "Idea and vision" right in the panel (`save_note`).
- Overview: "The big picture", topic map, daily routine, interactive diagram.

## 0.1.0

- Erster Wurf / first draft: Markdown-Wiki aus Registries, Automationen, Skripten und Dashboards.
