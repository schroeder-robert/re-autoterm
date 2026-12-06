#!/usr/bin/env python3
"""Build, check and decode Autoterm frames (no dependencies).

Examples:
    autoterm.py build 0F                      # request status
    autoterm.py build 02 FF FF 02 14 00 04    # write settings
    autoterm.py build 11 --temperature -3     # panel temperature -3 °C
    autoterm.py decode "AA 04 13 00 0F 00 01 00 13 7F 00 86 01 24 00 00 00 00 00 00 00 00 00 64 D9 49"
    autoterm.py selftest                      # check the documented examples

Sending is up to you, e.g. with pyserial:
    serial.Serial("/dev/ttyUSB0", 9600).write(bytes.fromhex(frame))
"""

from __future__ import annotations

import argparse
import sys

TYPES = {0x02: "diagnostic", 0x03: "request", 0x04: "response"}
COMMANDS = {
    0x01: "start heating",
    0x02: "settings",
    0x03: "stop",
    0x06: "version",
    0x07: "diagnostic mode",
    0x08: "fan speed",
    0x0B: "report",
    0x0D: "unlock",
    0x0F: "status",
    0x11: "panel temperature",
    0x13: "fuel pump",
    0x1C: "start / init",
    0x1E: "unknown",
    0x23: "ventilation only",
}
SOURCES = {0: "unknown", 1: "heater", 2: "panel", 3: "external", 4: "manual"}
MODES = {0: "temperature", 1: "heat + ventilation", 2: "power?", 3: "thermostat"}
STATUS = {
    (0, 1): "standby",
    (1, 0): "cooling flame sensor",
    (1, 1): "ventilation",
    (2, 0): "glow plug warm-up",
    (2, 1): "ignition preparation",
    (2, 2): "ignition",
    (2, 3): "ignition 2",
    (2, 4): "heating combustion chamber",
    (3, 0): "heating",
    (3, 35): "ventilation only",
    (3, 4): "cooling down",
    (3, 5): "temperature monitoring",
    (4, 0): "shutting down",
}


