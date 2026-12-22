from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import sys
w,h=map(int,sys.argv[1].split('x'))
im=Image.new("RGB",(w,h),"black")
x,y=w//2,h//2
draw=ImageDraw.Draw(im,'RGBA')
draw.rounded_rectangle((x-165,y-193,x+165,y+193),20,fill=(28,30,33,234),outline=(255,255,255,45))
mask=Image.new('L',(90,90)); ImageDraw.Draw(mask).ellipse((0,0,89,89),fill=255)
im.paste(ImageOps.fit(Image.open(Path.home()/'.face'),(90,90)),(x-45,y-164),mask)
for dy,t,s in [(-47,'@NOME@',24),(152,'Digite a senha e pressione Enter',15)]:
 draw.text((x,y+dy),t,font=ImageFont.truetype('DejaVuSans.ttf',s),anchor='mm',fill='white')
im.save(sys.argv[2])
