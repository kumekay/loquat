#!/bin/sh
# Draw the logo and the pattern, and fit the pattern to the main board.
# Usage: sh update.sh
set -eu
cd "$(dirname "$0")"
pcb=../../loquat-pcb
mkdir -p build

uv run -q loquat.py ..
/usr/bin/python3 read_board.py "$pcb/loquat-pcb.kicad_pcb" build/board.json
uv run -q fit_pattern.py build
/usr/bin/python3 make_footprint.py build/pattern.json "$pcb/loquat.pretty"
for name in preview preview-green-leaves; do
    rsvg-convert -w 1800 --background-color=white "build/$name.svg" \
        -o "build/$name.png"
    magick "build/$name.png" -colors 48 "png8:../pattern-$name.png"
done