def crc16(data: bytes) -> bytes:
    """CRC-16/MODBUS, high byte first."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes((crc >> 8, crc & 0xFF))


def build(command: int, payload: bytes = b"", frame_type: int = 0x03) -> bytes:
    """Build a complete frame."""
    header = bytes((0xAA, frame_type, len(payload), 0x00, command))
    return header + payload + crc16(header + payload)


def int8(value: int) -> int:
    return value - 0x100 if value & 0x80 else value


def describe_payload(command: int, p: bytes) -> list[str]:
    """Human readable fields of a known payload."""
    out: list[str] = []
    if command in (0x01, 0x02, 0x03) and len(p) >= 6:
        timer = p[0] << 8 | p[1]
        out += [
            f"run time      {'unlimited' if timer == 0xFFFF else f'{timer} min'}",
            f"temp source   {p[2]} ({SOURCES.get(p[2], '?')})",
            f"target        {p[3]} °C",
            f"work mode     {p[4]} ({MODES.get(p[4], '?')})",
            f"level         {p[5] + 1} (raw {p[5]})",
        ]
    elif command == 0x0F and len(p) >= 15:
        code = (p[0], p[1])
        ext = "none" if p[4] == 0x7F else f"~{75 - 0.655 * int8(p[4]):.1f} °C"
        out += [
            f"status        {p[0]}.{p[1]} ({STATUS.get(code, '?')})",
            f"intake        {int8(p[3])} °C",
            f"external      {ext} (raw {p[4]})",
            f"voltage       {p[6] / 10:.1f} V",
            f"heat exch.    {p[8] - 15} °C",
            f"fan target    {p[11] * 60} rpm",
            f"fan actual    {p[12] * 60} rpm",
            f"fuel pump     {p[14] / 100:.2f} Hz",
            "unknown       "
            + " ".join(
                f"[{i}]={p[i]:02X}" for i in (2, 5, 7, 9, 10, 13, *range(15, len(p)))
            ),
        ]
    elif command == 0x06 and len(p) >= 5:
        out.append(f"firmware      {'.'.join(str(b) for b in p[:4])}, blackbox {p[4]}")
    elif command == 0x11 and p:
        out.append(f"temperature   {int8(p[0])} °C")
    elif command == 0x23 and len(p) >= 4:
        out.append(
            f"level         {p[2] + 1} (raw {p[2]}), other bytes {p[0]:02X} {p[1]:02X} {p[3]:02X}"
        )
    return out


def decode(frame: bytes) -> list[str]:
    """Check and describe one frame."""
    if len(frame) < 7 or frame[0] != 0xAA:
        return ["not a frame (too short or no AA start byte)"]
    length = frame[2]
    expected = 5 + length + 2
    lines = [
        f"type          {frame[1]:02X} ({TYPES.get(frame[1], '?')})",
        f"command       {frame[4]:02X} ({COMMANDS.get(frame[4], '?')})",
        f"length        {length}",
    ]
    if len(frame) != expected:
        lines.append(
            f"LENGTH MISMATCH: frame has {len(frame)} bytes, header says {expected}"
        )
        return lines
    body, crc = frame[:-2], frame[-2:]
    good = crc16(body)
    lines.append(
        f"crc           {crc.hex(' ').upper()} "
        + ("ok" if crc == good else f"WRONG, expected {good.hex(' ').upper()}")
    )
    payload = frame[5:-2]
    lines.append(f"payload       {payload.hex(' ').upper() or '-'}")
    lines += describe_payload(frame[4], payload)
    return lines


EXAMPLES = [
    "AA 03 06 00 01 01 00 04 10 00 08 B3 EE",
    "AA 04 06 00 01 01 00 04 10 00 08 69 5F",
    "AA 03 00 00 02 9D BD",
    "AA 04 06 00 02 01 00 04 10 00 08 69 6C",
    "AA 03 00 00 03 5D 7C",
    "AA 04 00 00 03 29 7D",
    "AA 03 00 00 06 5E BC",
    "AA 04 05 00 06 02 01 03 04 03 C1 6E",
    "AA 03 01 00 07 01 1D 9E",
    "AA 03 00 00 0F 58 7C",
    "AA 04 13 00 0F 00 01 00 13 7F 00 86 01 24 00 00 00 00 00 00 00 00 00 64 D9 49",
    "AA 03 01 00 11 14 B2 51",
    "AA 04 01 00 11 14 72 E4",
    "AA 03 04 00 23 FF FF 08 FF E1 0B",
    "AA 04 04 00 23 FF FF 08 43 B6 4B",
]


def parse_bytes(values: list[str]) -> bytes:
    return bytes.fromhex(" ".join(values).replace(",", " "))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="action", required=True)
    b = sub.add_parser("build", help="build a request frame")
    b.add_argument("command", help="command id in hex, e.g. 0F")
    b.add_argument("payload", nargs="*", help="payload bytes in hex")
    b.add_argument(
        "--temperature",
        type=float,
        help="payload as a signed temperature in °C (command 11)",
    )
    b.add_argument(
        "--response", action="store_true", help="build a response (type 04) instead"
    )
    d = sub.add_parser("decode", help="check and decode a frame")
    d.add_argument("frame", nargs="+", help="frame bytes in hex")
    sub.add_parser("selftest", help="verify the documented examples")
    args = parser.parse_args()

    if args.action == "build":
        command = int(args.command, 16)
        if args.temperature is not None:
            payload = bytes((max(-99, min(99, round(args.temperature))) & 0xFF,))
        else:
            payload = parse_bytes(args.payload) if args.payload else b""
        frame = build(command, payload, 0x04 if args.response else 0x03)
        print(frame.hex(" ").upper())
        return 0
    if args.action == "decode":
        print("\n".join(decode(parse_bytes(args.frame))))
        return 0
    failed = 0
    for example in EXAMPLES:
        frame = bytes.fromhex(example)
        ok = (
            crc16(frame[:-2]) == frame[-2:]
            and build(frame[4], frame[5:-2], frame[1]) == frame
        )
        failed += not ok
        print(("ok    " if ok else "FAIL  ") + example)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
