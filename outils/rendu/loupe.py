"""Les meubles compiles, vus comme en jeu et de pres. rangee(i,n) : n exemplaires rattaches ; joueur(...) : mannequin assis a l'echelle du jeu."""
import numpy as np,voir,oeil
from math import *
def quads(i,pl='',dec=(0,0,0)):
    m=voir.J[i];o=[]
    for q in m['modeles']:
        n=q['nom']
        if m['sorte']=='bout':
            if not n.endswith('_'+(pl or 'droite')): continue
        elif pl: n+='+'+pl
        for f in voir.F[n]:
            mt,p,fl=f[:3];v=np.array(f[3:15]).reshape(4,3)+q['case']+np.array(dec);uv=np.array(f[15:]).reshape(4,2)*1024;lo,hi=np.floor(uv.min(0)+1e-3).astype(int),np.ceil(uv.max(0)-1e-3).astype(int);hi=np.maximum(hi,lo+1);px=voir.PL[p][lo[1]:hi[1],lo[0]:hi[0]].astype(float);px[...,:3]*=np.array([int(m['hauts'][mt][z:z+2],16) for z in(0,2,4)])/255
            o.append((v,px.astype('uint8'),(uv-lo)/(hi-lo),2 if fl&4 else 1 if fl&1 else 0,bool(fl&2)))
    return o
def rangee(i,n):
    m=voir.J[i];l=1+max(c[0] for c in m['cases']) if m['sorte']!='bout' else 1
    if n==1: return quads(i) if m['sorte']!='bout' else rangee(i,2)
    return [q for k in range(n) for q in quads(i,'droite' if k==0 else 'gauche' if k==n-1 else 'milieu',(k*l,0,0))]
def uni(c): return np.full((1,1,4),(*c,255),'uint8')
def boite(x0,y0,z0,x1,y1,z1,c):
    F=[[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]]
    return [(np.array(f,float)/16,uni(c),np.array([(0,1),(1,1),(1,0),(0,0)],float),0,True) for f in F]
def joueur(x=8,y=8,z=8):
    """assis : hanche a la hauteur de la dalle, jambes devant, bras le long du corps ; 0.9375 comme en jeu"""
    k=.9375;b=lambda a,b_,c,d,e,f,col:boite(x+a*k,y+b_*k,z+c*k,x+d*k,y+e*k,z+f*k,col)
    return b(-4,0,-2,4,12,2,(40,86,52))+b(-8,0,-2,-4,12,2,(70,120,70))+b(4,0,-2,8,12,2,(70,120,70))+b(-4,12,-4,4,20,4,(190,150,125))+b(-4,0,-14,-.2,4,-2,(30,30,34))+b(.2,0,-14,4,4,-2,(30,30,34))
def coupe_joueur(Q,x=8,y=8,z=8):
    """points du meuble qui entrent dans le corps ou les bras du joueur assis"""
    import itertools
    n=0;k=.9375;B=[(-8*k,1.5,-2*k,8*k,12*k,2*k),(-4*k,12*k,-4*k,4*k,20*k,4*k)]
    for v,im,uv,*_ in Q:
        a=np.asarray(im);g=(np.arange(20)+.5)/20;s,t=np.meshgrid(g,g);w=[(1-s)*(1-t),s*(1-t),s*t,(1-s)*t];p=sum(q[...,None]*v[j] for j,q in enumerate(w))*16-[x,y,z]
        for b in B: n+=int(((p>np.array(b[:3])+.15)&(p<np.array(b[3:])-.15)).all(-1).sum())
    return n
