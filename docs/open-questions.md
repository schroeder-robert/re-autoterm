# Open questions

Captures that answer any of these are very welcome. The most useful capture is
the raw traffic between the original panel and the heater while you change one
thing on the panel.

## Power mode

How does the panel switch to "Power" (constant level)?

- Setting settings byte 4 (work mode) to `02` together with the level, while
  heating: the level did not take effect.
- A [third-party reading](https://github.com/renewvan/hub/issues/115) of an
  Air 2D returned the settings `00 78 04 0F 00 05`: temperature source `04`,
  work mode `00`, level byte `05`. It is not stated how the heater was set up
  before.
- Hypothesis: power mode is temperature source `04`, and byte 4 only selects
  the behaviour of the temperature modes. Not confirmed yet.
- Also open: does a changed level take effect immediately while the heater
  runs, or only with the next `01` start?

## Work mode values

The meaning of byte 4 values `01` (heat + ventilation) and `03` (thermostat)
comes from the order of the modes on the panel. They have not been checked
against a capture.

## Panel temperature timeout

Does the heater fall back to its own sensor when `11` reports stop? How long
does it wait?

## Unknown bytes in the status

Bytes 2, 5, 7, 9, 10, 13 and 15–18 of the `0F` answer. Candidates: error code,
flame sensor, glow plug current, operating hours, altitude mode.

## Diagnostic frames

Content of the type `02` frames after `07 01`.

## Commands without payload documentation

`08`, `0B`, `0D`, `13`, `1C`, `1E`, and bytes 0, 1 and 3 of `23`.

## Error codes

Where the heater reports its error codes (for example after a failed start),
and what they mean.

## Air 4D and other models

Everything here was verified on an Air 2D. The Air 4D is said to use the same
protocol.

## Connector pinout

Pin assignment and voltage levels of the control connector.
