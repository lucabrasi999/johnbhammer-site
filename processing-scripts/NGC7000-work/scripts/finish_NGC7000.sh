#!/bin/bash
# usage: finish_NGC7000.sh NAME [extra options]   (run where Python has numpy, scipy, astropy)
W=$HOME/mnt/NGC7000-work; n=$1; shift
python3 $W/scripts/emission_nebula_finish.py --root $W --siril-root /Users/USER/NGC7000-work \
  --ha gx/Ha_dn.fits --sii gx/SII_dn.fits --oiii gx/OIII_all_dn.fits --stars proc/${STARS:-stars}.fit \
  --sky-ha 0.0011016 --sky-sii 0.0014765 --sky-oiii 0.0027353 --name $n "$@" | tail -2
