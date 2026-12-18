import cv2, numpy as np
OUT="/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/"
fs=['out6/NGC7822_%s_lift.png'%n for n in 'ABCD']
ims=[cv2.imread(f) for f in fs]
def crop(im,x,y,w=700,h=500): return im[y:y+h,x:x+w].copy()
rows=[]
for (x,y) in [(2300,150),(4450,2900)]:
    tiles=[]
    for i,im in enumerate(ims):
        t=crop(im,x,y); cv2.putText(t,'lift%d'%(i+1),(10,32),cv2.FONT_HERSHEY_SIMPLEX,1.0,(255,255,255),2,cv2.LINE_AA); tiles.append(t)
    rows.append(np.hstack(tiles))
cv2.imwrite(OUT+'lift_crops100.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
# lift4 full at 1100 wide
im=ims[3]; h,w=im.shape[:2]; cv2.imwrite(OUT+'lift4_full.jpg',cv2.resize(im,(1500,int(h*1500/w)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
# corner stats of each: mean RGB in four 300x300 corners and centre bubble
for i,im in enumerate(ims):
    h,w=im.shape[:2]
    cs={'TL':im[40:340,40:340],'TR':im[40:340,w-340:w-40],'BL':im[h-340:h-40,40:340],'BR':im[h-340:h-40,w-340:w-40]}
    print('lift%d'%(i+1),{k:[int(v) for v in np.median(c.reshape(-1,3),axis=0)[::-1]] for k,c in cs.items()})
