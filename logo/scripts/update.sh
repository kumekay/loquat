#!/bin/sh
# Draw the logo and the pattern, fit the pattern to the main board, and make
# the label and the fruits for the front.
# Usage: sh update.sh
set -eu
cd "$(dirname "$0")"
pcb=../../loquat-pcb
mkdir -p build

uv run -q loquat.py ..
/usr/bin/python3 read_board.py "$pcb/loquat-pcb.kicad_pcb" build/board.json
uv run -q fit_pattern.py build
/usr/bin/python3 make_footprint.py build/pattern.json "$pcb/loquat.pretty"
/usr/bin/python3 make_label.py "$pcb/loquat.pretty"
/usr/bin/python3 read_front.py "$pcb/loquat-pcb.kicad_pcb" build/front.json
uv run -q fit_fruits.py build
/usr/bin/python3 make_footprint.py build/fruits.json "$pcb/loquat.pretty" FRONT
for name in preview preview-green-leaves front-preview; do
    rsvg-convert -w 1800 --background-color=white "build/$name.svg" \
        -o "build/$name.png"
    case $name in
        front-*) out=../$name.png ;;
        *) out=../pattern-$name.png ;;
    esac
    magick "build/$name.png" -colors 48 "png8:$out"
done
