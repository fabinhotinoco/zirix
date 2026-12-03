import sys
from PIL import Image
import numpy as np
src=sys.argv[1]
a=np.array(Image.open(src).convert('RGBA')).astype(float)
alpha=(a[:,:,3]*(1-a[:,:,:3].mean(2)/255.0)).clip(0,255)
H=alpha.shape[0]
mark=alpha[:, :1252]
m=mark[:, :395]>10
y=H//2; row=m[y]; seeds=[x for x in range(395) if row[x] and (x==0 or not row[x-1])]
L=np.zeros(m.shape,np.int8)
for i,sx in enumerate(seeds): L[y,sx+2]=i+1
while True:
    prev=L.copy()
    for ax,sh in [(0,1),(0,-1),(1,1),(1,-1)]:
        n=np.roll(L,sh,ax); L=np.where((L==0)&m&(n>0),n,L)
    if (L==prev).all(): break
print('counts',[(L==i+1).sum() for i in range(3)])
def build(zx,waves,name):
    W=1252; rgb=np.zeros((H,W,3)); rgb[:]=zx; A=mark.copy()
    for i,c in enumerate(waves):
        sel=np.zeros((H,W),bool); sel[:, :395]=(L==i+1); rgb[sel]=c[:3]; A[sel]*=c[3]
    out=np.dstack([rgb,A]).clip(0,255).astype(np.uint8)
    img=Image.fromarray(out,'RGBA'); img=img.crop(img.getbbox()); img.save(name); print(name,img.size)
R=(208,53,48)
build((255,255,255),[R+(.42,),R+(.7,),R+(1,)],'zx_hero_dark.png')
build((255,255,255),[(160,160,160,.5),(160,160,160,.75),(185,185,185,1)],'zx_chip_dark.png')
build((2,15,19),[R+(.42,),R+(.7,),R+(1,)],'zx_hero_light.png')
