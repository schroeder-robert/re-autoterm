# Connection

## Serial settings ✅

| Setting | Value |
| --- | --- |
| Baud rate | 9600 |
| Data bits | 8 |
| Parity | none |
| Stop bits | 1 |

A plain USB-to-TTL serial adapter works. The heater talks on the same lines
the original control panel uses.

The pinout of the heater's control connector is not documented here yet ❓.
If you know it for certain (ideally with the wire colours of the original
harness), please add it.

## Who talks when ✅

The controller (panel, or your adapter) sends a request, the heater answers
with a response that carries the same command id. The heater never sends
anything on its own, except diagnostic frames after diagnostic mode was
switched on (see command `07`).

Only one controller should be connected. With the original panel and your
adapter on the same line at the same time, both talk over each other.

## Polling as the panel does it 🔶

The implementations poll every 2 seconds:

1. `0F` status
2. `02` settings (read, empty payload)

and send `11` with the room temperature whenever it changes, plus every
30 seconds while a temperature source "panel" is used. The original panel
reports its temperature continuously; whether the heater falls back to another
sensor when the reports stop is not verified ❓.

`06` version is read once at start.

## Robustness

- Resynchronise on the start byte `AA` and check the CRC: a stray `AA` inside
  a payload must not stall the decoder. Checking that byte 1 is `02`, `03` or
  `04` and byte 3 is `00` filters most false starts before waiting for the
  length.
- Send one request at a time and wait for its answer (or a timeout of about
  a second) before the next one.
