# soft patch of door light for the wet street -> assets/pool.png, assets/pool.obj (run with noki-3d-looks/src/.venv python)
import numpy as np
from PIL import Image
n=512; y,x=np.mgrid[0:n,0:n]/(n-1); d=x; v=(y-.5)*2         # d: away from the bus 0..1, v: across
w=.26+.62*d; e=np.clip((w-np.abs(v))/(.10+.34*d),0,1); e=e*e*(3-2*e)
f=np.exp(-2.6*d)*np.clip((1-d)/.35,0,1)*np.clip(d/.03,0,1); rng=np.random.default_rng(4); r=rng.normal(size=(64,64))
r=np.array(Image.fromarray((np.clip(r*.18+.5,0,1)*255).astype('uint8')).resize((n,n),Image.BICUBIC))/255
g=e*f*(.72+.56*r); im=np.stack([g,g*.80,g*.50],-1); Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save('assets/pool.png')
open('assets/pool.obj','w').write("v -0.355 -0.62 0\nv -0.355 0.62 0\nv -0.945 0.62 0\nv -0.945 -0.62 0\nvt 0 0\nvt 0 1\nvt 1 1\nvt 1 0\nf 1/1 2/2 3/3 4/4\n")
