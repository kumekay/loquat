# Hardware

This page describes the main board in `loquat-pcb/` and the mouse key board in `mousekeys-pcb/`. The [key map](key-map.md) lists the keys. The [firmware page](firmware.md) lists what the firmware must do.

## Two builds from one board

One PCB design serves two builds. The board has three parts: a hub in the center and a wing on each side. The hub holds the controller and the touchpad connector. Each wing holds the keys of one hand.

| | Legion Go | ThinkPad T14 Gen 1 |
|---|---|---|
| Keys | 40 | 42 |
| Board | One piece, fits in 207 × 130 mm | Cut into 3 pieces: hub, left wing, right wing |
| Bottom key of the outer pinky column | Cut off (SW1 and SW40) | Kept |
| Fingerprint sensor | Yes | No |
| Mouse keys | No | Yes, 3 keys on the mouse key board |

The Legion Go tablet without its controllers is 210 × 131 mm.

The board has a break line for each cut. A break line is a row of 1 mm slots with solid bridges between them. There is one break line between the hub and each wing, and one around each bottom key of the outer pinky column. To separate a part, cut its bridges.

## Parts

All parts are on the front of the board.

| Reference | Part | Function |
|---|---|---|
| U1 | Seeed XIAO nRF52840 | Controller with radio, USB-C and battery charger |
| U2, U3 | NXP PCAL6524 (HUQFN32) | I2C expander with 24 pins, one for each wing |
| SW1 to SW42 | Kailh PG1316S | Key switches, 21 for each wing |
| SW46 | Push button | Soft off button |
| D1 | B5819W Schottky diode | Connects the charge holes J18 to the 5V pin of the XIAO |
| R1, R2 | 4.7 kΩ | Pull-up resistors of SDA and SCL, on the hub |
| R3, R4 | 100 kΩ | Pull-up resistors of INT_L and INT_R, on the hub |
| R5, R6 | 100 kΩ | Pull-up resistor of the RESET pin of each expander |
| R7 | 5.1 kΩ | Connects the detect hole of J18 to GND, on the hub |
| C1 to C6 | 2 × 100 nF and 1 × 1 µF for each expander | Supply capacitors |
| JP1, JP2 | Solder jumper with 3 pads | I2C address of each expander |
| H1 to H14 | 2.2 mm hole | Mounting holes for M2 screws |

The touchpad is an Azoteq TPS43, 43 × 40 mm. Its chip is the IQS572 with the IQS5xx-B000 firmware. It connects to J3 or to J17.

Each key connects one expander pin to GND. The board has no key matrix and no diodes. The pull-up resistors of the key pins are inside the expanders.

## XIAO pins

| XIAO pin | nRF52840 pin | Net | Function |
|---|---|---|---|
| D0 | P0.02 | INT_L | Interrupt from the left expander |
| D1 | P0.03 | AUX4 | AUX header, hole 4 |
| D2 | P0.28 | TP_RDY | Touchpad RDY |
| D3 | P0.29 | TP_NRST | Touchpad reset |
| D4 | P0.04 | AUX3 | AUX header, hole 3 |
| D5 | P0.05 | AUX2 | AUX header, hole 2 |
| D6 | P1.11 | AUX1 | AUX header, hole 1 |
| D7 | P1.12 | INT_R | Interrupt from the right expander |
| D8 | P1.13 | SDA | I2C data |
| D9 | P1.14 | SCL | I2C clock |
| D10 | P1.15 | PWR_BTN | Soft off button SW46, to GND |
| 5V | | VBUS | Charge input from J18 through D1 |
| BAT+, BAT- (pads on the bottom) | | VBAT, GND | Battery connector J4 |

The XIAO has no spare pins.

## I2C bus

The two expanders and the touchpad share one I2C bus.

| Device | Address | ADDR pin |
|---|---|---|
| U2, left wing | 0x22 | GND |
| U3, right wing | 0x23 | 3V3 |

The jumpers JP1 (left wing) and JP2 (right wing) set the ADDR pin. Pad 1 is GND, pad 2 is ADDR and pad 3 is 3V3. Both jumpers are open on a new board, so you must close them:

