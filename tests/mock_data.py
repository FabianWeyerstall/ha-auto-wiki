"""Realistische Mock-Daten: Grillthermometer-Projekt plus Alltags-Automationen."""

from __future__ import annotations

import hashlib

from custom_components.ha_auto_wiki.model import (
    Dashboard,
    DeviceInfo,
    EntityInfo,
    IntegrationInfo,
    ScriptLike,
    Snapshot,
)

PROBES = (1, 2, 3, 4)


def entities() -> dict[str, EntityInfo]:
    ents: dict[str, EntityInfo] = {}

    def add(eid, name, area=None, integration=None, labels=(), device=None):
        ents[eid] = EntityInfo(eid, name, area, device, integration, list(labels))

    for n in PROBES:
        add(f"sensor.grill_fuehler_{n}", f"Grill Fühler {n}", "Terrasse", "esphome", ["BBQ"], "Grillthermometer")
        add(f"input_number.bbq_ziel_{n}", f"Zieltemperatur Fühler {n}", "Terrasse", "input_number", ["BBQ"])
        add(f"input_boolean.bbq_alarm_{n}", f"Alarm Fühler {n}", "Terrasse", "input_boolean", ["BBQ"])
    add("sensor.grill_garraum", "Garraum-Temperatur", "Terrasse", "esphome", ["BBQ"], "Grillthermometer")
    add("binary_sensor.grill_online", "Grillthermometer online", "Terrasse", "esphome", ["BBQ"], "Grillthermometer")
    add("timer.bbq_ruhezeit", "Ruhezeit Fleisch", None, "timer", ["BBQ"])
    add("script.bbq_alarm_quittieren", "BBQ Alarm quittieren", None, "script", ["BBQ"])
    add("light.terrasse", "Terrassenlicht", "Terrasse", "hue")
    add("light.wohnzimmer", "Wohnzimmer Decke", "Wohnzimmer", "hue")
    add("binary_sensor.bewegung_flur", "Bewegung Flur", "Flur", "zha")
    add("light.flur", "Flur Licht", "Flur", "zha")
    add("climate.wohnzimmer", "Heizung Wohnzimmer", "Wohnzimmer", "tado")
    add("sun.sun", "Sonne", None, "sun")
    add("person.fabian", "Fabian", None, "person")
    add("media_player.kueche", "Küchenlautsprecher", "Küche", "cast")
    return ents


def bbq_automations() -> list[ScriptLike]:
    autos = []
    for n in PROBES:
        autos.append(ScriptLike(
            kind="automation",
            key=f"bbq_ziel_erreicht_{n}",
            entity_id=f"automation.bbq_ziel_erreicht_{n}",
            labels=["BBQ"],
            state="on",
            config={
                "id": f"bbq_ziel_erreicht_{n}",
                "alias": f"BBQ: Fühler {n} Ziel erreicht",
                "description": "",
                "mode": "single",
                "triggers": [{
                    "trigger": "numeric_state",
                    "entity_id": f"sensor.grill_fuehler_{n}",
                    "above": f"input_number.bbq_ziel_{n}",
                    "for": {"seconds": 30},
                }],
                "conditions": [{"condition": "state", "entity_id": f"input_boolean.bbq_alarm_{n}", "state": "on"}],
                "actions": [
                    {"action": "notify.mobile_app_pixel", "data": {"message": f"Fühler {n} hat {{{{ states('sensor.grill_fuehler_{n}') }}}} °C erreicht!"}},
                    {"action": "media_player.play_media", "target": {"entity_id": "media_player.kueche"}, "data": {"media_content_id": "gong.mp3", "media_content_type": "music"}},
                ],
            },
        ))
    autos.append(ScriptLike(
        kind="automation",
        key="1700000000001",
        entity_id="automation.bbq_garraum_waechter",
        labels=[],  # bewusst ohne Label: Zuordnung nur über Entitäten
        state="on",
        config={
            "id": "1700000000001",
            "alias": "BBQ Garraum-Wächter",
            "description": "Warnt, wenn der Garraum zu heiß oder zu kalt wird und schaltet abends das Terrassenlicht ein.",
            "mode": "restart",
            "triggers": [
                {"trigger": "numeric_state", "entity_id": "sensor.grill_garraum", "above": 160, "id": "zu_heiss"},
                {"trigger": "numeric_state", "entity_id": "sensor.grill_garraum", "below": 90, "id": "zu_kalt", "for": "00:05:00"},
                {"trigger": "state", "entity_id": "binary_sensor.grill_online", "to": "off", "id": "offline"},
            ],
            "actions": [
                {"choose": [
                    {"conditions": [{"condition": "trigger", "id": "zu_heiss"}],
                     "sequence": [{"action": "notify.mobile_app_pixel", "data": {"message": "Garraum zu heiß!"}}]},
                    {"conditions": [{"condition": "trigger", "id": "zu_kalt"}],
                     "sequence": [{"action": "notify.mobile_app_pixel", "data": {"message": "Garraum zu kalt, Kohle nachlegen."}}]},
                ], "default": [{"action": "persistent_notification.create", "data": {"message": "Thermometer offline"}}]},
                {"if": [{"condition": "state", "entity_id": "sun.sun", "state": "below_horizon"}],
                 "then": [{"action": "light.turn_on", "target": {"entity_id": "light.terrasse"}, "data": {"brightness_pct": 60}}]},
                {"wait_template": "{{ is_state('binary_sensor.grill_online', 'on') }}", "timeout": "00:10:00", "continue_on_error": True},
            ],
        },
    ))
    autos.append(ScriptLike(
        kind="automation",
        key="bbq_ruhezeit_ende",
        entity_id="automation.bbq_ruhezeit_ende",
        labels=["BBQ"],
        state="on",
        config={
            "id": "bbq_ruhezeit_ende",
            "alias": "BBQ Ruhezeit vorbei",
            "triggers": [{"trigger": "event", "event_type": "timer.finished", "event_data": {"entity_id": "timer.bbq_ruhezeit"}}],
            "actions": [{"action": "tts.speak", "target": {"entity_id": "tts.google"}, "data": {"message": "Das Fleisch hat genug geruht."}}],
        },
    ))
    return autos


