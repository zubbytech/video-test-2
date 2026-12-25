"""Turns evidence photos into the brand's two colours. Needs the originals in image-search/."""
from PIL import Image, ImageOps, ImageFilter
import numpy as np, os
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../../../image-search/'; O=B+'/../edit/assets/photos/'
I=np.array([16,17,19.]);C=np.array([242,233,208.])
def duo(im,name,inv=False,lo=1,hi=1,g=1,size=None):
    if size: im=im.resize(size,Image.LANCZOS)
    a=ImageOps.autocontrast(im.convert('L'),cutoff=(lo,hi)); a=np.asarray(a,float)/255
    if inv:a=1-a
    a=a**g; Image.fromarray((I+(C-I)*a[...,None]).astype('uint8')).save(O+name+'.jpg',quality=92); print(name,a.shape)
duo(Image.open(R+'d-b-cooper-fbi-composite-sketch-public-d-1.jpg'),'cooper-sketch',size=(758,1144))
duo(Image.open(R+'fbi-d-b-cooper-evidence-black-clip-on-ti-2.jpg').convert('RGB'),'cooper-tie',size=(1200,676),g=1.5)
c=Image.open(R+'fbi-d-b-cooper-evidence-black-clip-on-ti-3.jpg').convert('RGB'); duo(c.crop((251,2,498,237)),'cooper-cash',size=(988,940),g=1.2)
s=Image.open(R+'somerton-man-code-rubaiyat-back-cover-ha-2.webp').convert('L'); print(s.size); duo(s,'somerton-code',inv=True,lo=6,hi=6,g=1.6)
z=Image.open(R+'zodiac-killer-340-cipher-wikimedia-commo-2.jpg').convert('RGB'); a=np.asarray(z).astype(int); m=(a[...,1]>90); ys=np.where(m.mean(1)>.2)[0]; xs=np.where(m.mean(0)>.5)[0]; print(xs[0],xs[-1],ys[0],ys[-1])
duo(z.crop((xs[0]+4,ys[0]+4,xs[-1]-4,ys[-1]-4)),'zodiac-340',size=None,g=1.3)
