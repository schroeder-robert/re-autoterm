# Frame layout

Every frame in both directions has the same structure: a 5 byte header, a
payload of variable length and a 2 byte checksum.

| Byte | Example | Description | |
| ---: | ---: | :--- | :-: |
| 0 | `AA` | Start byte, always `AA` | ✅ |
| 1 | `04` | Frame type: `02` diagnostic, `03` request, `04` response | ✅ |
| 2 | `13` | Payload length in bytes | ✅ |
| 3 | `00` | Always `00` in all captures | 🔶 |
| 4 | `0F` | Command id, see [commands](commands.md) | ✅ |
| 5 … | | Payload (`length` bytes) | ✅ |
| −2, −1 | `D9 49` | CRC-16, high byte first | ✅ |

The response to a request carries the same command id.

## Checksum ✅

CRC-16/MODBUS (polynomial `0xA001` reflected, initial value `0xFFFF`) over all
bytes before the checksum, header included. Unlike most Modbus devices the
**high byte is sent first**.

```python
def crc16(data: bytes) -> bytes:
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes((crc >> 8, crc & 0xFF))
```

```javascript
function crc16 (bytes) {
  let crc = 0xFFFF
  for (const byte of bytes) {
    crc ^= byte
    for (let i = 0; i < 8; i++) crc = crc & 1 ? (crc >> 1) ^ 0xA001 : crc >> 1
  }
  return [(crc >> 8) & 0xFF, crc & 0xFF]
}
```

## Examples

All checksums below were recomputed with the function above.

| | Header | Payload | CRC | |
| - | :- | :- | :- | :- |
| ▶ | `AA 03 00 00 0F` | | `58 7C` | read status |
| ◀ | `AA 04 13 00 0F` | `00 01 00 13 7F 00 86 01 24 00 00 00 00 00 00 00 00 00 64` | `D9 49` | status: standby |
| ▶ | `AA 03 00 00 02` | | `9D BD` | read settings |
| ◀ | `AA 04 06 00 02` | `01 00 04 10 00 08` | `69 6C` | settings |
| ▶ | `AA 03 01 00 11` | `14` | `B2 51` | panel temperature 20 °C |
| ◀ | `AA 04 01 00 11` | `14` | `72 E4` | echo |

`tools/autoterm.py build 0F` and `tools/autoterm.py decode "AA 04 …"` do this
for any frame.
