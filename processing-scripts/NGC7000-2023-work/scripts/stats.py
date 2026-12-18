import re
conv=dict()
for l in open('process/light_conversion.txt'):
    m=re.findall(r'IMG_(\d+)\.CR2.*?light_(\d+)',l)
    if m: conv[int(m[0][1])]=m[0][0]
I=[];R=[]
for l in open('process/pp_light_.seq'):
    p=l.split()
    if p and p[0]=='I': I.append(int(p[1]))
    if p and p[0]=='R1': R.append(p[1:])
for i,r in zip(I,R):
    fwhm,wf,rnd,q,bg,n=r[:6]; H=r[7:16]
    print(i,conv.get(i,'?'),f"fw {float(fwhm):.2f} rnd {float(rnd):.2f} bg {float(bg)*1000:.2f} n {n} dx {float(H[2]):.0f} dy {float(H[5]):.0f} a11 {float(H[0]):.3f}")
