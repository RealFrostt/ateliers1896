"""Bruits raccordables communs a toutes les textures."""
import numpy as np
def noise(seed,fx,fy,N=256):
    if N==256: fx*=2;fy*=2
    r=np.random.default_rng(seed);g=r.random((fy,fx))
    x=np.arange(N)*fx/N;y=np.arange(N)*fy/N;x0=x.astype(int);y0=y.astype(int)
    sx=x-x0;sy=y-y0;sx=sx*sx*(3-2*sx);sy=(sy*sy*(3-2*sy))[:,None]
    a=g[y0][:,x0];b=g[y0][:,(x0+1)%fx];c=g[(y0+1)%fy][:,x0];d=g[(y0+1)%fy][:,(x0+1)%fx]
    return (a*(1-sx)+b*sx)*(1-sy)+(c*(1-sx)+d*sx)*sy
def fbm(s,fx,fy,o=4,N=256):
    v=0;t=0
    for i in range(o): v=v+noise(s+i,fx<<i,fy<<i,N)*.55**i;t+=.55**i
    return v/t
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