def other_automations() -> list[ScriptLike]:
    return [
        ScriptLike(
            kind="automation",
            key="1650000000000",
            entity_id="automation.flurlicht_bei_bewegung",
            state="on",
            config={
                "id": "1650000000000",
                "alias": "Flurlicht bei Bewegung",
                "description": "Nachts kurz Licht im Flur, wenn sich jemand bewegt.",
                "mode": "restart",
                "trigger": [{"platform": "state", "entity_id": "binary_sensor.bewegung_flur", "to": "on"}],
                "condition": [{"condition": "sun", "after": "sunset", "before": "sunrise"}],
                "action": [
                    {"service": "light.turn_on", "target": {"entity_id": "light.flur"}, "data": {"brightness_pct": 30}},
                    {"delay": {"minutes": 2}},
                    {"service": "light.turn_off", "target": {"entity_id": "light.flur"}},
                ],
            },
        ),
        ScriptLike(
            kind="automation",
            key="1650000000002",
            entity_id="automation.abends_wohnzimmer",
            state="off",
            config={
                "id": "1650000000002",
                "alias": "Abends Wohnzimmer gemütlich",
                "triggers": [{"trigger": "sun", "event": "sunset", "offset": "-00:30:00"}],
                "conditions": [
                    {"condition": "state", "entity_id": "person.fabian", "state": "home"},
                    {"condition": "time", "weekday": ["mon", "tue", "wed", "thu", "fri"]},
                ],
                "actions": [
                    {"action": "light.turn_on", "target": {"entity_id": "light.wohnzimmer"}},
                    {"action": "climate.set_temperature", "target": {"entity_id": "climate.wohnzimmer"}, "data": {"temperature": 21.5}},
                ],
            },
        ),
        ScriptLike(
            kind="automation",
            key="1650000000003",
            entity_id="automation.webhook_garage",
            state="on",
            config={
                "id": "1650000000003",
                "alias": "Garage per Webhook",
                "triggers": [{"trigger": "webhook", "webhook_id": "super-geheimer-webhook-123", "allowed_methods": ["POST"]}],
                "actions": [{"action": "rest_command.garage", "data": {"password": "Sommer2026!"}}],
            },
        ),
    ]


def scripts() -> list[ScriptLike]:
    return [ScriptLike(
        kind="script",
        key="bbq_alarm_quittieren",
        entity_id="script.bbq_alarm_quittieren",
        labels=["BBQ"],
        config={
            "alias": "BBQ Alarm quittieren",
            "description": "Schaltet alle Fühler-Alarme ab und startet die Ruhezeit.",
            "mode": "single",
            "fields": {"ruhezeit": {"name": "Ruhezeit", "description": "Minuten bis zum Anschneiden", "example": 10}},
            "sequence": [
                {"action": "input_boolean.turn_off", "target": {"entity_id": [f"input_boolean.bbq_alarm_{n}" for n in PROBES]}},
                {"action": "timer.start", "target": {"entity_id": "timer.bbq_ruhezeit"}, "data": {"duration": "00:10:00"}},
            ],
        },
    )]


