"""Contact sheet of all images in archives: sheet.py OUT.png FILE..."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gunlz import images
from PIL import Image,ImageDraw
W=1500
def sheet(files,out,maxh=2400):
    im=Image.new('RGB',(W,maxh),(70,0,70));dr=ImageDraw.Draw(im);x=y=rh=0;n=0
    for f in files:
        d=open(f,'rb').read()
        for path,s,a in images(d):
            n+=1;h,w=a.shape[:2]
            if w>W:continue
            if x+w>W:x=0;y+=rh+12;rh=0
            if y+h+10>maxh:continue
            dr.text((x,y),'.'.join(map(str,path)),fill=(255,255,0));im.paste(Image.fromarray(a),(x,y+10));x+=max(w,34)+4;rh=max(rh,h)
    im.crop((0,0,W,min(maxh,y+rh+12))).save(out);print(out,n,'images, height',y+rh)
sheet(sys.argv[2:],sys.argv[1])