1. On the left wing, bridge pad 2 of JP1 to pad 1.
2. On the right wing, bridge pad 2 of JP2 to pad 3.

## Connectors

| Reference | Location | Type | Function |
|---|---|---|---|
| J1, J2 | Hub, left and right edge | FFC, 5 pins, 0.5 mm pitch | Link to the left and the right wing |
| J7, J8 | Hub, left and right edge | 5 holes, 2.54 mm pitch | Link to the left and the right wing |
| J10, J11 | Left and right wing, hub side | 5 holes, 2.54 mm pitch | Link to the hub |
| J12, J13 | Left and right wing, outer top corner | FFC, 5 pins, 0.5 mm pitch | Link to the hub |
| J3 | Hub | FFC, 6 pins, 0.5 mm pitch | Touchpad |
| J17 | Hub | 6 holes, 2.54 mm pitch | Touchpad |
| J9 | Hub | 6 holes, 2.54 mm pitch | AUX header |
| J4 | Hub, left edge | Header, 2 pins, 1.25 mm pitch, side entry | Battery |
| J18 | Hub, near the USB port | 3 holes, 2.54 mm pitch | 5 V charge input with a detect contact |

The FFC connectors are Hanxia HX0.5 parts: LCSC C5691130 with 5 pins and LCSC C5691131 with 6 pins. The footprint of J4 has the geometry of the Molex PicoBlade 53048-0210.

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|
| Link, FFC (J1, J2, J12, J13) | 3V3 | GND | SCL | SDA | INT | |
| Link, hole rows (J7, J8, J10, J11) | INT | 3V3 | GND | SDA | SCL | |
| Touchpad (J3, J17) | RDY | NRST | GND | 3V3 | SCL | SDA |
| AUX (J9) | AUX1 | AUX2 | AUX3 | AUX4 | GND | 3V3 |
| Battery (J4) | GND | VBAT | | | | |
| Charge (J18) | +5 V | GND | DET | | | |

The INT pin is INT_L on the connectors of the left side and INT_R on the connectors of the right side.

On the uncut board, tracks on the bridges connect the hub to the wings. No cable is necessary. On the cut board, connect each wing to the hub with 5 wires between the hole rows or with an FFC. Connect pin 1 to pin 1. The pin order of the hole rows is not the pin order of the FFC connectors. The connectors J12 and J13 at the outer edges also serve a later split variant that can tent.

## AUX header

The AUX header J9 serves the fingerprint sensor on the Legion Go and the mouse keys on the T14.

| Hole | Net | XIAO pin | T14 mouse keys | Legion Go fingerprint sensor |
|---|---|---|---|---|
| 1 | AUX1 | D6 | Key 1 | WAKE |
| 2 | AUX2 | D5 | Key 2 | RST |
| 3 | AUX3 | D4 | Key 3 | Sensor TX (hub RX) |
| 4 | AUX4 | D1 | Not used | Sensor RX (hub TX) |
| 5 | GND | GND | GND | GND |
| 6 | 3V3 | 3V3 | Not used | VIN |

The holes have the same order as the connector of the sensor. The labels on the back of the board show the XIAO pins: D6, D5, D4, D1, GND, 3V3.

## Mouse key board

The mouse key board is a separate KiCad project in `mousekeys-pcb/`. It uses the libraries of `loquat-pcb/`. On the T14 Gen 1, the TrackPoint button strip is part of the keyboard. The mouse key board takes its place.

- The board is 63 × 11 mm. The space for it in the T14 is at most 99.7 × 17 mm.
- It has two holes for M2 screws at each end, 6 mm apart.
- It has 3 Alps SKQG buttons with stem, the same part as the soft off button SW46. The keys are 21 mm apart. From left to right they are key 1 (SW1), key 3 (SW3) and key 2 (SW2).
- It has one row of 4 holes between SW1 and SW3: key 1, key 2, key 3, GND.
- It has no chip. Each key connects one XIAO pin to GND through the AUX header.

The script `mousekeys-pcb/scripts/build_board.py` made the first version of the board. The board now has changes that the script does not have: the positions of SW2 and SW3 are exchanged, and all tracks are on the front. Do not run the script on the current board. It removes these changes.

