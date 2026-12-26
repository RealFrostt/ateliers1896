import sys;sys.path.insert(0,'/tmp/e')
from opt import *
r=np.random.default_rng(12)
G1=r.normal(0,1,(N,N));G2=cv2.resize(r.normal(0,1,(N//2,N//2)),(N,N),interpolation=cv2.INTER_NEAREST);G3=fbm(711,64,64,2)-.5
GRAIN=np.clip(G1*.6+G2*.55,-2,2)
def ombre(dy,dx,ry,rx): return np.clip(-(dy/ry)*.75-(dx/rx)*.30,-1,1)     # lumiere douce venue du haut
def cobble():
    """nos assises : rangs de 8 pixels, 8 blocs avant repetition, pierres bombees et piquetees"""
    q=np.random.default_rng(41);v=np.full((N,N),-.46)+GRAIN*.045+G3*.12;H=np.zeros((N,N))-1;tr=np.zeros((N,N))
    for row in range(32):
        L=[];s=0;x0=int(q.integers(0,N))
        while N-s>22: w=int(q.choice([8,9,10,11,12,13,14,15],p=[.12,.16,.17,.16,.13,.11,.08,.07]));L.append(w);s+=w
        L+= [N-s] if N-s<=15 else [(N-s)//2,N-s-(N-s)//2]
        x=x0
        for w in L:
            h=q.normal(7.6,.55);cy=row*8+4+q.normal(0,.45);cx=x+w/2;p=q.uniform(2.3,3.6);t=q.normal(0,.05)
            Y=np.arange(int(cy)-7,int(cy)+8);X=np.arange(int(cx)-10,int(cx)+11);dy=(Y-cy+.5)[:,None]-(X-cx+.5)[None]*t;dx=(X-cx+.5)[None]+0*dy
            wob=(fbm(77,48,48,2)[np.ix_(Y%N,X%N)]-.5)*.40;ry=h/2-.15;rx=w/2-.35;e=(abs(dy/ry)**p+abs(dx/rx)**p)**(1/p)+wob
            m=e<1;ix=np.ix_(Y%N,X%N);z=np.sqrt(np.clip(1-np.clip(e,0,1)**2.2,0,1));tn=q.normal(0,.045)
            val=tn-.17+z*.19+ombre(dy,dx,ry,rx)*.27*np.clip(e+.25,0,1);k=m&(z>H[ix]);a=v[ix];a[k]=val[k];v[ix]=a;b=H[ix];b[k]=z[k];H[ix]=b
            c=tr[ix];c[k]=q.random();tr[ix]=c;x+=w
    s=H>=0;v=v+np.where(s,GRAIN*.075+G3*.30,0);return v,tr*s
def roche():
    """gros galets soudes, relief bas, sans joint net"""
    q=np.random.default_rng(43);v=np.zeros((N,N));z0=np.full((N,N),-9.)
    for k in range(1500):
        cy,cx=q.random(2)*N;R=q.uniform(3.6,7.8);an=q.uniform(.85,1.35);t=q.uniform(-.6,.6);h=q.random()*1.2+R*.10
        Y=np.arange(int(cy)-10,int(cy)+11);X=np.arange(int(cx)-11,int(cx)+12);dy=(Y-cy)[:,None]+0*X[None];dx=(X-cx)[None]+0*Y[:,None]
        u=dx*np.cos(t)+dy*np.sin(t);w=dy*np.cos(t)-dx*np.sin(t);wob=(fbm(79,40,40,2)[np.ix_(Y%N,X%N)]-.5)*.7;e=np.hypot(u/an,w*an)/R+wob
        z=h+np.sqrt(np.clip(1-e**2,0,1))*1.5;ix=np.ix_(Y%N,X%N);m=(e<1)&(z>z0[ix]);a=v[ix];val=np.interp(e,[0,.55,.8,1],[.07,.05,-.05,-.21])+ombre(dy,dx,R,R)*.13+q.normal(0,.035);a[m]=val[m];v[ix]=a;b=z0[ix];b[m]=z[m];z0[ix]=b
    return v+GRAIN*.062+G3*.20,None
def teint(vt,i):
    v,t=vt;v=v-v.mean();v=np.where(v>.24,.24+(v-.24)*.5,v);v=np.round(v/.03)*.03;im=P.teinte(i)[None,None]*(1+v)[...,None]*.84
    if t is not None: im[(t>0)&(t<.12)]*=[1.02,1,.97];im[t>.87]*=[.97,.98,1.]
    return np.clip(im,0,255)
