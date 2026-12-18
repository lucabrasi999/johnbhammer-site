#!/bin/bash
# Symlink raw frames into short work folders (originals are only read)
SRC="$HOME/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7000 - 2025"
IN="$HOME/NGC7000-work/input"
lk(){ d="$IN/$1"; mkdir -p "$d"; shift; for f in "$@"; do [ -e "$f" ] && ln -sf "$f" "$d/"; done; }
for pair in "ha:Ha - OIII" "sii:OIII - SIII" "uv:UV Filter"; do
  k=${pair%%:*}; s=${pair#*:}
  lk $k/biases "$SRC/$s/Biases"/*.fit
  lk $k/darks  "$SRC/$s/Darks"/*.fit
  lk $k/flats  "$SRC/$s/Flats"/*.fit
  lk $k/lights "$SRC/$s/Lights"/*.fit
done
for d in "$IN"/*/*; do echo "$(ls "$d" | wc -l) $d"; done
