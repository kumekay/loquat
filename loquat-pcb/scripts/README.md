# Board outline

The script `build_outline.py` draws the outline (the Edge.Cuts layer) of the main board. It reads the positions of the footprints from the board. It does not move footprints.

| File | Content |
|---|---|
| `build_outline.py` | Makes the outline and writes it to the board |
| `geom.py` | The key layout and the shape of the first board draft |
| `keepin.py` | The areas of each footprint that must stay on the board |

## Run the script

You need KiCad 10 with its Python module `pcbnew`, numpy and matplotlib. The module `pcbnew` works only with the system Python, `/usr/bin/python3`.

1. Close the board in KiCad. If KiCad saves the board later, it overwrites the new outline.
2. In the folder `loquat-pcb`, run the script:

   ```sh
   /usr/bin/python3 scripts/build_outline.py loquat-pcb.kicad_pcb
   ```

3. Read the report that the script prints. It shows the size of the Legion Go board and the parts that are partly off the board.
4. Run DRC in KiCad.

The script replaces all Edge.Cuts shapes that are not in a footprint. To write to a different file, give the file name as the second argument. The messages `swig/python detected a memory leak` come from `pcbnew` and do not mean that something failed.

## What the script does

1. It starts from the hub and the wings of the first board draft. Next to each hub corner, the wing edge is 0.5 mm lower, so it runs straight into the break slot.
2. It adds the areas that must stay on the board: the pads with 0.5 mm, the courtyards, the switch bodies, and each keycap with `KEY_MARGIN` around it. A key that would pass the Legion Go limit gets a smaller margin.
3. It fills the inside corners with `R_IN`. Near the touchpad it uses `R_IN_TP` and keeps `TP_GAP` free around the touchpad.
4. It rounds each outside corner with the largest radius that does not cut into a part.
5. It smooths the edge line. No point moves into a part, into the touchpad gap or past the Legion Go limit.
6. It makes the outer edge of the outer column straight, `KEY_MARGIN` from the keycaps. Where this edge passes the limit, the limit cuts it.
7. It copies the left half to the right half, so the outline is symmetric.
8. It cuts the break slots with their bridges, and the cut-out at the V tip for the touchpad cable.

The settings are at the top of `build_outline.py`. `LIMIT_W` is 206.8 mm: the Legion Go limit is 207 mm, and 0.2 mm is for the tolerance of the outline cut.

`pcbnew.SaveBoard` rewrites the file `loquat-pcb.kicad_pro` and removes its ERC section. The script keeps a copy of the file and writes it back after the save.
