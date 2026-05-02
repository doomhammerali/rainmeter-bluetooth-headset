# Bluetooth Headset Rainmeter Skin

A Rainmeter skin for Windows that shows your connected Bluetooth headset's
**name**, **battery percentage**, and **connection status**. Battery data is
queried by a small Python helper that calls Windows' PnP API via PowerShell —
the same source the Settings → Bluetooth & devices page uses, so anything that
shows a battery there will show one here.

![Layout](https://i.imgur.com/placeholder.png)

```
┌──────────────────────────────────────┐
│  BLUETOOTH HEADSET                   │
│                                      │
│  Sony WH-1000XM4                     │
│  Status: Connected                   │
│  Battery: 85%                        │
│  ████████████████████░░░░            │
└──────────────────────────────────────┘
```

## Requirements

- Windows 10 or 11
- [Rainmeter](https://www.rainmeter.net/) 4.0+
- Python 3 on `PATH` (test with `python --version` in a new terminal)

## Installation

### Option A — One-click install (`.rmskin`)

1. Double-click **`BluetoothHeadset.rmskin`**. The Rainmeter Skin Installer
   will open and offer to install the skin.
2. Click *Install*. When it finishes, the skin loads automatically.

### Option B — Manual install (zip)

1. Close Rainmeter (right-click the tray icon → *Exit*) so it's not holding
   any files open.
2. Extract `BluetoothHeadset.zip` and copy the **`BluetoothHeadset`** folder
   (inside `Skins/`) into your Rainmeter skins directory:

   ```
   %APPDATA%\Rainmeter\Skins\BluetoothHeadset
   ```

   Tip: paste `%APPDATA%\Rainmeter\Skins` into File Explorer's address bar to
   open it directly.
3. Start Rainmeter again.
4. Right-click the tray icon → **Skins** → **BluetoothHeadset** →
   **BluetoothHeadset.ini** → **Load**.

## How it works

```
┌──────────────────────────┐  every 60s   ┌──────────────────────────┐
│ BluetoothHeadset.ini     │ ───────────► │ @Resources/              │
│   RunCommand: python …   │              │   bluetooth_status.py    │
│                          │              │      │                   │
│   WebParser reads file   │ ◄─────────── │      ▼                   │
│   → Name / Battery / OK  │   writes     │   bluetooth_status.txt   │
└──────────────────────────┘              └──────────────────────────┘
```

- `bluetooth_status.py` runs PowerShell:
  - `Get-PnpDevice -Class Bluetooth -PresentOnly` lists paired devices.
  - `Get-PnpDeviceProperty … -KeyName '{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2'`
    reads `DEVPKEY_Device_BatteryLevel` for each. Devices that don't expose a
    battery (PCs, most mice/keyboards, etc.) are filtered out, which leaves
    audio peripherals like headsets/earbuds.
  - It picks the first device whose Status is `OK` (connected) and writes
    `Name=…`, `Battery=…`, `Status=…` to `bluetooth_status.txt`.
- The Rainmeter skin runs the script every 60 seconds (`RefreshSeconds`),
  parses the file with one `WebParser` regex, and renders three meters plus a
  battery bar. Click the title bar to refresh on demand.

## Customizing

Edit `[Variables]` at the top of `BluetoothHeadset.ini`:

| Variable         | Default                   | Description                                   |
|------------------|---------------------------|-----------------------------------------------|
| `PythonExe`      | `python`                  | Use `py` if you only have the Python launcher |
| `RefreshSeconds` | `60`                      | How often to re-poll the OS                   |
| `AccentColor`    | `120,200,255,255`         | Title + bar color (RGBA)                      |
| `TextColor`      | `240,240,240,255`         | Headset name color                            |
| `BgColor`        | `20,20,30,210`            | Card background color                         |

After editing, right-click the skin → **Refresh skin**.

## Troubleshooting

- **Shows "Initializing…" and never updates** — Python likely isn't on PATH.
  Open a fresh PowerShell window and run `python --version`. If that fails,
  install Python from [python.org](https://www.python.org/downloads/) (check
  the *Add Python to PATH* box) or change `PythonExe=py` in the skin.
- **Says "No headset found" while my headset is connected** — Some headsets
  don't report battery to Windows over the standard Bluetooth profile (notably
  many older AirPods clones). Confirm by checking *Settings → Bluetooth &
  devices*: if no battery icon appears there either, Windows can't see it.
- **Wrong device picked** (you have two Bluetooth devices with batteries) —
  Run `@Resources\bluetooth_status.py` once manually and inspect
  `bluetooth_status.txt` to see what was detected. If you need to filter to a
  specific device, edit the `pick_headset` function in the script.

## Files

```
BluetoothHeadset/
├── BluetoothHeadset.ini             # the skin
└── @Resources/
    ├── bluetooth_status.py          # Python helper (called by the skin)
    └── bluetooth_status.txt         # output (written by the script)
```

## License

MIT
