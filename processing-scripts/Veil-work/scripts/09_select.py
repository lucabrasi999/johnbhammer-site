# Build one folder of links per stack, leaving out cloudy / soft frames
import os
W='/Users/USER/Veil-work'
# per-night frame numbers (within the night) that are cloud / dawn / failed
cloud={('aug',1):[51,52,53,54,55,127],('aug',2):[43,44,45,46,94,123],
       ('oct',1):[15,36,45,97,98,99,100],('oct',2):[7,8,13,14,15,16,18,19,39]}
ha_soft=range(1,19)   # 22 Aug 21:55-22:52: red channel out of focus
count={('aug',1):127,('aug',2):123,('oct',1):100,('oct',2):102}
offset={'Ha':0,'SII':250,'OIII_Aug':452,'OIII_Oct':702}
def frames(band):
    m='aug' if band in ('Ha','OIII_Aug') else 'oct'
    i=offset[band]
    for night in (1,2):
        for k in range(1,count[(m,night)]+1):
            i+=1
            if k in cloud[(m,night)] or (band=='Ha' and night==1 and k in ha_soft): continue
            yield i
sets={'Ha':list(frames('Ha')),'SII':list(frames('SII')),'OIII_Aug':list(frames('OIII_Aug')),'OIII_Oct':list(frames('OIII_Oct'))}
sets['OIII_all']=sets['OIII_Aug']+sets['OIII_Oct']
for name,idx in sets.items():
    d=f'{W}/all/sel_{name}'; os.makedirs(d,exist_ok=True)
    n=0; missing=[]
    for i in idx:
        src=f'{W}/all/r_ALL_{i:05d}.fit'
        if not os.path.exists(src): missing.append(i); continue
        n+=1; dst=f'{d}/{name}_{n:05d}.fit'
        if not os.path.lexists(dst): os.symlink(src,dst)
    print(name,n,'frames',round(n*180/3600,2),'h  (not aligned:',missing,')')
