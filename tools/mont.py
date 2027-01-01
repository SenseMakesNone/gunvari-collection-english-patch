"""Contact sheet of emulator screenshots: mont.py OUT.png NAME..."""
import sys
from PIL import Image,ImageDraw
I=[(n,Image.open(f'build/shots/{n}.png').convert('RGB').resize((512,384))) for n in sys.argv[2:]]
o=Image.new('RGB',(3*516,398*((len(I)+2)//3)));d=ImageDraw.Draw(o)
for k,(n,i) in enumerate(I):o.paste(i,(k%3*516,k//3*398+12));d.text((k%3*516,k//3*398),n,fill=(255,255,0))
o.save(sys.argv[1])
