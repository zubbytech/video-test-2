"""Portraits of the people in the video, cropped and put into the brand's two colours. Needs the originals in image-search/."""
from PIL import Image, ImageOps, ImageFilter
import numpy as np, os, glob
B=os.path.dirname(os.path.abspath(__file__)); R=B+'/../../../image-search/'; O=B+'/../edit/assets/people/'; os.makedirs(O,exist_ok=True)
I=np.array([16,17,19.]);C=np.array([242,233,208.])
def go(pat,name,box=None,W=700,g=1.05,cut=.6,blur=0):
    im=Image.open(sorted(glob.glob(R+pat))[0]).convert('RGB'); w,h=im.size
    if box: im=im.crop(tuple(int(b*(w if i%2==0 else h)) for i,b in enumerate(box)))
    im=im.convert('L')
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    if im.size[0]!=W: im=im.resize((W,round(im.size[1]*W/im.size[0])),Image.LANCZOS)
    a=np.asarray(ImageOps.autocontrast(im,cutoff=cut),float)/255; a=a**g
    r=np.random.default_rng(3).normal(0,.018,a.shape); a=np.clip(a+r,0,1)   # light grain, so small originals sit well next to the drawings
    Image.fromarray((I+(C-I)*a[...,None]).astype('uint8')).save(O+name+'.jpg',quality=92); print(name,a.shape[::-1])
s='sodder-children-photos-maurice-martha-lo-2*'
for n,x0,x1 in (('jennie',2,161),('martha',171,328),('maurice',341,504),('betty',514,668),('louis',682,824)): go(s,n,(x0/828,.0,x1/828,.86),560)
go('george-and-jennie-sodder-parents-photogr-1*','sodder-parents',(.03,.04,.965,.86),1300,1.1)
go('george-and-jennie-sodder-parents-photogr-1*','george',(.43,.235,.60,.60),420,1.1,.6,.6)
go('george-and-jennie-sodder-parents-photogr-5*','billboard',(.0,.17,.985,.79),1920,1.15)
go('benito-mussolini-portrait-public-domain--1*','mussolini',(.05,.0,1,.93),640)
go('hinterkaifeck-bewohner-fotos-andreas-gru-1*','gruber',None,1000,1.1)
go('hinterkaifeck-grabstein-waidhofen-friedh-3*','grave',(.0,.0,1,1),660,1.1)
go('hinterkaifeck-lorenz-schlittenbauer-phot-5*','schlittenbauer',(.18,.0,.735,1),900,1.05)
go('somerton-man-police-photograph-face-plas-1*','bust',None,1600)
go('carl-webb-somerton-man-family-photograph-2*','webb',(.345,.05,.63,.72),800)
go('professor-derek-abbott-university-of-ade-1*','abbott',(.12,.0,.92,.98),600)
go('colleen-fitzpatrick-forensic-genealogist-3*','fitzpatrick',(.12,.02,.92,.80),600)
go('david-oranchak-sam-blake-jarl-van-eycke--5*','oranchak',(.27,.05,.77,.95),600)
go('sam-blake-university-of-melbourne-mathem-3*','blake',(.26,.03,.77,.88),600)
go('jarl-van-eycke-belgian-programmer-zodiac-1*','vaneycke',(.33,.03,.72,.50),600)
go('alex-baber-cold-case-consultants-of-amer-4*','baber',(.33,.17,.93,.75),800)
go('marvin-margolis-marvin-merrill-photo-bla-3*','merrill',(.03,.0,.98,.93),700)
go('elizabeth-short-black-dahlia-1943-santa--4*','short',(.02,.01,.98,.86),700)
go('zodiac-killer-police-sketch-1969-san-fra-2*','zodiac-wanted',(.0,.0,1,1),900)
go('carl-webb-somerton-man-family-photograph-2*','webb',(.345,.05,.63,.72),800,.72)
go('george-and-jennie-sodder-parents-photogr-1*','george',(.29,.22,.66,.83),900,1.05,.6,.5)
