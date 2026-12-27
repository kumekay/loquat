# Key map

This page shows which switch and which expander pin belongs to each key. The firmware needs this table for its key order.

Each wing has 21 keys and one PCAL6524 expander. U2 is the expander of the left wing. U3 is the expander of the right wing. Each key connects one expander pin to GND.

The key nets of a wing have the names K01 to K21. They connect to the expander pins P0_0 to P2_4 in this order: K01 to K08 are P0_0 to P0_7, K09 to K16 are P1_0 to P1_7, and K17 to K21 are P2_0 to P2_4. The pins P2_5 to P2_7 are not used and connect to 3V3.

## Key names

A wing has six columns of three keys and three thumb keys.

- The columns, from the outer edge to the center of the board, are: outer pinky, pinky, ring, middle, index, inner.
- The rows are: top, home, bottom. The top row is the row farthest from the thumb keys.
- The thumb keys are: outer, middle, inner. The inner thumb key is the key nearest to the center line of the board.

## Table

| Key | Left switch | Left net | U2 pin | Right switch | Right net | U3 pin |
|---|---|---|---|---|---|---|
| Outer pinky, top | SW3 | K03 | P0_2 | SW42 | K21 | P2_4 |
| Outer pinky, home | SW2 | K02 | P0_1 | SW41 | K20 | P2_3 |
| Outer pinky, bottom | SW1 | K01 | P0_0 | SW40 | K19 | P2_2 |
| Pinky, top | SW6 | K06 | P0_5 | SW37 | K16 | P1_7 |
| Pinky, home | SW5 | K05 | P0_4 | SW38 | K17 | P2_0 |
| Pinky, bottom | SW4 | K04 | P0_3 | SW39 | K18 | P2_1 |
| Ring, top | SW9 | K09 | P1_0 | SW32 | K11 | P1_2 |
| Ring, home | SW8 | K08 | P0_7 | SW35 | K14 | P1_5 |
| Ring, bottom | SW7 | K07 | P0_6 | SW36 | K15 | P1_6 |
| Middle, top | SW12 | K12 | P1_3 | SW31 | K10 | P1_1 |
| Middle, home | SW11 | K11 | P1_2 | SW33 | K12 | P1_3 |
| Middle, bottom | SW10 | K10 | P1_1 | SW34 | K13 | P1_4 |
| Index, top | SW15 | K15 | P1_6 | SW28 | K07 | P0_6 |
| Index, home | SW14 | K14 | P1_5 | SW29 | K08 | P0_7 |
| Index, bottom | SW13 | K13 | P1_4 | SW30 | K09 | P1_0 |
| Inner, top | SW18 | K18 | P2_1 | SW25 | K04 | P0_3 |
| Inner, home | SW17 | K17 | P2_0 | SW26 | K05 | P0_4 |
| Inner, bottom | SW16 | K16 | P1_7 | SW27 | K06 | P0_5 |
| Thumb, outer | SW19 | K19 | P2_2 | SW24 | K03 | P0_2 |
| Thumb, middle | SW20 | K20 | P2_3 | SW23 | K02 | P0_1 |
| Thumb, inner | SW21 | K21 | P2_4 | SW22 | K01 | P0_0 |

## Notes

The key positions of the right wing are the mirror image of the left wing. The nets are not. The two wings use the same schematic sheet, and the expander is not mirrored. The net order of the right wing follows the tracks, so all key tracks stay on the front layer.

The Legion Go build does not have the bottom key of the outer pinky column. These keys are SW1 (left, K01) and SW40 (right, K19).

The board file `loquat-pcb/loquat-pcb.kicad_pcb` is the source of this table. If you move or swap switches on the board, update this table.
