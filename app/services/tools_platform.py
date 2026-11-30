"""Thin wrappers around the Windows tools that the Tools hub drives.

Everything here shells out to ``powercfg``, ``netsh`` or PowerShell and returns
plain data, so the UI never has to parse console text itself.  The functions
degrade to empty results instead of raising: a locked down machine should show
an empty list, not a traceback.
"""

from __future__ import annotations

import ctypes
import json
import logging
import re
import subprocess
import sys

log = logging.getLogger(__name__)

_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


# -- process helpers --------------------------------------------------------
def _decode(data: bytes) -> str:
    for encoding in ("utf-8", "mbcs", "cp1252"):
        try:
            return data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", "replace")


def run(args: list[str], timeout: float = 15) -> tuple[bool, str]:
    """Run a command with no console window; return ``(ok, combined output)``."""
    try:
        completed = subprocess.run(
            args,
            capture_output=True,
            timeout=timeout,
            creationflags=_NO_WINDOW,
        )
    except FileNotFoundError:
        return False, f"{args[0]} is not available on this system"
    except subprocess.TimeoutExpired:
        return False, f"{args[0]} timed out"
    except OSError as error:  # pragma: no cover - platform specific
        return False, str(error)
    output = (_decode(completed.stdout) + "\n" + _decode(completed.stderr)).strip()
    return completed.returncode == 0, output


def powershell(script: str, timeout: float = 25) -> tuple[bool, str]:
    return run(
        [
            "powershell",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            script,
        ],
        timeout=timeout,
    )


def _json(output: str):
    text = output.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        starts = [index for index in (text.find("["), text.find("{")) if index >= 0]
        if not starts:
            return None
        try:
            return json.loads(text[min(starts) :])
        except json.JSONDecodeError:
            return None


def _ps_quote(value: str) -> str:
    return "'" + str(value).replace("'", "''") + "'"


def is_admin() -> bool:
    """True when the process can change machine wide settings."""
    if sys.platform != "win32":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:  # pragma: no cover - platform specific
        return False


# -- power plans ------------------------------------------------------------
_GUID = re.compile(r"GUID:\s*([0-9a-fA-F-]{36})")
_PAREN = re.compile(r"\(([^)]*)\)")


def power_plans() -> list[dict]:
    """Every power scheme Windows knows about, with the active one flagged."""
    ok, output = run(["powercfg", "/list"])
    if not ok:
        log.debug("powercfg /list failed: %s", output)
        return []
    plans: list[dict] = []
    for line in output.splitlines():
        match = _GUID.search(line)
        if not match:
            continue
        name = _PAREN.search(line)
        plans.append(
            {
                "guid": match.group(1).lower(),
                "name": name.group(1).strip() if name else "",
                "active": line.rstrip().endswith("*"),
            }
        )
    return plans


def set_power_plan(guid: str) -> tuple[bool, str]:
    return run(["powercfg", "/setactive", str(guid)])


# -- DNS --------------------------------------------------------------------
DNS_PROVIDERS: list[tuple[str, list[str] | None]] = [
    ("Automatic (DHCP)", None),
    ("Cloudflare", ["1.1.1.1", "1.0.0.1"]),
    ("Google", ["8.8.8.8", "8.8.4.4"]),
    ("Quad9", ["9.9.9.9", "149.112.112.112"]),
    ("OpenDNS", ["208.67.222.222", "208.67.220.220"]),
    ("AdGuard", ["94.140.14.14", "94.140.15.15"]),
]


def network_adapters() -> list[dict]:
    """Connected adapters as ``{"name", "description"}``."""
    ok, output = powershell(
        "Get-NetAdapter -ErrorAction SilentlyContinue | "
        "Where-Object { $_.Status -eq 'Up' } | "
        "Select-Object Name,InterfaceDescription | ConvertTo-Json -Compress"
    )
    if not ok:
        log.debug("Get-NetAdapter failed: %s", output)
        return []
    data = _json(output) or []
    if isinstance(data, dict):
        data = [data]
    return [
        {"name": str(item.get("Name", "")), "description": str(item.get("InterfaceDescription", ""))}
        for item in data
        if isinstance(item, dict) and item.get("Name")
    ]


def adapter_dns(name: str) -> list[str]:
    ok, output = powershell(
        f"Get-DnsClientServerAddress -InterfaceAlias {_ps_quote(name)} "
        "-AddressFamily IPv4 -ErrorAction SilentlyContinue | "
        "Select-Object -ExpandProperty ServerAddresses | ConvertTo-Json -Compress"
    )
    if not ok:
        return []
    data = _json(output)
    if isinstance(data, str):
        data = [data]
    return [str(item) for item in (data or []) if item]


