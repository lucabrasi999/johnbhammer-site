# Writes the Siril script that stretches the starless bands, mixes SHO and HOO and adds the UV/IR stars
import numpy as np, sys, os
from astropy.io import fits
ROOT=os.path.expanduser('~/mnt/Veil-work'); W='/Users/USER/Veil-work'
src=sys.argv[1]   # 'dn' = denoised, 'raw' = not denoised
M=0.14; STAR=0.75
files={b:(f'../gx/{b}_dn.fits' if src=='dn' else f'{b}_starless.fit') for b in ['Ha','SII','OIII_all']}
lines=['requires 1.4.0','set32bits','setext fit',f'cd {W}/proc']
for b,short,gain in (('Ha','nHa',0.27),('SII','nSII',0.25),('OIII_all','nOIII',0.27)):
    d=fits.getdata(os.path.normpath(f'{ROOT}/proc/{files[b]}')).astype(float)
    if d.max()>2: d/=65535
    bg=np.median(d); hi=np.percentile(d,99.5)
    k=gain/(hi-bg)
    print(b,'bg %.6f p99.5 %.6f scale %.1f'%(bg,hi,k))
    lines+= [f'load {files[b]}', 'save in_'+short,
             f'pm "min(max(($in_{short}$ - {bg:.7f}) * {k:.3f} + 0.04, 0), 1)"', f'mtf 0.012 {M} 1', f'save {short}']
# SHO: R=SII G=Ha B=OIII
lines+=['pm "0.85 * $nHa$ + 0.15 * $nOIII$"','save shoG','rgbcomp nSII shoG nOIII -out=sho_starless','load sho_starless','rmgreen 0','satu 0.35 1','save sho_starless']
# HOO: R=Ha G,B=OIII (a little Ha in green keeps the reds warm)
lines+=['pm "0.85 * $nOIII$ + 0.15 * $nHa$"','save hooG','rgbcomp nHa hooG nOIII -out=hoo_starless','load hoo_starless','satu 0.45 1','save hoo_starless']
# add stars (screen blend)
lines+=['split sr sg sb','load stars','split stR stG stB']
for name in ['sho','hoo']:
    lines+=[f'load {name}_starless',f'split {name}R {name}G {name}B']
    for c in 'RGB':
        lines+=[f'pm "1 - (1 - ${name}{c}$) * (1 - {STAR} * $st{c}$)"',f'save {name}f{c}']
    lines+=[f'rgbcomp {name}fR {name}fG {name}fB -out={name}_final',f'load {name}_final','mirrorx',f'save ../results/Veil_{name.upper()}_final',
            f'savetif ../results/Veil_{name.upper()}_final',f'savejpg ../results/Veil_{name.upper()}_final 95',
            f'load {name}_starless','mirrorx',f'save ../results/Veil_{name.upper()}_starless',f'savetif ../results/Veil_{name.upper()}_starless',f'savejpg ../results/Veil_{name.upper()}_starless 95']
lines+=['close']
lines=[l for l in lines if l!='split sr sg sb']
open(f'{ROOT}/scripts/16_combine.ssf','w').write('\n'.join(lines)+'\n')
