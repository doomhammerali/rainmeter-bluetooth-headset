"""Detect a connected Bluetooth headset on Windows and write its name, battery
level, and connection status to a text file that the Rainmeter skin reads.

The script shells out to PowerShell and queries `Get-PnpDevice` for every
present Bluetooth device, then reads the device's battery level via the
documented PnP property key:

    {104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2  ->  DEVPKEY_Device_BatteryLevel

Headphones / earbuds report a 0-100 integer here when connected. Devices that
do not expose a battery (PCs, mice, keyboards without batteries, etc.) return
nothing and are skipped, so we naturally land on audio peripherals.

Output file (next to this script): bluetooth_status.txt
    Name=<friendly name>
    Battery=<0-100 or -->
    Status=<Connected|Disconnected>
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(HERE, "bluetooth_status.txt")

# PowerShell script that returns a JSON array of Bluetooth devices that expose
# a battery level. We deliberately keep this self-contained (no external
# modules) so users only need Python on PATH.
PS_SCRIPT = r"""
$ErrorActionPreference = 'SilentlyContinue'
$batteryKey = '{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2'
$devices = Get-PnpDevice -Class Bluetooth -PresentOnly
$result = @()
foreach ($d in $devices) {
    $prop = Get-PnpDeviceProperty -InstanceId $d.InstanceId -KeyName $batteryKey
    if ($prop -and $prop.Data -ne $null -and "$($prop.Data)" -ne '') {
        $result += [PSCustomObject]@{
            Name       = $d.FriendlyName
            Status     = $d.Status
            Battery    = [int]$prop.Data
            InstanceId = $d.InstanceId
        }
    }
}
if ($result.Count -eq 0) {
    '[]'
} else {
    $result | ConvertTo-Json -Compress
}
"""


def query_devices() -> list[dict[str, Any]]:
    """Run the PowerShell helper and return parsed device objects."""
    try:
        completed = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy", "Bypass",
                "-Command", PS_SCRIPT,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []

    raw = (completed.stdout or "").strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if isinstance(parsed, dict):
        # ConvertTo-Json emits a single object (not an array) when there's one
        # element; normalize to a list.
        return [parsed]
    if isinstance(parsed, list):
        return parsed
    return []


def pick_headset(devices: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Pick the most relevant device. Prefer a connected one; otherwise the
    first paired device with a battery."""
    if not devices:
        return None
    connected = [d for d in devices if str(d.get("Status", "")).upper() == "OK"]
    if connected:
        return connected[0]
    return devices[0]


def write_output(name: str, battery: str, status: str) -> None:
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(f"Name={name}\n")
        f.write(f"Battery={battery}\n")
        f.write(f"Status={status}\n")


def main() -> int:
    devices = query_devices()
    headset = pick_headset(devices)
    if headset is None:
        write_output(name="No headset found", battery="--", status="Disconnected")
        return 0

    name = str(headset.get("Name", "Unknown")).strip() or "Unknown"
    battery_raw = headset.get("Battery")
    if isinstance(battery_raw, int) and 0 <= battery_raw <= 100:
        battery = str(battery_raw)
    else:
        battery = "--"
    raw_status = str(headset.get("Status", "")).upper()
    status = "Connected" if raw_status == "OK" else "Disconnected"

    write_output(name=name, battery=battery, status=status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
