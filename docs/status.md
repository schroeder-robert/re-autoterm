# Status – command `0F`

| | Frame |
| - | :- |
| ▶ | `AA 03 00 00 0F \| \| 58 7C` |
| ◀ | `AA 04 13 00 0F \| 00 01 00 13 7F 00 86 01 24 00 00 00 00 00 00 00 00 00 64 \| D9 49` |

The answer has 19 bytes in all captures. The implementations only rely on the
first 15.

## Payload

| Byte | Example | Description | |
| ---: | ---: | :--- | :-: |
| 0 | `00` | Status code, major part (see below) | ✅ |
| 1 | `01` | Status code, minor part | ✅ |
| 2 | `00` | ? | ❓ |
| 3 | `13` | Intake temperature in °C, signed (`13` = 19 °C) | ✅ |
| 4 | `7F` | External sensor, raw. Approximation: `75 − 0.655 × value` °C with the value signed. `7F` = no sensor | 🔶 |
| 5 | `00` | ? | ❓ |
| 6 | `86` | Supply voltage × 10 (`86` = 13.4 V) | ✅ |
| 7 | `01` | ? | ❓ |
| 8 | `24` | Heat exchanger temperature + 15 (`24` = 21 °C) | ✅ |
| 9 | `00` | ? | ❓ |
| 10 | `00` | ? | ❓ |
| 11 | `00` | Fan speed target in rpm / 60 | ✅ |
| 12 | `00` | Fan speed actual in rpm / 60 | ✅ |
| 13 | `00` | ? | ❓ |
| 14 | `00` | Fuel pump frequency × 100 (Hz) | ✅ |
| 15–17 | `00` | ? | ❓ |
| 18 | `64` | ? Always `64` (100) so far | ❓ |

The external sensor formula is a linear fit over the range of a camper
interior, not the real sensor curve. Older notes read byte 4 as a plain signed
temperature, which does not match the values shown by the panel.

## Status codes

Shown as `major.minor`, the same way as on the panel.

| Code | Meaning | |
| :- | :- | :-: |
| `0.1` | Standby | ✅ |
| `1.0` | Cooling flame sensor | ✅ |
| `1.1` | Ventilation (purge before start) | ✅ |
| `2.0` | Glow plug warm-up | 🔶 |
| `2.1` | Ignition preparation | 🔶 |
| `2.2` | Ignition | ✅ |
| `2.3` | Ignition, second attempt | 🔶 |
| `2.4` | Heating combustion chamber | ✅ |
| `3.0` | Heating | ✅ |
| `3.35` | Ventilation only | ✅ |
| `3.4` | Cooling down | ✅ |
| `3.5` | Temperature monitoring (waiting, thermostat) | 🔶 |
| `4.0` | Shutting down | ✅ |

For a simple on/off state: `0.1` and `4.0` count as off, `3.35` as ventilation,
everything else as heating.

Error codes of the heater (shown as numbers on the panel) are not decoded yet ❓.
