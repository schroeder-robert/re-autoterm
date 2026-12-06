# Commands

Frames are written as `header | payload | CRC`. ▶ is sent by the controller,
◀ is the heater's answer. Examples marked *constructed* were built with the
documented layout and a computed checksum, not copied from a capture.

## `01` Start heating ✅

Starts heating with the settings in the payload (same 6 bytes as
[`02`](#02-settings-)). The heater answers with the settings it accepted.

| | Frame | |
| - | :- | :- |
| ▶ | `AA 03 06 00 01 \| 01 00 04 10 00 08 \| B3 EE` | capture |
| ◀ | `AA 04 06 00 01 \| 01 00 04 10 00 08 \| 69 5F` | capture |
| ▶ | `AA 03 06 00 01 \| FF FF 02 14 00 04 \| 35 AE` | constructed: unlimited, panel sensor, 20 °C, level 5 |

## `02` Settings ✅

With an empty payload the heater returns its settings. With the 6 byte payload
it stores them and returns what it stored. Compare the answer with the request:
a value the heater does not accept comes back changed.

| | Frame | |
| - | :- | :- |
| ▶ | `AA 03 00 00 02 \| \| 9D BD` | read |
| ◀ | `AA 04 06 00 02 \| 01 00 04 10 00 08 \| 69 6C` | capture |
| ▶ | `AA 03 06 00 02 \| FF FF 02 14 00 04 \| 35 9D` | constructed write |

### Payload

| Byte | Example | Description | |
| ---: | ---: | :--- | :-: |
| 0–1 | `FF FF` | Run time in minutes, big endian. `FF FF` = unlimited, up to 720 (12 h) | ✅ |
| 2 | `02` | Temperature source, see below | ✅ |
| 3 | `14` | Target temperature in °C, 0–30 | ✅ |
| 4 | `00` | Work mode, see below | 🔶 |
| 5 | `04` | Power level 0–9, shown as 1–10 on the panel | ✅ |

Older notes read byte 0 as a "use run time" flag and byte 1 as the run time.
Reading both as one 16 bit value matches all captures (`01 00` = 256 min,
`00 78` = 120 min) and the implementations.

### Temperature source (byte 2)

| Value | Meaning | |
| ---: | :--- | :-: |
| `00` | unknown / not set | 🔶 |
| `01` | heater's own intake sensor | ✅ |
| `02` | control panel, temperature from command `11` | ✅ |
| `03` | external sensor on the heater | ✅ |
| `04` | no temperature control ("manual") | 🔶 |

### Work mode (byte 4)

Names as on the Comfort Control panel:

| Value | Mode | Behaviour (manual of the Comfort Control) | |
| ---: | :--- | :--- | :-: |
| `00` | Temperature | Holds the target by reducing power, combustion keeps running | 🔶 |
| `01` | Heat + ventilation | Heats to 1 °C above the target, then only ventilates until 5 °C below, then heats again | 🔶 |
| `02` | Power | Runs constantly at the chosen level | ❓ |
| `03` | Thermostat | Heats to the target, then stops combustion and fan; restarts after the temperature has dropped | 🔶 |

How the **power mode** is selected is the main open question: setting byte 4 to
`02` while heating did not make the level take effect in a test, and a
third-party reading shows source `04` with mode `00`.
See [open questions](open-questions.md#power-mode).

## `03` Stop ✅

Stops heating or ventilation. The heater runs its cool-down (status `3.4`,
then `4.0`) before it returns to standby. An empty payload works; the panel
and the implementations send the current settings.

| | Frame | |
| - | :- | :- |
| ▶ | `AA 03 00 00 03 \| \| 5D 7C` | capture |
| ◀ | `AA 04 00 00 03 \| \| 29 7D` | capture |
| ▶ | `AA 03 06 00 03 \| FF FF 02 14 00 04 \| F5 8D` | constructed, with settings |

## `06` Version ✅

| | Frame |
| - | :- |
| ▶ | `AA 03 00 00 06 \| \| 5E BC` |
| ◀ | `AA 04 05 00 06 \| 02 01 03 04 03 \| C1 6E` |

| Byte | Example | Description | |
| ---: | ---: | :--- | :-: |
| 0–3 | `02 01 03 04` | Firmware version 2.1.3.4 | ✅ |
| 4 | `03` | Blackbox version | ✅ |

## `07` Diagnostic mode 🔶

`01` switches diagnostic mode on, `00` off. While it is on, the heater sends
frames of type `02` by itself. Their content is not decoded yet ❓; known ids
are `00` (connect) and `01` (heater).

| | Frame |
| - | :- |
| ▶ | `AA 03 01 00 07 \| 01 \| 1D 9E` |
| ▶ | `AA 03 01 00 07 \| 00 \| DD 5F` |

## `08` Fan speed ❓

Name from the panel's command set. Payload unknown.

## `0B` Report ❓

The former connector sent three variants, probably requests for blocks of a
stored report (error log or operating data). Answers not decoded.

| | Frame |
| - | :- |
| ▶ | `AA 03 03 00 0B \| 00 40 40 \| 2B CB` |
| ▶ | `AA 03 03 00 0B \| 00 80 40 \| 2B 9B` |
| ▶ | `AA 03 03 00 0B \| 00 C0 40 \| EB AA` |

## `0D` Unlock ❓

Name only. Possibly unlocks the heater after a lockout (repeated failed
starts).

## `0F` Status ✅

See [status](status.md).

## `11` Panel temperature ✅

Reports the room temperature measured by the panel. The heater uses it when
the temperature source is `02` and echoes the value.

| | Frame | |
| - | :- | :- |
| ▶ | `AA 03 01 00 11 \| 14 \| B2 51` | 20 °C, capture |
| ◀ | `AA 04 01 00 11 \| 14 \| 72 E4` | echo |
| ▶ | `AA 03 01 00 11 \| FD \| 3C 90` | −3 °C, constructed |

| Byte | Description | |
| ---: | :--- | :-: |
| 0 | Temperature in whole °C, signed (two's complement) | ✅ |

## `13` Fuel pump ❓

Name only. Probably priming the fuel pump (filling the line after
installation).

## `1C` Start / init ❓

Seen when the panel starts up. Not needed to control the heater: `02` and `0F`
are answered without it (also observed in
[renewvan/hub#115](https://github.com/renewvan/hub/issues/115)).

## `1E` Unknown ❓

## `23` Ventilation only ✅

Starts the fan without combustion (status `3.35`).

| | Frame | |
| - | :- | :- |
| ▶ | `AA 03 04 00 23 \| FF FF 08 FF \| E1 0B` | capture |
| ◀ | `AA 04 04 00 23 \| FF FF 08 43 \| B6 4B` | capture |
| ▶ | `AA 03 04 00 23 \| 00 00 04 FF \| C5 0E` | as the implementations send it, level 5 |

| Byte | Description | |
| ---: | :--- | :-: |
| 0–1 | `FF FF` in the capture, `00 00` in the implementations; probably run time like settings bytes 0–1 | ❓ |
| 2 | Fan level 0–9 (shown as 1–10) | ✅ |
| 3 | `FF` in the request; `43` in the answer | ❓ |
