# re-autoterm

Reverse engineering of the serial protocol that Autoterm air heaters (Air 2D,
probably Air 4D) use to talk to their control panels.

This is the result of sniffing the original Comfort Control panel and of
running two implementations against a real Air 2D for several years. It is not
official and not complete. Corrections and new findings are very welcome:
open an issue or a pull request, ideally with a capture of the bytes.

It replaces the older notes in
[autoterm-air-2d-serial-control](https://github.com/schroeder-robert/autoterm-air-2d-serial-control),
which are outdated.

## Contents

| Document | What it covers |
| --- | --- |
| [docs/connection.md](docs/connection.md) | Serial settings, adapter, polling |
| [docs/frame.md](docs/frame.md) | Frame layout, CRC, examples |
| [docs/commands.md](docs/commands.md) | Every known command with payloads |
| [docs/status.md](docs/status.md) | Status response and status codes |
| [docs/open-questions.md](docs/open-questions.md) | What is not understood yet |
| [tools/autoterm.py](tools/autoterm.py) | Build, check and decode frames on the command line |

## Confidence

Every field in these documents is marked:

| Mark | Meaning |
| --- | --- |
| ✅ | Used in a working implementation against a real heater |
| 🔶 | Observed or plausible, but not verified in all situations |
| ❓ | Unknown or a guess |

## Quick reference

```
AA | type | length | 00 | command | payload … | CRC16 (high byte first)
```

- 9600 baud, 8N1, the controller asks and the heater answers.
- `type`: `03` request, `04` response, `02` diagnostic frame.
- CRC-16/MODBUS over everything before the checksum.

| Command | Name | Status |
| --- | --- | --- |
| `01` | Start heating (with settings) | ✅ |
| `02` | Read / write settings | ✅ |
| `03` | Stop (heating and ventilation) | ✅ |
| `06` | Firmware version | ✅ |
| `07` | Diagnostic mode on/off | 🔶 |
| `08` | Fan speed | ❓ |
| `0B` | Report | ❓ |
| `0D` | Unlock | ❓ |
| `0F` | Status | ✅ |
| `11` | Panel temperature | ✅ |
| `13` | Fuel pump | ❓ |
| `1C` | Start / init | ❓ |
| `1E` | Unknown | ❓ |
| `23` | Start ventilation only | ✅ |

## Implementations

- [ha-autoterm](https://github.com/schroeder-robert/ha-autoterm): Home Assistant
  integration (Python), see `custom_components/autoterm/protocol.py`.
- [vantelligence_connector](https://github.com/schroeder-robert/vantelligence_connector):
  the former MQTT add-on (JavaScript), `src/modules/Autoterm_Air_2D.js`.

## Disclaimer

Sending wrong commands to a fuel-burning heater can be dangerous. Use this at
your own risk, never leave an experimental setup unattended, and keep the
original control panel at hand. Autoterm is a trademark of its owner; this
project is not affiliated with or endorsed by Autoterm.
