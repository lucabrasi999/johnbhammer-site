#!/bin/bash
# Symlink raw frames into per-night folders (originals are only read)
SRC="$HOME/Library/CloudStorage/OneDrive-Personal/Astrophotography/Veil Nebula 2025"
IN="$HOME/Veil-work/input"
lk(){ d="$IN/$1"; mkdir -p "$d"; shift; for f in "$@"; do [ -e "$f" ] && ln -sf "$f" "$d/"; done; }
# October (SII-OIII), two nights
lk oct/biases "$SRC/October 6/Biases"/*.fit
lk oct/darks  "$SRC/October 6/Darks"/*.fit
lk oct/flats  "$SRC/October 6/Flats"/Flat_8.3ms_*.fit
lk oct/n1 "$SRC/October 6/Lights"/*_20251004-*.fit "$SRC/October 6/Lights"/*_20251005-0*.fit
lk oct/n2 "$SRC/October 6/Lights"/*_20251005-2*.fit "$SRC/October 6/Lights"/*_20251006-*.fit
# August (Ha-OIII), two nights
lk aug/biases "$SRC/August 31/Biases"/*.fit
lk aug/darks  "$SRC/August 31/Darks"/*.fit
lk aug/flats_n1 "$SRC/August 31/Flats"/*_20250822-*.fit
lk aug/flats_n2 "$SRC/August 31/Flats"/*_20250830-*.fit
lk aug/n1 "$SRC/August 31/Lights"/*_20250822-*.fit "$SRC/August 31/Lights"/*_20250823-*.fit
lk aug/n2 "$SRC/August 31/Lights"/*_20250830-*.fit "$SRC/August 31/Lights"/*_20250831-*.fit
# UV/IR
lk uvir/biases "$SRC/UVIR/Biases"/*.fit
lk uvir/darks  "$SRC/UVIR/Darks"/*.fit
lk uvir/flats  "$SRC/UVIR/Flats"/*_20250830-*.fit
lk uvir/lights "$SRC/UVIR/Lights"/*.fit
for d in "$IN"/*/*; do echo "$(ls "$d" | wc -l) $d"; done
