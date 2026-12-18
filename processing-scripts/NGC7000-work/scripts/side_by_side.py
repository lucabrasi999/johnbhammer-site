import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
O='/sessions'
import os
src=os.path.expanduser('~/mnt/OneDrive-Personal/Astrophotography/NGC 7000 - 2025/August 16 Result.png')
new, out = sys.argv[1], sys.argv[2]
a=Image.open(src).convert('RGB').resize((1200,1200),Image.LANCZOS)
b=Image.open(new).convert('RGB').resize((1200,1200),Image.LANCZOS)
M=Image.new('RGB',(2412,1260),(0,0,0)); M.paste(a,(0,60)); M.paste(b,(1212,60))
d=ImageDraw.Draw(M)
try: f=ImageFont.truetype('DejaVuSans.ttf',34)
except Exception: f=ImageFont.load_default()
d.text((12,12),'Your August 16 result',fill=(255,255,255),font=f)
d.text((1224,12),'Today, your color mapping',fill=(255,255,255),font=f)
M.save(out,quality=91)
