"""Cobble et roche : dessinees pour le mod, rendues en rapport de clarte (1 = moyenne)."""
import numpy as np,cv2
from bruit import fbm
N=256
r=np.random.default_rng(12)
G1=r.normal(0,1,(N,N));G2=cv2.resize(r.normal(0,1,(N//2,N//2)),(N,N),interpolation=cv2.INTER_NEAREST);G3=fbm(711,64,64,2)-.5
GRAIN=np.clip(G1*.6+G2*.55,-2,2)
def ombre(dy,dx,ry,rx): return np.clip(-(dy/ry)*.75-(dx/rx)*.30,-1,1)     # lumiere douce venue du haut
def cobble():
    """rangs de 8 pixels ; chaque pierre : arete haute eclairee, face grenue, bas qui se fond dans le joint"""
    q=np.random.default_rng(57);H=np.zeros((N,N))-1;tr=np.zeros((N,N));wobl=fbm(77,22,22,2)-.5
    v=np.full((N,N),-.36)+GRAIN*.05+G3*.16
    for row in range(32):
        while True:
            L=list(q.choice([7,8,9,10,11,12,13,14,15,16],40,p=[.08,.12,.15,.14,.12,.10,.09,.08,.07,.05]));k=0;s=0
            while s+L[k]<=N-8: s+=L[k];k+=1
            if 7<=N-s<=16: L=L[:k]+[N-s];break
        x=int(q.integers(0,N))
        for w in L:
            h=q.normal(7.7,.5)+(1.2 if q.random()<.10 else 0);cy=row*8+4+q.normal(0,.35);cx=x+w/2;p=q.uniform(2.3,3.4);t=q.normal(0,.07)
            Y=np.arange(int(cy)-7,int(cy)+8);X=np.arange(int(cx)-11,int(cx)+12);dy=(Y-cy+.5)[:,None]-(X-cx+.5)[None]*t;dx=(X-cx+.5)[None]+0*dy
            ix=np.ix_(Y%N,X%N);ry=h/2+.32;rx=w/2+.28;e=(abs(dy/ry)**p+abs(dx/rx)**p)**(1/p)+wobl[ix]*.62
            m=e<1.04;z=1-np.clip(e,0,1);sx=q.choice([-1,1],p=[.3,.7])*q.uniform(.15,.6)
            ny=dy/ry;nx=dx/rx;lum=-ny*.80+nx*sx                                  # de +1 en haut a -1 en bas
            corps=np.interp(lum,[-1.1,-.6,-.1,.35,.75,1.1],[-.27,-.13,.02,.12,.24,.27])
            bord=np.clip((e-.50)/.50,0,1);haut=(lum>.30)&(e>.34)&(e<.80)                 # lisere clair sous l'arete du haut
            val=corps+haut*q.uniform(.05,.20)+(1-bord)*.04+q.normal(.02,.05)+.075-bord**1.7*np.where(lum>.25,.30,.40)-np.clip(e-.90,0,1)*1.1
            g=GRAIN[ix]*(.050+.055*q.random())*(1.25-.5*np.clip(lum,0,1))
            val=val+g+G3[ix]*.35;k=m&(z>H[ix]);a=v[ix];a[k]=val[k];v[ix]=a;b=H[ix];b[k]=z[k];H[ix]=b;c=tr[ix];c[k]=q.random();tr[ix]=c;x+=w
    s=H>=0;vois=np.roll(s,1,0)&~s;v[vois]-=.09                                   # creux le plus sombre juste sous une pierre
    return np.maximum(v,-.43+GRAIN*.03),tr*s
def roche():
    """gros galets soudes, relief bas, sans joint net"""
    q=np.random.default_rng(43);v=np.zeros((N,N));z0=np.full((N,N),-9.)
    for k in range(1500):
        cy,cx=q.random(2)*N;R=q.uniform(3.6,7.8);an=q.uniform(.85,1.35);t=q.uniform(-.6,.6);h=q.random()*1.2+R*.10
        Y=np.arange(int(cy)-10,int(cy)+11);X=np.arange(int(cx)-11,int(cx)+12);dy=(Y-cy)[:,None]+0*X[None];dx=(X-cx)[None]+0*Y[:,None]
        u=dx*np.cos(t)+dy*np.sin(t);w=dy*np.cos(t)-dx*np.sin(t);wob=(fbm(79,40,40,2)[np.ix_(Y%N,X%N)]-.5)*.7;e=np.hypot(u/an,w*an)/R+wob
        z=h+np.sqrt(np.clip(1-e**2,0,1))*1.5;ix=np.ix_(Y%N,X%N);m=(e<1)&(z>z0[ix]);a=v[ix];val=np.interp(e,[0,.55,.8,1],[.07,.05,-.05,-.21])+ombre(dy,dx,R,R)*.13+q.normal(0,.035);a[m]=val[m];v[ix]=a;b=z0[ix];b[m]=z[m];z0[ix]=b
    return v+GRAIN*.062+G3*.20,None
def rapport(vt):
    v,t=vt;v=v-v.mean();v=np.where(v>.42,.42+(v-.42)*.5,v);v=np.round(v/.03)*.03;im=np.repeat((1+v)[...,None],3,2)*(.92 if t is not None else .97)
    if t is not None: im[(t>0)&(t<.12)]*=[1.02,1,.97];im[t>.87]*=[.97,.98,1.]
    return im
