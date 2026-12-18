# Loquat

Keyboard for the Lenovo Legion Go (`loquat-legiongo`): a 207×130 mm board with tight-pitch PG1316S-style keys and an Azoteq TPS43 touchpad, designed with [Ergogen](https://ergogen.xyz).

## Layout / outlines

The Ergogen config lives in [`ergogen/config.yaml`](ergogen/config.yaml). To regenerate the outputs (points, outlines as SVG/DXF/PDF):

```sh
cd ergogen
npx --yes ergogen@latest ./config.yaml -o output --clean --debug
```

Requires Node.js; `npx` downloads the Ergogen CLI on first run. Results land in `ergogen/output/` — `output/outlines/preview.svg` is the quickest way to eyeball the result.

> `--clean` is not optional here. Without it, Ergogen re-ingests the `*.yaml` it previously wrote into `output/` and lets it override your edits to `config.yaml`, so changes silently appear to do nothing. `--debug` also dumps `output/points/points.yaml`, handy for checking a key's coordinates or whether it was skipped.

## License and credits

The license of this repository is CC BY-SA 4.0. The text of the license is in [`LICENSE`](LICENSE).

The footprint `loquat-pcb/loquat.pretty/XIAO-nRF52840-SMD.kicad_mod` comes from the [OPL KiCad Library](https://github.com/Seeed-Studio/OPL_Kicad_Library) of Seeed Studio, commit `b0035c5`. The file is an unchanged copy. Its license is also CC BY-SA 4.0.

The footprint `loquat-pcb/loquat.pretty/PG1316S.kicad_mod` is based on the PG1316S footprint by mikeholscher from [zmk-config-mikefive](https://github.com/mikeholscher/zmk-config-mikefive), commit `1d734b3`. This repository adds plated holes in the pads, as the notes in that repository suggest. The 3D model `loquat-pcb/loquat.pretty/3d/PG1316S.step` comes from the same repository.
