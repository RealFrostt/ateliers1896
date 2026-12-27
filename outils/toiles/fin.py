import sys,os,subprocess,struct;import numpy as np;from math import *
import pathlib,tempfile
ICI=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ICI));sys.path.insert(1,str(ICI.parent));TMP=pathlib.Path(tempfile.gettempdir())/'ateliers_rendu'
def moteur():
    """petit moteur de rendu en C, compile au premier usage"""
    TMP.mkdir(exist_ok=True);r=TMP/'r'
    if not r.exists(): subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp',str(ICI/'r.c'),'-o',str(r),'-lm'],check=True)
    return str(r)
import textures as X
from PIL import Image
hx=X.hx;TX={}
def tex(n,a): TX[n]=np.clip(a,0,255).astype('uint8')
for n,k in(('bois','bois_brun_cire_cadre'),('boisp','bois_brun_cire'),('champ','bois_brun_cire_champ'),('noyer','bois_noyer_dore_cadre'),('or','dorure'),('bronze','bronze'),('parquet','parquet'),('breche','breche_doree'),('royal','rouge_royal')): tex(n,X.T[k])
tex('sombre',X.T['bois_brun_cire_cadre']*.62);tex('creux',X.T['bois_brun_cire_champ']*.70);tex('laiton',X.T['laiton_vieilli'] if 'laiton_vieilli' in X.T else X.T['dorure']*.75)
for n,c in(('creme','#c3b69b'),('brune','#8d7f69'),('fonce','#4b4038'),('rouge','#7a5145'),('gris','#a89e8c')): tex(n,X.G['pierre_moulure']*hx(c))
tex('mur',X.G['pierre_lisse']*hx('#a79c8a'));tex('vert',X.G['enduit']*hx('#66796f'));tex('nuit',X.G['enduit']*hx('#3a5f92'));tex('plomb',X.G['pierre_moulure']*hx('#2c2928'));tex('glace',X.G['enduit']*hx('#5d6a70'))
class G:
    def __init__(s): s.t=[];s.M=[lambda p:p]
    def tr(s,p):
        for f in reversed(s.M): p=f(p)
        return p
    def tri(s,a,b,c,ua,ub,uc,m): s.t.append((*s.tr(a),*s.tr(b),*s.tr(c),*ua,*ub,*uc,m))
    def quad(s,a,b,c,d,m,uv=None):
        if uv is None:
            q=[s.tr(p) for p in(a,b,c,d)];n=np.abs(np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0])));k=int(np.argmax(n+np.array([1e-6,0,2e-6])))
            uv=[(p[2],-p[1]) if k==0 else (p[0],p[2]) if k==1 else (p[0],-p[1]) for p in q]
        s.tri(a,b,c,uv[0],uv[1],uv[2],m);s.tri(a,c,d,uv[0],uv[2],uv[3],m)
    def box(s,x0,y0,z0,x1,y1,z1,m):
        A=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5)): s.quad(*[A[i] for i in f],m)
    def at(s,x=0,y=0,z=0,tour=0,mir=0,k=1): return Ctx(s,x,y,z,tour,mir,k)
    def sweep(s,path,prof,mats,ferme=False,bouts=True,plan=None):
        """profil [(n,w)] : n vers l'interieur de la courbe (a gauche du sens), w en profondeur ; onglets aux angles"""
        plan=plan or(lambda u,v,w:(u,v,w));P=[np.array(p,float) for p in path];n=len(P);R=[];L=[0]
        for i in range(1,n): L.append(L[-1]+np.linalg.norm(P[i]-P[i-1]))
        for i in range(n):
            a=P[i]-P[i-1] if i or ferme else P[1]-P[0];b=(P[(i+1)%n]-P[i]) if i<n-1 or ferme else P[i]-P[i-1]
            if ferme and i==0:a=P[0]-P[-2] if np.allclose(P[0],P[-1]) else P[0]-P[-1]
            if ferme and i==n-1 and np.allclose(P[0],P[-1]):b=P[1]-P[0]
            a=a/(np.linalg.norm(a)+1e-12);b=b/(np.linalg.norm(b)+1e-12);na=np.array([-a[1],a[0]]);nb=np.array([-b[1],b[0]]);v=na+nb;v/=max(.35,(1+na@nb)) if (1+na@nb)>0 else 1
            R.append([plan(*(P[i]+v*q),w) for q,w in prof])
        per=[0]
        for i in range(len(prof)): a=prof[i];b=prof[(i+1)%len(prof)];per.append(per[-1]+hypot(a[0]-b[0],a[1]-b[1]))
        for i in range(n-1):
            for j in range(len(prof)):
                k=(j+1)%len(prof);m=mats[j] if isinstance(mats,(list,tuple)) else mats
                s.quad(R[i][j],R[i+1][j],R[i+1][k],R[i][k],m,[(per[j],L[i]),(per[j],L[i+1]),(per[j+1],L[i+1]),(per[j+1],L[i])])
        if bouts and not ferme:
            m=mats[0] if isinstance(mats,(list,tuple)) else mats
            for r in(R[0],R[-1]):
                c=tuple(np.mean(r,0))
                for j in range(len(r)): k=(j+1)%len(r);s.tri(c,r[j],r[k],(0,0),(.1,0),(.1,.1),m)
    def tour_(s,x,z,prof,m,n=8,rot=None):
        """solide tourne, n pans ; prof [(y,r) ou (y,r,matiere)]"""
        rot=pi/n if rot is None else rot;f=1/cos(pi/n);A=[(cos(2*pi*i/n+rot)*f,sin(2*pi*i/n+rot)*f) for i in range(n+1)]
        for a,b in zip(prof,prof[1:]):
            mm=b[2] if len(b)>2 else m
            for i in range(n):
                c0,s0=A[i];c1,s1=A[i+1];w=2*tan(pi/n)*max(a[1],b[1])
                s.quad((x+c0*a[1],a[0],z+s0*a[1]),(x+c0*b[1],b[0],z+s0*b[1]),(x+c1*b[1],b[0],z+s1*b[1]),(x+c1*a[1],a[0],z+s1*a[1]),mm,[(i*w,-a[0]-a[1]),(i*w,-b[0]-b[1]),(i*w+w,-b[0]-b[1]),(i*w+w,-a[0]-a[1])])
    def cadre(s,x0,y0,x1,y1,prof,z=0,centre=None):
        """cadre a onglets : prof [(retrait,saillie,matiere)]"""
        for a,b in zip(prof,prof[1:]):
            m=b[2];p=[(x0+a[0],y0+a[0]),(x1-a[0],y0+a[0]),(x1-a[0],y1-a[0]),(x0+a[0],y1-a[0])];q=[(x0+b[0],y0+b[0]),(x1-b[0],y0+b[0]),(x1-b[0],y1-b[0]),(x0+b[0],y1-b[0])]
            for i in range(4):
                j=(i+1)%4;l=0 if i%2==0 else 1;w=hypot(a[0]-b[0],a[1]-b[1]);U=(lambda e,k:(e,k[0])) if l==0 else (lambda e,k:(e,k[1]))
                s.quad((*p[i],z+a[1]),(*p[j],z+a[1]),(*q[j],z+b[1]),(*q[i],z+b[1]),m,[U(a[0],p[i]),U(a[0],p[j]),U(a[0]+w,q[j]),U(a[0]+w,q[i])])
        b=prof[-1]
        if centre: s.quad((x0+b[0],y0+b[0],z+b[1]),(x1-b[0],y0+b[0],z+b[1]),(x1-b[0],y1-b[0],z+b[1]),(x0+b[0],y1-b[0],z+b[1]),centre)
    def rendu(s,out,eye,at,fov=60,W=1600,H=900,sun=(.35,.6,.9),sI=.42,amb=.98,aod=1.3,ss=2,ao=14):
        e=np.array(eye,float);f=np.array(at,float)-e;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=tan(radians(fov/2));S=np.array(sun)/np.linalg.norm(sun)
        ns=list(TX);ix={n:i for i,n in enumerate(ns)}
        TMP.mkdir(exist_ok=True)
        with open(TMP/'s.bin','wb') as F:
            F.write(struct.pack('20f',*e,*(r*k),*(u*k),*f,*S,sI,amb,aod,0,0));F.write(struct.pack('i',len(ns)))
            for n in ns: a=TX[n];F.write(struct.pack('2i',a.shape[1],a.shape[0]));F.write(a[...,:3].tobytes())
            F.write(struct.pack('i',len(s.t)));dt=np.dtype([('f','<f4',15),('m','<i4')]);A=np.zeros(len(s.t),dt);A['f']=[t[:15] for t in s.t];A['m']=[ix[t[15]] for t in s.t];F.write(A.tobytes())
        subprocess.run([moteur(),str(TMP/'s.bin'),str(TMP/'o.raw'),str(W),str(H),str(ss),str(ao)],check=True);Image.frombytes('RGB',(W,H),open(TMP/'o.raw','rb').read()[:3*W*H]).save(out);print(out,len(s.t)//2,'quads')
class Ctx:
    def __init__(s,g,x,y,z,t,mir,k):
        c,q=[(1,0),(0,-1),(-1,0),(0,1)][t%4];s.g=g
        def f(p): a=-p[0] if mir else p[0];a*=k;b=p[1]*k;d=p[2]*k;return (x+a*c-d*q,y+b,z+a*q+d*c)
        s.f=f
    def __enter__(s): s.g.M.append(s.f)
    def __exit__(s,*a): s.g.M.pop()
p16=lambda l:[tuple(v/16 if isinstance(v,(int,float)) else v for v in t) for t in l]
def arc(cx,cy,r,a0,a1,n,ry=None): return [(cx+r*cos(a0+(a1-a0)*i/n),cy+(ry or r)*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def bez(a,b,c,d,n=10): return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*c[k]+t**3*d[k] for k in(0,1)) for t in[i/n for i in range(n+1)]]
def ogive(x0,x1,y,f=1.0,n=7):
    w=x1-x0;r=w*f;a=acos((r-w/2)/r);g=[(x0+r-r*cos(a*i/n),y+r*sin(a*i/n)) for i in range(n+1)];return g+[(x0+x1-p[0],p[1]) for p in reversed(g[:-1])]
def nervure(l,p,k=.5):   # section moulure d'une nervure, largeur l, profondeur p, en px, symetrique
    l/=16;p/=16;return [(-l/2,0),(-l/2,p*.45),(-l*.22,p*.70),(-l*.16,p),(l*.16,p),(l*.22,p*.70),(l/2,p*.45),(l/2,0)]
def nerv2(l,p):          # deux faces
    l/=16;p/=32;return [(-l/2,-p*.45),(-l/2,p*.45),(-l*.2,p*.72),(-l*.14,p),(l*.14,p),(l*.2,p*.72),(l/2,p*.45),(l/2,-p*.45),(l*.2,-p*.72),(l*.14,-p),(-l*.14,-p),(-l*.2,-p*.72)]
