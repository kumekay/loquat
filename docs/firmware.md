# Firmware

This repository contains no firmware. The plan is ZMK on the XIAO nRF52840. This page lists what the board needs from the firmware. The [hardware page](hardware.md) has the pin table and the I2C addresses.

## Pins

- I2C is on D8 (SDA) and D9 (SCL). These are not the default I2C pins of the XIAO.
- The interrupt lines are D0 (INT_L, left expander) and D7 (INT_R, right expander). Each line has a 100 kΩ pull-up resistor on the hub.
- The touchpad uses D2 (RDY) and D3 (NRST).
- The soft off button is on D10. It connects the pin to GND.
- The AUX header uses D6, D5, D4 and D1.

Nordic lists P1.13 (D8) and P1.14 (D9) as pins for low frequency signals only. Fast signals on these pins can decrease the sensitivity of the radio. Use 100 kHz for the I2C bus. This speed is sufficient for the keys and the touchpad. The effect on the radio is not measured on this board.

## Key scan

Each key connects one expander pin to GND. The firmware must turn on the internal pull-up resistor of each key pin and read a low level as a pressed key. The [key map](key-map.md) gives the pin of each key. The key order of the right wing is not the mirror of the left wing.

The plan is to scan the keys on interrupts. An expander pulls its INT line low when a key pin changes.

Stock ZMK cannot do this. The state on 2026-12-13, with ZMK commit `603bc3c` and its Zephyr fork `v4.1.0+zmk-fixes`:

- The ZMK driver `kscan_gpio_direct.c` requests level interrupts.
- The Zephyr driver for the PCAL6524, `gpio_pca_series.c`, supports only edge interrupts. It returns `-ENOTSUP` for a level interrupt.
- Thus only polling works (`CONFIG_ZMK_KSCAN_DIRECT_POLLING`). Polling reads the I2C bus all the time and uses much more current.

That copy of the Zephyr driver also has two bugs:

- It sets the wrong edge configuration for the pins of port 2. These are the keys K17 to K21.
- It changes a pin to a high output for `GPIO_DISCONNECTED`. ZMK uses this flag when the key scan stops. A held key then connects a high output to GND.

The firmware needs a Zephyr module with a changed driver or a changed key scan. This is not tested on hardware.

## Soft off

The button on D10 puts the keyboard into ZMK soft off and wakes it. The firmware must do these steps before soft off:

1. Set the SUSPEND bit of the touchpad (register 0x0432, bit 0). Without this bit, the touchpad uses approximately 23 µA.
2. Keep the touchpad NRST high. A low level uses approximately 73 µA through the internal pull-up resistor.
3. Put the flash chip on the XIAO into deep power-down. In standby it uses approximately 18 µA.
4. Hold the RST pin of the fingerprint sensor low.

A key that you hold down in soft off uses approximately 33 µA. It uses 33 µA more if the INT line is active.

The touchpad does not sense touch in Suspend. Only the power button wakes the keyboard.

## AUX header

On the T14 build, the mouse keys connect AUX1, AUX2 and AUX3 to GND. Use the internal pull-up resistors of the nRF52840 for these pins.

On the Legion Go build, the fingerprint sensor uses a UART at 19200 bps:

- AUX1 (D6): WAKE, input. It goes high when a finger touches the sleeping sensor.
- AUX2 (D5): RST, output. High turns the sensor on.
- AUX3 (D4): UART RX of the hub.
- AUX4 (D1): UART TX of the hub.
