#!/bin/bash
W=$HOME/NGC7000-work; G=/Applications/GraXpert.app/Contents/MacOS/GraXpert
for b in Ha SII OIII_all; do
  "$G" -cli -cmd denoising -strength 0.7 -gpu false -output $W/gx/${b}_dn $W/proc/${b}_starless.fit > $W/logs/dn_$b.log 2>&1; echo $b $?
done
