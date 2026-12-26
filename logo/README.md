# Logo and pattern

The logo is a loquat that is cut in half. The pattern shows whole loquats and leaves, and it fills the back of the main board.

| File | Content |
|---|---|
| `logo.svg` | The logo, 10 × 15 mm |
| `pattern-dense.svg` | One tile of the pattern, 42 × 42 mm. The tiles repeat without seams. |
| `pattern-preview.png` | The back of the board with the pattern |
| `pattern-preview-green-leaves.png` | The same view with leaf-shaped openings in the ground plane |
| `front-preview.png` | The front of the board with the label and the fruits. The keycaps are gray. |
| `scripts/` | The scripts that make these files |

The footprint `loquat-pcb/loquat.pretty/loquat-pattern-back.kicad_mod` contains the pattern for the full board. It keeps a clear distance to the edges, the holes and the labels.

The front has two footprints:

- `loquat-label-front` contains the name LOQUAT and the link `kumekay.com/loquat`. The text is in the center of the free area of the left wing, between the holes H2 and H3. It is parallel to the keys of the wing.
- `loquat-fruits-front` contains small loquats in outline. They are only where the keycaps do not cover the board. They keep a clear distance to the edges, the parts and the labels.

Both footprints are on the board and locked. The label is at X 77.41 mm, Y 111.50 mm, angle -42. The fruits are at X 150.30 mm, Y 99.42 mm, angle 0. If you fit the fruits again, set them to X 150 mm, Y 100 mm. The constants at the top of `scripts/make_label.py` and `scripts/fit_fruits.py` set the size and the position of the text and the fruits.

## Add the pattern to the board

Route the board first. The footprint has more than 2,000 shapes, and they can slow the editor.

1. In the PCB editor, add the footprint `loquat:loquat-pattern-back`.
2. In the properties of the footprint, set X to 150 mm, Y to 100 mm and the angle to 0.
3. Lock the footprint.

Do not flip the footprint to the back. Its shapes are already on the back silkscreen.

## Update the pattern

If you move holes, labels, parts or edges, fit the pattern and the fruits to the board again. You need KiCad 10, [uv](https://docs.astral.sh/uv/), `rsvg-convert` and ImageMagick.

1. Save the board in KiCad.
2. In the root folder of this repository, run the script:

   ```sh
   sh logo/scripts/update.sh
   ```

3. In KiCad, update the footprints on the board from the library. If you changed the label, run the script again, because the fruits keep a distance to the label on the board.

The script reads the board file but does not change it. The constants at the top of `scripts/loquat.py` set the size and the arrangement of the pattern.

## Colors

The board is yellow with white silkscreen, and the back has a full ground plane. The yellow is bright over copper. Without copper, it looks olive.

Open question: do the leaves become green? Leaf-shaped openings in the ground plane show the olive color. Before routing, about 60% of the copper stays. If you make the openings, keep the copper solid around the XIAO and its antenna. The scripts show the openings only in the preview. The function `pattern()` in `scripts/loquat.py` returns the shapes of the leaves.