def set_adapter_dns(name: str, servers: list[str] | None) -> tuple[bool, str]:
    if servers:
        joined = ", ".join(_ps_quote(server) for server in servers)
        script = (
            f"Set-DnsClientServerAddress -InterfaceAlias {_ps_quote(name)} "
            f"-ServerAddresses @({joined})"
        )
    else:
        script = (
            f"Set-DnsClientServerAddress -InterfaceAlias {_ps_quote(name)} -ResetServerAddresses"
        )
    return powershell(script)


# -- Wi-Fi ------------------------------------------------------------------
def wifi_status() -> dict:
    """Current wireless link: SSID, signal percentage and radio details."""
    info = {
        "connected": False,
        "ssid": "",
        "signal": 0,
        "state": "",
        "bssid": "",
        "channel": "",
        "radio": "",
        "error": "",
    }
    if sys.platform != "win32":
        info["error"] = "Wi-Fi information is only available on Windows."
        return info
    ok, output = run(["netsh", "wlan", "show", "interfaces"])
    if not ok:
        info["error"] = output.strip()[:200] or "No wireless interface was found."
        return info
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if key == "ssid" and not info["ssid"]:
            info["ssid"] = value
        elif key == "bssid":
            info["bssid"] = value
        elif key == "state":
            info["state"] = value
        elif key == "signal":
            info["signal"] = min(100, int(re.sub(r"\D", "", value) or 0))
        elif key == "channel":
            info["channel"] = value
        elif key == "radio type":
            info["radio"] = value
    info["connected"] = bool(info["signal"]) or info["state"].lower().startswith(("connect", "verbind"))
    return info


def wifi_password(ssid: str) -> str:
    """The stored key for a saved profile, or an empty string."""
    ok, output = run(["netsh", "wlan", "show", "profile", f"name={ssid}", "key=clear"])
    if not ok:
        return ""
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        if "key content" in key.strip().lower():
            return value.strip()
    return ""


def _escape_wifi(text: str) -> str:
    return "".join("\\" + char if char in '\\;,:"' else char for char in text)


def wifi_qr_payload(ssid: str, password: str = "", security: str = "WPA") -> str:
    """The ``WIFI:`` URI that phones understand."""
    if not ssid:
        return ""
    if not password:
        return f"WIFI:T:nopass;S:{_escape_wifi(ssid)};;"
    return (
        f"WIFI:T:{security};S:{_escape_wifi(ssid)};"
        f"P:{_escape_wifi(password)};;"
    )


# -- bandwidth (QoS) --------------------------------------------------------
def qos_policies() -> list[dict]:
    ok, output = powershell(
        "Get-NetQosPolicy -PolicyStore ActiveStore -ErrorAction SilentlyContinue | "
        "Where-Object { $_.AppPathNameMatchCondition } | "
        "Select-Object Name,AppPathNameMatchCondition,ThrottleRateActionBitsPerSecond | "
        "ConvertTo-Json -Compress"
    )
    if not ok:
        return []
    data = _json(output) or []
    if isinstance(data, dict):
        data = [data]
    policies = []
    for item in data:
        if not isinstance(item, dict):
            continue
        policies.append(
            {
                "name": str(item.get("Name", "")),
                "app": str(item.get("AppPathNameMatchCondition", "")),
                "bits": int(item.get("ThrottleRateActionBitsPerSecond") or 0),
            }
        )
    return policies


def apply_throttle(name: str, exe_path: str, kilobytes_per_second: int) -> tuple[bool, str]:
    bits = max(1, int(kilobytes_per_second)) * 8 * 1024
    script = (
        f"Remove-NetQosPolicy -Name {_ps_quote(name)} -PolicyStore ActiveStore "
        "-Confirm:$false -ErrorAction SilentlyContinue; "
        f"New-NetQosPolicy -Name {_ps_quote(name)} "
        f"-AppPathNameMatchCondition {_ps_quote(exe_path)} "
        f"-ThrottleRateActionBitsPerSecond {bits} -PolicyStore ActiveStore | Out-Null"
    )
    return powershell(script, timeout=45)


def remove_throttle(name: str) -> tuple[bool, str]:
    return powershell(
        f"Remove-NetQosPolicy -Name {_ps_quote(name)} -PolicyStore ActiveStore -Confirm:$false"
    )