## Fingerprint sensor

The sensor for the Legion Go build is the [Waveshare UART Fingerprint Sensor (D)](https://www.waveshare.com/product/uart-fingerprint-sensor-d.htm), SKU 20903.

- Connector order, seen from the back with the connector at the bottom, from left to right: WAKE, RST, TX, RX, GND, VIN. The names TX and RX are from the side of the sensor.
- Supply: 2.7 V to 3.3 V. The current is less than 50 mA when the sensor works and less than 16 µA when it sleeps.
- RST high turns the sensor on. RST low puts it to sleep. WAKE goes high when a finger touches the sleeping sensor.
- Interface: UART at 19200 bps. The command set is the same as for the Waveshare model C.
- Size: the rim is 19.2 mm in diameter and the window is 14.2 mm. The sensor is 3.2 mm thick without the rear connector.

## Power

The battery connects to J4. The charger on the XIAO charges the battery when 5 V is present on the USB port or on J18. The holes of J18 are for an external 5 V supply, for example magnetic pogo pins. D1 stops current from the USB port to J18.

Hole 3 of J18 is the detect contact. R7 connects it to GND through 5.1 kΩ. A charger can use this resistor to find the keyboard and to turn on 5 V only when the keyboard is connected. The detect contact does not connect to the XIAO. A supply that is always on needs only holes 1 and 2.

The board has no hardware power switch. A switch in the battery line also stops the charge. The button SW46 puts the keyboard into soft off and wakes it. Soft off is a ZMK state in which the controller is in System OFF.

The gap between each wing and the hub stays open. A battery of 10 × 31 mm goes there.

The 3V3 line has no load switch, because the estimated current in soft off is low. The total is approximately 7 µA on the T14 build and at most 23 µA on the Legion Go build. For each 100 mAh of battery, 7 µA is approximately 1.6 years and 23 µA is approximately 6 months.

| Part | Current in soft off | Source |
|---|---|---|
| XIAO in System OFF, at the battery pads | approximately 2.5 µA | Two user measurements on the Seeed forum, 3.6 V, flash in deep power-down |
| 2 × PCAL6524 | 4 µA typical, 10 µA maximum | NXP datasheet, Table 64, idle bus, no key held |
| TPS43 in Suspend | 0.4 µA typical, 1.2 µA maximum | Azoteq IQS5xx-B000 datasheet, section 10.2.3 |
| Fingerprint sensor with RST low (Legion Go only) | less than 16 µA | Waveshare wiki |

These numbers are estimates and apply only if the firmware prepares the parts for soft off. The [firmware page](firmware.md) lists the steps.

## Key layout

The key positions come from `ergogen/config.yaml`.

- The pitch of the keys is 16.8 mm. The keycaps are 16 × 16 mm.
- Each wing is rotated by 42 degrees.
- The pinky columns are 13.4 mm below the ring column.
- The three thumb keys are in one row. The row starts below the index column and goes to the center of the board.
- The Ergogen layout has 40 keys. The schematic and the board have all 42 switches.

## Board data

- Layers: 2 copper layers, 1.2 mm thick.
- Size of the uncut board: 231.8 × 129.1 mm.
- Tracks: 0.2 mm minimum width and 0.16 mm clearance.
- Vias: 0.6 mm pad and 0.3 mm hole.
- Ground: one GND zone on the back and five GND zones on the front (hub, two wings, two removable keys). Vias and the plated GND holes of the switches connect the front zones to the back zone. The front zones do not cross the break lines, so there is no front GND copper at a cut edge.
- Switch holes: each PG1316S has two drilled locating holes without plating, 1.05 mm and 1.25 mm.
- Antenna: the rule area `XIAO antenna` keeps both layers free of copper below the antenna of the XIAO.
- Solder paste: only on the front. The openings for the 0.5 mm pitch pads of the FFC connectors are 0.25 mm wide, and the pads are 0.35 mm wide.
- Colors: yellow solder mask and white silkscreen.

The script `loquat-pcb/scripts/build_outline.py` makes the board outline. The scripts in `logo/scripts/` make the pattern on the back and the label and the fruits on the front. Each folder has a README.
