"""Builds release/Gunvari English Patcher.exe with the C# compiler that comes with Windows; patch, logo and icon are built in."""
import os,subprocess
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));H=R+'/tools/patcher/';B=R+'/build/patcher/';os.makedirs(B,exist_ok=True)
D=np.array((0,4,29));g=np.asarray(Image.open(R+'/patch/logos/sense_makes_none_dark.png').convert('RGB').resize((480,480),Image.LANCZOS)).astype(float)
r=np.linspace(-1,1,480);q=np.hypot(*np.meshgrid(r,r));m=np.clip((1-q)/.1,0,1)[...,None]
Image.fromarray((g*m+D*(1-m)).astype(np.uint8)).save(B+'logo.png')
a=np.clip((.86-q)/.02,0,1)*255;Image.fromarray(np.dstack([g,a]).astype(np.uint8)).crop((32,32,448,448)).save(B+'icon.ico',sizes=[(z,z)for z in(16,24,32,48,64,128,256)])
w=lambda p:p.replace('/','\\')
subprocess.run([r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe','/nologo','/target:winexe','/platform:anycpu','/optimize+','/main:Program','/win32icon:'+w(B+'icon.ico'),'/out:'+w(R+'/release/Gunvari English Patcher.exe'),
 '/resource:'+w(R+'/release/Point Blank Collection + Time Crisis (English).xdelta')+',patch','/resource:'+w(B+'logo.png')+',logo','/resource:'+w(B+'icon.ico')+',icon','/r:System.Windows.Forms.dll','/r:System.Drawing.dll',w(H+'Patcher.cs')],check=True)
