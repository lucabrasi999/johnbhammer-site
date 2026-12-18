import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
n=sys.argv[1]
im=Image.open(f'results/{n}_final.jpg').convert('RGB')
W,H=im.size
s=im.copy(); s.thumbnail((1500,1500),Image.LANCZOS); s.save(f'previews/{n}_preview.jpg',quality=90)
# full-resolution crops: wall, faint edge, bright star, corner
def c(x,y): return im.crop((int(x*W)-350,int(y*H)-350,int(x*W)+350,int(y*H)+350))
M=Image.new('RGB',(1400,1400))
for i,(x,y) in enumerate([(0.34,0.62),(0.16,0.40),(0.86,0.12),(0.62,0.42)]):
    M.paste(c(x,y),((i%2)*700,(i//2)*700))
M.save(f'previews/{n}_crops.jpg',quality=90)
