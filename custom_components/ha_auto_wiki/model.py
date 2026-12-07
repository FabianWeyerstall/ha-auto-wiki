"""Datenmodell: eine HA-unabhängige Momentaufnahme der Installation.

Der Collector (``collector.py``) füllt dieses Modell aus Home Assistant, alle
Analyse- und Render-Schritte arbeiten nur noch auf diesen Klassen. So lässt
sich alles mit Mock-Daten testen.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EntityInfo:
    entity_id: str
    name: str
    area: str | None = None
    device: str | None = None
    integration: str | None = None
    labels: list[str] = field(default_factory=list)
    registry_id: str | None = None
    device_id: str | None = None

    @property
    def domain(self) -> str:
        return self.entity_id.split(".", 1)[0]


@dataclass
class DeviceInfo:
    device_id: str
    name: str
    area: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    integrations: list[str] = field(default_factory=list)


@dataclass
class IntegrationInfo:
    domain: str
    title: str
    entry_titles: list[str] = field(default_factory=list)


@dataclass
class ScriptLike:
    """Automation oder Skript, so wie HA es geladen hat."""

    kind: str  # "automation" | "script"
    key: str  # stabile ID (automation id / script object id)
    entity_id: str | None
    config: dict[str, Any]
    state: str | None = None
    last_triggered: str | None = None
    labels: list[str] = field(default_factory=list)
    area: str | None = None

    @property
    def alias(self) -> str | None:
        return self.config.get("alias")


@dataclass
class Dashboard:
    url_path: str
    title: str
    config: dict[str, Any]
    mode: str = "storage"


@dataclass
class Snapshot:
    """Alles, was der Renderer braucht."""

    language: str
    entities: dict[str, EntityInfo] = field(default_factory=dict)
    devices: dict[str, DeviceInfo] = field(default_factory=dict)
    integrations: dict[str, IntegrationInfo] = field(default_factory=dict)
    areas: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    automations: list[ScriptLike] = field(default_factory=list)
    scripts: list[ScriptLike] = field(default_factory=list)
    dashboards: list[Dashboard] = field(default_factory=list)
    generated_at: str = ""
    registry_ids: dict[str, str] = field(default_factory=dict)  # Registry-ID -> entity_id
    area_names: dict[str, str] = field(default_factory=dict)  # area_id -> Name

    def name(self, entity_id: str) -> str:
        info = self.entities.get(entity_id)
        return info.name if info else entity_id

    def info(self, entity_id: str) -> EntityInfo:
        return self.entities.get(entity_id) or EntityInfo(entity_id=entity_id, name=entity_id)

    def entity_for_registry_id(self, registry_id: str) -> str | None:
        return self.registry_ids.get(registry_id)

    def device_name(self, device_id: str) -> str | None:
        device = self.devices.get(device_id)
        return device.name if device else None

    def area_name(self, area_id: str) -> str | None:
        return self.area_names.get(area_id)
