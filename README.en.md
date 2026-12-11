<p align="right"><a href="README.md">Deutsch</a> · <b>English</b></p>

<p align="center"><img src="custom_components/ha_auto_wiki/brand/logo@2x.png" alt="Auto Wiki" width="128"></p>

# Auto Wiki for Home Assistant (`ha_auto_wiki`)

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![Release](https://img.shields.io/github/v/release/FabianWeyerstall/ha-auto-wiki)](https://github.com/FabianWeyerstall/ha-auto-wiki/releases)
[![Validate](https://github.com/FabianWeyerstall/ha-auto-wiki/actions/workflows/validate.yml/badge.svg)](https://github.com/FabianWeyerstall/ha-auto-wiki/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/github/license/FabianWeyerstall/ha-auto-wiki)](LICENSE)

**Install directly in Home Assistant:**

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=FabianWeyerstall&repository=ha-auto-wiki&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_auto_wiki)

_Use the left button first (it opens the repository in HACS; click "Download" there, then restart Home Assistant), then the right one (it sets up Auto Wiki)._

> **Status: pre-release (0.x).** Under active development; feedback is welcome ([Issues](https://github.com/FabianWeyerstall/ha-auto-wiki/issues)).

Auto Wiki turns your Home Assistant installation into an **understandable, self-updating wiki**, so that someone else (or you, a year from now) can understand what the installation does and how to carry on with it. Everything runs **100 % locally**, by default without any AI/LLM at runtime (optional, see below): the texts are generated deterministically from the registries and the loaded configuration. The wiki can be generated in German or English.

> **Good to know:** The wiki is rebuilt automatically on every Home Assistant restart and after every change to automations, scripts, dashboards or devices. Your notes, "Idea and vision", the emergency page and custom pages are kept.

## Why Auto Wiki exists

A smart home grows over years: an automation here, a script there, plus dashboards, helpers and devices. At some point only one person knows how it all fits together, and even that person has forgotten after a year why something was built the way it was. Home Assistant itself only shows the settings or YAML code of each automation, but nowhere "What does my system do as a whole?".

Auto Wiki exists so the system **stays understandable without its builder**: for partners, family or surviving relatives without technical knowledge, for helpers who step in, and for yourself in a year.

### Problems it solves

| Problem | What Auto Wiki makes of it |
|---|---|
| "What does this automation actually do?" | One page per automation in plain language: purpose, triggers, conditions and flow as sentences instead of YAML |
| "Why was it built this way?" | Room for "Idea and vision" and notes that are never overwritten on rebuild |
| "What depends on what?" | Connections: which dashboards, helpers, rooms and scripts belong to an automation, plus a diagram |
| "The wiki is outdated before it is finished" | It is generated from Home Assistant and updates itself on every change |
| "Something does not work, where do I start?" | A "If it does not work" checklist on every automation, no expert knowledge needed |
| "I do not want to send anything to the cloud" | Everything runs locally, AI is optional and off by default; passwords and tokens are redacted before writing |

## What it looks like

_The images show the demo data from the project's tests (a barbecue project and a few everyday automations), not a real installation. The panel runs in a browser with a rebuilt Home Assistant interface; the pages come unchanged from the Auto Wiki code. The demo is in German, so the screenshots show German text._

**Overview: "The big picture"** with sidebar, search and page outline:

![Overview](docs/screenshots/uebersicht.png)

**Topic map:** everything sorted by topic, with a note on how certain the assignment is:

![Topic map](docs/screenshots/landkarte.png)

**Diagram:** topics, automations, scripts, dashboards and devices as a map (drag, zoom, click a node to see its connections):

![Diagram](docs/screenshots/diagramm.png)

### Comparison: plain automation and automation with Auto Wiki

The example is a real automation from the demo, the "BBQ oven guard" (German: "BBQ Garraum-Wächter").

**1. What it looks like in Home Assistant (YAML, excerpt):**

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
  # … more cases, if, wait_template …
```

Only someone who knows YAML, `choose`, trigger IDs and entity identifiers can read this.

**2. How Auto Wiki explains it locally, without AI** (generated from the YAML, excerpt of the page, translated here):

> **Purpose:** Warns when the oven gets too hot or too cold and switches on the terrace light in the evening.
>
> **How it runs:** First it tells the cases apart: if the trigger was "zu_heiss" it sends a notification to the phone "pixel": "Oven too hot!"; if the trigger was "zu_kalt", … After that it checks: if the sun is "below the horizon" it switches on the terrace light (brightness 60 %). Finally it waits until the grill thermometer online is "on" (at most 10 minutes).

On top come if/then tiles, "When does it run?", "If it does not work", quirks and the device table. This text is always the reliable basis.

**3. With the optional AI** ("What is it about?" and "What happens" at the top, clearly marked as AI-generated; the automatic text stays folded below):

![Automation with AI explanation](docs/screenshots/automation-ki.png)

The AI explains the **why** in a sentence and bundles similar steps into groups ("Ground floor: open 8 shutters"); the local explanation still covers **exactly what happens**. The picture still shows the earlier layout as a separate "AI explanation" section (up to 0.12); the text in it is a hand-written example. For comparison without AI: [page without AI](docs/screenshots/automation-lokal.png).

| | Plain automation | Auto Wiki local | Auto Wiki + AI (optional) |
|---|---|---|---|
| Understandable without prior knowledge | no (YAML) | yes, sentence by sentence | yes, plus purpose and background |
| Up to date after changes | – | automatic | re-explained on change |
| Can be wrong | – | no, rule-based but sober | yes, which is why it is marked |
| Data leaves the house | – | never | with MCP never from Auto Wiki; with AI Task only if the HA AI runs in the cloud, redacted first |

## What is in it

| Area | What the wiki shows |
|---|---|
| **Automations** | One page per automation (file name = automation ID, stable when renamed): purpose (description), a "In short" sentence, triggers, conditions and flow in plain language, quirks, involved entities with area and integration, related dashboards, YAML to unfold |
| **Scripts** | Like automations, plus parameters (`fields`) and "Called by" |
| **Readability** | Device IDs and registry hashes are resolved to device, entity and room names (including device actions, triggers and conditions). Similar actions are merged ("open 12 shutters fully"), times and states appear in everyday language ("1 hour after sunrise", "on/off"). Without a description, a purpose sentence is derived (what is controlled, when it runs, which rooms, which project) and grouped by room under "What is affected?" |
| **Understandability** | Per automation/script: purpose, recognised pattern (motion light with overrun, threshold alarm, schedule, shutter by sun, heating by window, battery warning, multi-button remote, presence simulation …), "How it runs" in connected sentences (including branches, waits, simple templates in plain words), "What is affected?" by room, "How does it fit together?" (what is read/controlled, which helpers you can set and where, who starts it). Identifiers appear only under "Technical details" |
| **System story** | Project and dashboard pages tell "How the system works": operation, measurements, settings, reacting automations (similar ones bundled), interplay of buttons and scripts |
| **Glossary** | Short explanations for helper, mode, trigger ID, template, scene, label etc.; each page links the terms it needs |
| **Quirks** | Mode (`single`/`restart`/`queued`/`parallel`), trigger IDs, `choose`/`if`, `delay`/`wait_*`, `for:` durations, templates, loops, `continue_on_error`, disabled steps, helpers used, scripts called, blueprints |
| **Dashboards** | Tabs, sections and cards (also nested and custom cards), tap/hold actions, visibility rules and conditional cards, plus all related automations and scripts |
| **Projects (labels)** | One page per HA label, e.g. "BBQ": everything carrying the label, plus automations working with these entities |
| **Areas / integrations** | Devices, entities and affected automations per room or integration |
| **Sidebar** | "Wiki" panel (admins only) in the look and feel of Home Assistant (theme colours, light/dark, mdi icons, cards, notice boxes, back arrow on mobile): full-text search, filter chips by page type, breadcrumbs, a button "Open in Home Assistant" to the matching settings page, "Rebuild" |

### The system at a glance

- **The big picture** (`overview/big-picture.md`, start page of the "Overview" tab): explains to beginners in everyday language what the installation does as a whole: numbers, what it does for the residents (comfort, energy, security, monitoring, own hobbies), the main building blocks, how to operate them and what they need to run. At the top is the section **"Idea and vision"**, which you fill in yourself and which is kept on rebuild (like "Notes"). Optionally the AI (also via MCP) can phrase the overall purpose from the topics.
- **Topic map** (`overview/topics.md`): groups automations, scripts, dashboards, rooms, devices and helpers by function. Topics from **labels** are certain; without a label Auto Wiki guesses (automations that mostly watch entities of a label go there, otherwise by the kind of device controlled, such as light or heating). Each topic states how certain the assignment is and where it touches other topics.
- **Daily routine** (`overview/day.md`): morning, daytime, evening, night, when present, regularly, at startup and "any time on events", derived from time, sun and presence triggers.
- **Diagram** ("Diagram" tab in the panel): interactive map of topics, automations, scripts, dashboards and devices (helpers and areas can be switched on). Drag, zoom, search; clicking a node shows its connections and leads to the wiki page. The panel has three tabs: Overview, Map (topics and daily routine), Diagram. Devices without an automation appear under "Devices without a topic" or, if their name contains a label (e.g. "BBQ thermometer"), at the matching topic (marked "assigned by name").

### Setting labels cleanly

The topic map is only as good as your labels. Automations and scripts without a label are guessed by Auto Wiki and listed in the section "Without label". In the panel (Map tab) you can pick a label there or type a new one and save it with "Set", or use "Accept all suggestions". The label is set in Home Assistant itself (entity registry), not only in the wiki. This works only for automations/scripts with a unique ID (YAML without `id:` has none); for those the link to editing stays. Service for Claude: `ha_auto_wiki.set_label` (`entity_id`, `label`, `create`).

### How dashboards and automations are matched

1. **Labels are the explicit project assignment.** If an automation carries the label "BBQ" and the label fits the dashboard (the name is in the title/URL, e.g. "BBQ Grill", or at least a third of the dashboard's entities carry it), it certainly belongs to it.
2. **Otherwise the shared set of entities decides, weighted:** helpers (`input_*`, `timer`, `schedule`, `counter`) and scripts count double, normal entities once, `sun.sun`, `person.*`, `zone.*`, `device_tracker.*` and `weather.*` barely. So "also uses the sun" alone is not enough for an assignment.

Tip: give all parts of a large home-made project (dashboard entities, automations, scripts) the same label. The project then gets its own page under "Projects".

### Your notes are kept

In the panel, every page has a button **"Edit notes"** (on "The big picture" additionally **"Edit idea and vision"**): text field, Markdown, save or cancel. The text goes into the Markdown file, is cleaned of secrets (secrets.yaml, passwords, tokens) beforehand and can only be saved for pages the wiki generated itself. Your assistant can **append** notes with the service `ha_auto_wiki.save_note` (or the tool `wiki_save_note`); they are marked "✍️ Note from Claude (date)", never overwrite your notes and are not an AI explanation.

Every page ends with `## Notes`. Whatever you write there is kept on rebuild (even if you switch the language). If an automation disappears, its page is deleted unless it contains notes: then it moves to `wiki/_verwaist/` (see "Cleaning up orphaned pages"). Files that did not come from Auto Wiki are never touched.

### Privacy

- **Does Auto Wiki read my `secrets.yaml`?** Yes, but only to redact. Home Assistant reads the file itself anyway and inserts the values into automations and configuration (`!secret` is already resolved on load). Auto Wiki loads the values into memory briefly and then replaces them in pages, notes, export and AI texts with `***`. They are never displayed, stored or sent. If you do not want this, switch off **"Check secrets.yaml to redact values"** in the settings: Auto Wiki then does not open the file at all but redacts only by patterns (password, token …), and a secret can slip through.
- In addition, lines with `password`, `token`, `api_key`, `webhook_id` and the like are redacted; webhook IDs never appear in plain text.
- The panel is visible to admins only.
- **Redaction happens before writing**, not only on use: the write function redacts every page as its last step (including preserved notes, orphaned pages and texts saved from the panel or by Claude). Older files are cleaned on the next rebuild. The AI cache, diagram data, logs and error messages also go through the same redactor (`redaction.py`). Everything is redacted once more before being sent to an AI.

**Remaining risk (honestly):** A redactor recognises patterns, not intentions. Not reliably recognised: secrets in free text or in notes without a keyword in front ("my WiFi is Summer2024"), short passwords or ones made only of words without a key name (e.g. in a template text), values the key name does not reveal (`foo: hunter2`), secrets that were split or altered (parts in different fields, Base64 with line breaks), and credentials that appear nowhere in `secrets.yaml` and have no recognisable pattern. Auto Wiki reads `secrets.yaml` in the configuration folder and in subfolders (up to 4 levels). Short, simple values from `secrets.yaml` (under 8 characters, only letters or only digits, e.g. `home` or `1883`) are not replaced everywhere in the text, otherwise words and numbers would be destroyed; they are redacted only after keywords such as `password` or in URL credentials. As a rule of thumb: everything in `secrets.yaml` or named `password`/`token`/`api_key` is redacted reliably; everything else is not guaranteed. Take a quick look before sharing the wiki folder (Git, cloud, AI) and do not write passwords into notes.

## Settings

All options are under Settings → Devices & services → Auto Wiki → Configure.

| Option | Meaning | Default |
|---|---|---|
| Wiki language | German or English for all generated pages | Home Assistant language |
| Output folder | Folder below `/config` | `wiki` |
| Show the wiki in the sidebar | "Wiki" panel for administrators | on |
| Add AI explanations | see "Optional: AI explanation" | off |
| Let all users read the wiki | see "Read access for all users" | off |
| Check secrets.yaml to redact values | see "Privacy" | on |
| Copy folder outside Home Assistant | see "Copy outside Home Assistant" | empty (no copy) |
| Delete orphaned pages after 30 days | see "Cleaning up orphaned pages" | off |

## Flow in plain language: intent and groups

On every automation and script page the automatically generated text is the reliable basis. An assistant (Claude, Gemini …) can add a short summary on top: an **intent** ("What is it about?", one or two sentences) and **groups** of similar steps ("Ground floor: open 8 shutters"). Instead of explaining every line, it summarises.

- Workflow for the assistant: `ha_auto_wiki.get_steps` (`path`) shows the numbered steps, the stored summary and the steps that do not have a group yet. Then `ha_auto_wiki.save_flow` (`path`, `intent`, `groups`, optional `model`) saves the summary. Each group has `title`, `text` and the step numbers `steps`.
- Groups are attached to their steps (name, otherwise content), not to their position. If a step changes, only its group is marked "please check"; the rest stays.
- **Where it appears:** if an intent and groups are stored and nothing is marked "please check", the summary is at the very top. It replaces "In short" and "What happens then?" there. The automatically generated sections (purpose with pattern, In short, How it plays out, What happens then?, What does it affect?) are then folded under "Automatic description" before the technical details. A description you wrote yourself for the automation stays at the top.
- **If something is marked "please check":** the automatic text moves back to the top and the summary sits below it. So nobody reads an outdated sentence first.
- The assistant cannot change the automatic sections, only its own summary.
- The label (model and date) appears once at the end of the summary, not per line. If some steps have no group yet, it says how many.
- Per-step explanations from version 0.11.0 are not carried over. The assistant writes the summary once again.
- `save_flow` replaces the former service `save_step_explanations`.

## Cleaning up orphaned pages

If an automation, script or dashboard disappears but its page contains notes, the page is not deleted but moved to `wiki/_verwaist/`. The page "Technical › Orphaned pages" lists them with date and deletion date.

- **Delete yourself:** `ha_auto_wiki.orphans` lists the orphaned pages, `ha_auto_wiki.delete_orphans` deletes them permanently (without arguments all of them, otherwise only the paths in `paths`).
- **Automatically:** the option **"Delete orphaned pages after 30 days"** (off by default) deletes them 30 days after they became orphaned. If you still need your notes, leave it off or copy them out first.
- If the automation comes back, its notes come back automatically.

## Optional: AI explanation (default: off)

The local, rule-based text is always the basis. In addition, an AI can add **one** result per automation/script: the intent in one or two sentences ("What is it about?") and similar steps as groups ("What happens"). If a step changes, its group stays and is marked "please check". The page "The big picture" gets a short introduction instead. Enable it: integration → Configure → "Add AI explanations".

- **Two ways, neither needs an API key in the wiki:**
  - **MCP (default when enabled):** Auto Wiki sends nothing itself; your AI assistant fetches the pages and saves intent and groups (marked, redacted once more). There are two ways, depending on how your assistant is connected:
    - **A: HA's "Model Context Protocol Server"** (integration `mcp_server`): additionally select the LLM API **"Auto Wiki"** there. Tools: `wiki_changes`, `wiki_pending_explanations`, `wiki_get_steps`, `wiki_save_flow`, `wiki_get_page`, `wiki_search`, `wiki_save_explanation` (only "The big picture"; all others under "Working with Claude").
    - **B: ha-mcp add-on or any other MCP server that can call HA services:** nothing more to set up. Auto Wiki offers the same functions as services: `ha_auto_wiki.changes` (what is new or open), `ha_auto_wiki.pending_explanations`, `ha_auto_wiki.get_page` (`path`), `ha_auto_wiki.search` (`query`, optional `kind`), `ha_auto_wiki.get_steps` (`path`), all with a response, and `ha_auto_wiki.save_flow` (`path`, `intent`, `groups`, optional `model`; without it the label reads "🤖 via MCP, date"), for "The big picture" `ha_auto_wiki.save_explanation` (`path`, `text`). `pending_explanations` and `save_explanation` report an error with a hint if the AI explanation is switched off.
    - **Example prompt:** see "The quick start" under "Working with Claude".
  - **Home Assistant AI (AI Task):** uses the AI set up in HA (optionally a specific AI Task entity). Auto Wiki asks it for intent and groups as JSON; if no usable answer comes back, the local text stays and it is retried after an hour. Which provider is behind it (cloud or local, e.g. Ollama) is set in Home Assistant.
- **Privacy:** What is sent is the name, description, configuration (YAML) and the local text of the one page. Values from `secrets.yaml`, passwords, tokens, API keys and webhook IDs are removed first. Data is sent only with AI Task, to the AI you set up in Home Assistant. Whether it leaves your home depends on that AI.
- **Cache:** Results are stored per page in the cache (`.storage/ha_auto_wiki_ai`) and regenerated only when the configuration, language or model changes. Per run at most as many new explanations are requested as configured (default 25), so the first round does not run away with many automations.
- **Labelling:** Every AI section is marked "🤖 AI-generated (model, date)" and may contain mistakes. If the AI fails (network, limit), the page stays unchanged and local; failed pages are retried only after an hour.
- Up to version 0.11 there were also the direct providers Anthropic and OpenAI-compatible. On update, an API key stored for them is deleted from the configuration and the way is switched to MCP. To keep automatic explanations, choose "Home Assistant AI (AI Task)".

## Backup and history

- **Export:** In the panel, the download icon at the top (ZIP, redacted once more) or the service `ha_auto_wiki.export` (puts the file under `/config/ha_auto_wiki_exports/`, the last 5 are kept).
- **Change history:** Page "Technical › Change history", only page titles and times, no content.

## Copy outside Home Assistant

Under "Configure" you can enter a **folder for a copy**, e.g. `/share/wiki-kopie` or a mounted network share such as `/media/nas`. Auto Wiki writes a ZIP file of the wiki there once a week (redacted once more, the last 8 are kept). The top of the panel shows when the last copy was made, and a warning if it failed. Create one immediately: service `ha_auto_wiki.backup_now`. Without an entry nothing happens; there is no cloud requirement.

## Read access for all users

By default only administrators see the wiki. With the option **"Let all users read the wiki"** it appears in every user's sidebar, for example for partners or surviving relatives with a normal account. They can only read: no technical details, YAML or "Without label" list, no editing, export or setup assistant. The services stay reserved for administrators.

## Working with Claude

Claude can read, search and extend the wiki and create custom pages. All it needs is access to Home Assistant.

### 1. Connect Claude

- **ha-mcp add-on (or another MCP server that can call HA services):** nothing to set up. Auto Wiki provides its functions as services `ha_auto_wiki.*`; Claude calls them with the "call service" tool.
- **Home Assistant's own MCP server** (integration `mcp_server`): additionally select the LLM API **"Auto Wiki"** there (tools `wiki_search`, `wiki_get_page`, `wiki_changes`, `wiki_pending_explanations`, `wiki_get_steps`, `wiki_save_flow`, `wiki_save_explanation`, `wiki_save_note`, `wiki_create_page`, `wiki_update_page`, `wiki_project_log`, `wiki_delete_page`).
- Everything Claude writes is redacted before saving. Claude can only change pages it created itself. Pages you wrote by hand and your notes are locked against Claude's changes and deletion (to notes it can only append, marked "Note from Claude").

### 2. All services and tools

| Service | Purpose | Example call |
|---|---|---|
| `ha_auto_wiki.search` | Search pages by words (returns path, title, type). Optional `kind`: automation, script, dashboard, project, area, integration, custom | `query: "inverter"` |
| `ha_auto_wiki.get_page` | Read a page (secrets are already removed) | `path: "automations/flurlicht.md"` |
| `ha_auto_wiki.changes` | **Entry point for Claude:** what needs work (`pending`, at most `limit`, up to 50) and what changed lately in the wiki (`recent_changes`: new, changed, removed, also dashboards, projects, rooms). Optional `since`. Saved explanations and notes are kept, only `pending` is open | `limit: 50` |
| `ha_auto_wiki.pending_explanations` | Pages that still need AI work: automations/scripts without a valid flow and, if needed, "The big picture" (only with AI enabled) | `limit: 10` |
| `ha_auto_wiki.get_steps` | Numbered steps of an automation/script with the stored summary (intent, groups, steps without a group) | `path: "automations/flurlicht.md"` |
| `ha_auto_wiki.save_flow` | Save intent and groups of similar steps in plain language (replaces the whole summary of the page) | `path: "…"`, `intent: "Switches the hall light on in the evening."`, `groups: [{title: "Ground floor", text: "Open 8 shutters", steps: [1, 2]}]` |
| `ha_auto_wiki.save_explanation` | Save the introduction for "The big picture" (automations and scripts use `save_flow`) | `path: "overview/big-picture.md"`, `text: "…"`, `model: "Claude"` |
| `ha_auto_wiki.orphans` | List orphaned pages (folder `_verwaist`) with date and deletion date | – |
| `ha_auto_wiki.delete_orphans` | Delete orphaned pages permanently (all without `paths`) | `paths: ["_verwaist/flurlicht.md"]` |
| `ha_auto_wiki.save_note` | Append a note to a page, or `section: vision` for "Idea and vision" | `path: "overview/big-picture.md"`, `text: "…"` |
| `ha_auto_wiki.create_page` | Create a custom page (`custom/`, marked "created by Claude") | `title: "Restart the inverter"`, `text: "…"`, `category: "Technical"`, `labels: ["Energy"]` |
| `ha_auto_wiki.project_log` | History entry for a project (page under "Projects", created on demand, new entries on top, old ones unchanged) | `project: "Garage control"`, `text: "Contact sensor instead of run time"`, optional `version`, `why`, `author`, `summary`, `status`, `parts` |
| `ha_auto_wiki.update_page` | Change a page Claude created | `path: "custom/restart-the-inverter.md"`, `text: "…"` |
| `ha_auto_wiki.delete_page` | Delete a page Claude created | `path: "custom/restart-the-inverter.md"` |
| `ha_auto_wiki.set_label` | Set a label on an automation/script in Home Assistant | `entity_id: "automation.flurlicht"`, `label: "Light"`, `create: true` |
| `ha_auto_wiki.rebuild_now` | Rebuild the wiki immediately | – |
| `ha_auto_wiki.export` | Write a ZIP of the wiki to `/config/ha_auto_wiki_exports/` | – |
| `ha_auto_wiki.backup_now` | Create the copy in the configured copy folder immediately | – |

Links in custom pages are written as `[[Title]]`, `[[Title|Label]]` or `[[automation.entity_id]]`. With `labels`, a custom page appears in the matching topic of the topic map and in the diagram.

### 3. Ready-made prompts to copy

- **The quick start:** "Update the wiki, at most 50 pages at once: call `ha_auto_wiki.changes` with `limit: 50`. For each automation or script in `pending`: read its steps with `get_steps`, write a short intent for beginners and bundle similar steps into groups (no jargon, no passwords), save it with `save_flow`. If "The big picture" is in `pending`, read it with `get_page` and save a short introduction with `save_explanation`. If `pending_total` was above 50, call `changes` again afterwards and continue. Tell me at the end what you updated and what else changed in the wiki (`recent_changes`)." Send this after larger changes to automations and everything stays current.
- "Summarise the automation [name] for non-experts: read the steps with `ha_auto_wiki.get_steps`, write a short intent and combine similar steps into groups, without technical terms. Save it with `save_flow`."
- "In Auto Wiki, add a history entry to the project 'Irrigation': version 4, today we built in the rain pause because otherwise it watered in the rain. Use `project_log`." At the end of a long session: "Summarise what we did today and enter it as project history."
- "Create a wiki page about [topic]: first search for matching pages with `ha_auto_wiki.search`, read them and then create a page with `create_page` that links to them ([[…]])."
- "Search the wiki for [term] and summarise what the system does with it and which automations are involved."
- "Document the new automation [name]: read its wiki page and use `save_note` to write the background (why it exists, what to watch out for)."
- "Check which automations still have no label (topic map, section 'Without label') and suggest labels. Set them only after my OK with `set_label`."

### 4. Instruction text for Claude (project instructions or CLAUDE.md)

```text
The Home Assistant wiki lives in /config/wiki (Markdown) and is maintained automatically by the
"Auto Wiki" integration. Use the services ha_auto_wiki.* via ha-mcp instead of editing files directly.
- Read "The big picture" (overview/big-picture.md) and the topic map (overview/topics.md) first.
- Search with ha_auto_wiki.search, read with ha_auto_wiki.get_page.
- Never write into generated pages except via save_note (append a note), save_flow (flow of an automation)
  or save_explanation (introduction of "The big picture").
- Put knowledge that is not captured automatically (quirks, access routes, how-tos) into custom pages with
  ha_auto_wiki.create_page. Write for beginners, without technical IDs in prose.
- Never put passwords, tokens, API keys or webhook IDs into the wiki.
- Change labels only after explicit approval (ha_auto_wiki.set_label).
```

### 5. What is where in the wiki folder?

```text
wiki/
├── index.md             start page with all areas
├── overview/            the big picture, topic map, daily routine
├── automations/         one page per automation (generated, notes are kept)
├── scripts/             one page per script
├── dashboards/          one page per dashboard
├── projects/            one page per label (parts that belong together)
├── areas/, integrations/  rooms and integrations
├── technical/           "Unassigned": IDs Home Assistant does not know
├── custom/              your own pages (never overwritten or deleted)
└── _verwaist/           pages whose automation disappeared but had notes (see "Cleaning up orphaned pages")
```

Generated pages carry a marker in the first line. Auto Wiki touches only files marked this way. Custom pages in `custom/` have their own marker and are changed only by you, in the panel or by Claude.

## Versions

The current version is shown in the panel (footer) and in `manifest.json`; changes are listed in the [CHANGELOG](CHANGELOG.md). Every update raises the version (0.2.1, 0.2.2 …, bigger steps 0.3.0) and is published as a GitHub release, which is how HACS notices new versions.

## Installation via HACS (custom repository)

1. Open **HACS** in Home Assistant.
2. Top right **⋮ → Custom repositories**.
3. Repository: `https://github.com/FabianWeyerstall/ha-auto-wiki`, type: **Integration**, **Add**.
4. Search for **Auto Wiki** in HACS and **Download**.
5. **Restart** Home Assistant.
6. **Settings → Devices & services → Add integration → "Auto Wiki"**. Choose language, output folder (default `wiki`, i.e. `/config/wiki`) and sidebar.

The repository must be public so that HACS can load it.

Manual installation also works: copy the folder `custom_components/ha_auto_wiki` to `/config/custom_components/` and restart.

### Testing pre-releases

New layouts are provided as a pre-release first (test branch `beta/<name>`, tag `v<version>-beta.<number>`). In HACS: open the repository, ⋮, "Redownload", switch on "Show beta versions" and choose the pre-release. Only panel changes need no restart: replace the file `frontend/ha-auto-wiki-panel.js` and hard-reload the browser. Changes to Python files need a restart of the HA core.

## Usage

- The wiki is generated shortly after startup and then **automatically** whenever automations, scripts, dashboards, entities, devices, areas or labels change. Several changes within 10 seconds are bundled.
- Rebuild immediately: service **`ha_auto_wiki.rebuild_now`** or the button in the panel.
- The Markdown files are in `/config/wiki/` (start page `index.md`) and can be read with, for example, the File editor, VS Code or Obsidian. The folder layout is described under "What is where in the wiki folder?".

## Code structure

| File | Purpose |
|---|---|
| `__init__.py` | Setting up and removing the integration, registering the panel |
| `manager.py` | `WikiManager`: rebuilds the wiki, holds the stored state (`PERSISTED_STATE`), AI, notes, own pages, copy |
| `services.py` | Services `ha_auto_wiki.*` |
| `websocket.py` | Commands for the panel |
| `mcp_tools.py` | Tools for AI clients (MCP), also offered as services |
| `collector.py` | Reads registries, loaded automations/scripts (`raw_config`) and Lovelace dashboards into an HA-independent `Snapshot` |
| `explain.py` | Plain text for triggers, conditions and actions (old and new syntax) |
| `quirks.py` | Quirk scanner and entity extraction (including templates) |
| `dashboards.py` | Card analysis and weighted assignment of automations/scripts |
| `renderer_markdown.py` | Generates all pages |
| `storage.py` | Writes files (in the executor), keeps notes, redacts secrets, cleans up |
| `i18n.py` | Translator `t("key")` |
| `texts_de.py`, `texts_en.py` | All texts, one file per language. Always add new texts to both (`tests/test_texts.py` checks for missing, duplicate and unused keys) |
| `frontend/ha-auto-wiki-panel.js` | Sidebar panel without a build step. It recognises sections (technical, notes …) by the headings that `websocket.py` sends from the text files in the field `sections` |

Tests: `pip install -r requirements_test.txt && pytest`. The mock data in `tests/mock_data.py` reproduces a grill thermometer project with 4 probes, target-value helpers, alarm switches, automations and a dashboard.
