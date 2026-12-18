import cv2, numpy as np, sys
names=sys.argv[2:]; outp=sys.argv[1]; TW=int(__import__('os').environ.get('TW','1100'))
tiles=[]
for n in names:
    lab,p=n.split('=',1)
    im=cv2.imread(p); h,w=im.shape[:2]; im=cv2.resize(im,(TW,int(h*TW/w)),interpolation=cv2.INTER_AREA)
    cv2.putText(im,lab,(14,38),cv2.FONT_HERSHEY_SIMPLEX,1.1,(255,255,255),3,cv2.LINE_AA)
    tiles.append(im)
rows=[np.hstack(tiles[i:i+2]) for i in range(0,len(tiles),2)]
if len(tiles)%2: rows[-1]=np.hstack([tiles[-1],np.zeros_like(tiles[-1])])
cv2.imwrite(outp,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
