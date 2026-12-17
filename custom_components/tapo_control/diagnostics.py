"""Diagnostics support for Tapo: Cameras Control."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

# Config entry fields that must never leave the system
TO_REDACT_ENTRY = {
    "ip_address",
    "host",
    "username",
    "password",
    "cloud_username",
    "cloud_password",
    "reported_ip_address",
    "latitude",
    "longitude",
    "custom_stream1",
    "custom_stream2",
    "custom_stream6",
    "custom_stream7",
    "go2rtc_api_url",
    "media_sync_cold_storage_path",
    "media_sync_previous_storage_path",
}

# Only these device fields are exported: everything else (serial, MAC,
# device id, SSID...) can identify the user or the device.
BASIC_INFO_ALLOWED = {
    "device_model",
    "device_type",
    "device_alias_type",
    "sw_version",
    "hw_version",
    "fw_ver",
    "hw_ver",
    "type",
    "model",
}


def _summarise_basic_info(camData: Any) -> dict[str, Any]:
    if not isinstance(camData, dict):
        return {}
    basic_info = camData.get("basic_info")
    if not isinstance(basic_info, dict):
        return {}
    return {k: v for k, v in basic_info.items() if k in BASIC_INFO_ALLOWED}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    entryData = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    camData = entryData.get("camData") if isinstance(entryData, dict) else None
    controller = entryData.get("controller") if isinstance(entryData, dict) else None

    runtime: dict[str, Any] = {}
    if isinstance(entryData, dict):
        runtime = {
            "loaded": True,
            "is_parent": entryData.get("isParent"),
            "is_child": entryData.get("isChild"),
            "is_klap": getattr(controller, "isKLAP", None),
            "child_count": len(entryData.get("childDevices") or [])
            if isinstance(entryData.get("childDevices"), (list, dict))
            else 0,
            "media_sync_running": entryData.get("runningMediaSync"),
            "media_sync_stall_count": entryData.get("mediaSyncStallCount"),
            "motion_events_available": entryData.get("events") is not None,
        }

    return {
        "entry": {
            "title": "**REDACTED**",
            "version": entry.version,
            "data": async_redact_data(dict(entry.data), TO_REDACT_ENTRY),
            "options": async_redact_data(dict(entry.options), TO_REDACT_ENTRY),
        },
        "runtime": runtime,
        "device": _summarise_basic_info(camData),
    }