def bbq_dashboard() -> Dashboard:
    probe_cards = []
    for n in PROBES:
        probe_cards.append({
            "type": "vertical-stack",
            "cards": [
                {"type": "custom:mushroom-entity-card", "entity": f"sensor.grill_fuehler_{n}", "name": f"Fühler {n}"},
                {"type": "entities", "entities": [f"input_number.bbq_ziel_{n}", {"entity": f"input_boolean.bbq_alarm_{n}"}]},
            ],
            "visibility": [{"condition": "numeric_state", "entity": f"sensor.grill_fuehler_{n}", "above": -20}],
        })
    return Dashboard(
        url_path="dashboard-bbq",
        title="BBQ Grill",
        config={
            "title": "BBQ",
            "views": [
                {
                    "title": "Grill",
                    "path": "grill",
                    "type": "sections",
                    "sections": [
                        {"type": "grid", "cards": probe_cards},
                        {"type": "grid", "cards": [
                            {"type": "custom:apexcharts-card", "header": {"title": "Verlauf"},
                             "series": [{"entity": f"sensor.grill_fuehler_{n}"} for n in PROBES] + [{"entity": "sensor.grill_garraum"}]},
                            {"type": "button", "name": "Alarm quittieren", "icon": "mdi:bell-off",
                             "tap_action": {"action": "perform-action", "perform_action": "script.bbq_alarm_quittieren"},
                             "hold_action": {"action": "navigate", "navigation_path": "/dashboard-bbq/einstellungen"}},
                            {"type": "conditional",
                             "conditions": [{"condition": "state", "entity": "binary_sensor.grill_online", "state": "off"}],
                             "card": {"type": "markdown", "content": "Thermometer offline!"}},
                            {"type": "tile", "entity": "sun.sun"},
                        ]},
                    ],
                },
                {"title": "Einstellungen", "path": "einstellungen", "cards": [
                    {"type": "entities", "title": "Timer", "entities": ["timer.bbq_ruhezeit"]},
                ]},
            ],
        },
    )


def home_dashboard() -> Dashboard:
    return Dashboard(
        url_path="lovelace",
        title="Übersicht",
        config={"views": [{"title": "Home", "cards": [
            {"type": "light", "entity": "light.wohnzimmer"},
            {"type": "thermostat", "entity": "climate.wohnzimmer"},
            {"type": "entity", "entity": "sun.sun"},
            {"type": "entity", "entity": "person.fabian"},
        ]}]},
    )


COVER_ROOMS = ["Wohnzimmer", "Küche", "Schlafzimmer", "Bad", "Büro"]


def rollladen():
    """Rollläden wie in einer echten Installation: Geräte-Aktionen mit Registry-IDs und Geräte-IDs."""
    ents, devs, regs, actions = {}, {}, {}, []
    for i in range(12):
        room = COVER_ROOMS[i % len(COVER_ROOMS)]
        eid = f"cover.rollladen_{i}"
        reg_id = hashlib.md5(f"reg{i}".encode()).hexdigest()  # 32 Hex-Zeichen wie in HA
        dev_id = hashlib.md5(f"dev{i}".encode()).hexdigest()
        ents[eid] = EntityInfo(eid, f"Rollladen {room} {i}", room, f"Rollladen {room} {i}", "shelly", ["Rolladen"], reg_id, dev_id)
        devs[dev_id] = DeviceInfo(dev_id, f"Rollladen {room} {i}", room, "Shelly", "2.5", ["shelly"])
        regs[reg_id] = eid
        actions.append({"type": "set_position", "device_id": dev_id, "entity_id": reg_id, "domain": "cover", "position": 100})
    auto = ScriptLike(
        kind="automation",
        key="1700000000099",
        entity_id="automation.urlaub_alle_fenster_oeffnen",
        labels=["Rolladen"],
        state="off",
        config={
            "id": "1700000000099",
            "alias": "1. Urlaub Alle Fenster öffnen bei Sonnenaufgang",
            "description": "",
            "triggers": [{"trigger": "sun", "event": "sunrise", "offset": "01:00:00"}],
            "actions": actions,
        },
    )
    return ents, devs, regs, auto


def snapshot(language: str = "de") -> Snapshot:
    roll_ents, roll_devs, roll_regs, roll_auto = rollladen()
    return Snapshot(
        language=language,
        entities={**entities(), **roll_ents},
        registry_ids=roll_regs,
        devices={**roll_devs,
            "dev_grill": DeviceInfo("dev_grill", "Grillthermometer", "Terrasse", "Espressif", "ESP32", ["esphome"]),
            "dev_flur": DeviceInfo("dev_flur", "Bewegungsmelder Flur", "Flur", "Aqara", "RTCGQ11LM", ["zha"]),
        },
        integrations={
            "esphome": IntegrationInfo("esphome", "ESPHome", ["grillthermometer"]),
            "hue": IntegrationInfo("hue", "Philips Hue", ["Hue Bridge"]),
            "zha": IntegrationInfo("zha", "Zigbee Home Automation", ["SkyConnect"]),
        },
        areas=["Terrasse", "Wohnzimmer", "Flur", "Küche", "Garage"],
        labels=["BBQ", "Urlaub", "Rolladen"],
        automations=bbq_automations() + other_automations() + [roll_auto],
        scripts=scripts(),
        dashboards=[bbq_dashboard(), home_dashboard()],
        generated_at="2026-12-07 07:00",
    )
