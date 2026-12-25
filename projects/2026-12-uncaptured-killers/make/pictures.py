"""Puts every drawing and photo into the brand's two colours. Photos need the originals in image-search/."""
from PIL import Image, ImageOps, ImageFilter
import numpy as np, os, glob, shutil
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../../../image-search/'; A=B+'/../edit/assets/'
I=np.array([16,17,19.]);C=np.array([242,233,208.])
def go(src,out,box=None,W=1920,H=1080,g=1.,cut=.5,grain=0,black=0):
    im=Image.open(src).convert('RGB'); w,h=im.size
    if box: im=im.crop(tuple(int(b*(w if i%2==0 else h)) for i,b in enumerate(box)))
    im=ImageOps.autocontrast(im.convert('L'),cutoff=cut); im=ImageOps.fit(im,(W,H),Image.LANCZOS)
    a=np.asarray(im,float)/255; a=np.clip((a-black)/(1-black),0,1)**g
    if grain: a=np.clip(a+np.random.default_rng(3).normal(0,grain,a.shape),0,1)
    Image.fromarray((I+(C-I)*a[...,None]).astype('uint8')).save(A+out+'.jpg',quality=91)
for f in glob.glob(B+'/art-src/*.png'): go(f,'art/'+os.path.basename(f)[:-4],black=.05,g=1.05,cut=0)
for n in ('shelves','beach'): shutil.copy(B+f'/../../2026-12-five-cold-cases/edit/assets/art/{n}.jpg',A+'art/')
P=lambda f:R+f
go(P('commons-wikimedia-org-gas-station-at-nig-1.jpg'),'photos/gas',grain=.02)
go(P('yellowhead-highway-16-near-terrace-or-sm-2.jpg'),'photos/hwy16',None,1390,922,1.25,grain=.02)
go(P('commons-wikimedia-org-ocean-parkway-near-2.jpg'),'photos/ocean',(0,.0,.93,.84),1920,1080,1.5,grain=.02)
go(P('colonial-parkway-virginia-york-river-nat-2.jpg'),'photos/parkway',None,1920,1080,1.5,grain=.02)
go(P('amc-gremlin-blue-1970s-wikimedia-commons-1.jpg'),'photos/gremlin',(.0,.12,1,1),1920,1270,1.3)
go(P('birmingham-michigan-or-royal-oak-michiga-3.jpg'),'photos/birmingham',(.1,0,.9,1),1536,756,1.4,grain=.02)
go(P('commons-wikimedia-org-chicago-alley-nigh-1.jpg'),'photos/alley',(0,.1,.66,1),1000,1023,1.05,grain=.02)
go(P('commons-wikimedia-org-fbi-laboratory-dna-3.jpg'),'photos/dna',None,1920,1280,1.4)
go(P('alan-wade-wilmer-sr-fbi-photo-colonial-p-2.jpg'),'people/wilmer',(240/1500,232/1000,496/1500,540/1000),760,914,1.05,grain=.02)
g=Image.open(A+'photos/gremlin.jpg'); w,h=g.size; bx=(int(.78*w),int(.70*h),int(.92*w),int(.86*h)); g.paste(g.crop(bx).filter(ImageFilter.GaussianBlur(16)),bx); g.save(A+'photos/gremlin.jpg',quality=91)   # number plate
