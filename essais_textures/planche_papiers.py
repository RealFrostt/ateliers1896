import sys;sys.path.insert(0,'/tmp/e');sys.path.insert(0,'/home/claude/atelier')
from opt import *;from pl1 import planche,js
import toits_sols as TS,os
from PIL import Image
# --- pierres
def lit():
    L=pts(8,24,1.1,1.0);I,e=vor(L,1.1,5);r=np.random.default_rng(2);v=np.clip(r.normal(0,1,len(L)),-1.6,1.6)[I]*.06+np.interp(e/2,[0,.8,2,3.5],[-.17,-.05,.06,.12])+PX*.07+(fbm(81,14,14,4)-.5)*.42;return fin(v)
def casse():
    a=pierre2();m=a.mean((0,1));return np.clip(m+(a-m)*1.45,0,255)
0 and planche('/tmp/e/A.png',[[('0.1.0',mel('pierre_lisse_5',0)),('A1 : un tiers',mel('pierre_lisse_5',.33)),('A2 : moitié',mel('pierre_lisse_5',.5)),('A3 : deux tiers',mel('pierre_lisse_5',.67)),('0.2.0',mel('pierre_lisse_5',1))]])
0 and planche('/tmp/e/B.png',[[('Ta cobble (agrandie)',js('fe322360-image.png',(945,610,1140,830))),('B1 : pavés serrés',galet(pts(9.5,4),1.12)),('B2 : tailles mêlées',galet(pts(11,5,1.2,.9),1.2)),('B3 : en rangs',cob_rangs())],
 [('Ta pierre (agrandie)',js('fe322360-image.png',(945,390,1140,600))),('C1 : naturelle',pierre1()),('C2 : rocher cassé',casse()),('C3 : bosselée',lit())]])
# --- papiers : dessin fin, ton sur ton, 64 px par bloc
E=8
class D:
    def __init__(s,n): s.n=n;s.S=n*E;s.h=np.zeros((s.S,s.S),np.uint8)
    def poly(s,p,v=255):
        p=np.asarray(p,float)*E
        for ox in(-s.S,0,s.S):
            for oy in(-s.S,0,s.S): cv2.fillPoly(s.h,[np.round((p+[ox,oy])*16).astype(np.int32)],int(v),cv2.LINE_AA,4)
    def goutte(s,x,y,a,l,w,v=255):
        t=np.linspace(0,1,18);p=w/2*np.sin(np.pi*t**.75);c,q=np.cos(a),np.sin(a);X=t*l
        s.poly([(x+c*u-q*b,y+q*u+c*b) for u,b in zip(X,p)]+[(x+c*u+q*b,y+q*u-c*b) for u,b in zip(X[::-1],p[::-1])],v)
    def rond(s,x,y,r,v=255): s.poly([(x+np.cos(b)*r,y+np.sin(b)*r) for b in np.linspace(0,6.283,28)],v)
    def trait(s,P,e,v=255):
        P=np.asarray(P,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.c_[-d[:,1],d[:,0]]*e/2;s.poly(np.r_[P+n,(P-n)[::-1]],v)
    def boucle(s,x,y,a,l,c,e):
        t=np.linspace(0,1,40);an=a+c*t**1.4;s.trait(np.c_[x+np.cumsum(np.cos(an))*l/40,y+np.cumsum(np.sin(an))*l/40],e)
    def rendu(s,f0,f1,seed=1):
        h=cv2.resize(s.h,(s.n,s.n),interpolation=cv2.INTER_AREA)/255.;h=np.round(h*5)/5;r=np.random.default_rng(seed);g=1+r.normal(0,.028,(s.n,s.n))
        a=(hx(f0)*(1-h[...,None])+hx(f1)*h[...,None])*g[...,None];k=256//s.n;return np.tile(a,(k,k,1))
def fleuron(d,x,y,z=1):
    # petite rosace a huit petales, avec deux feuilles
    for k in range(8):
        a=k*np.pi/4;l=6.2 if k%2==0 else 4.4;d.goutte(x+np.cos(a)*1.3*z,y+np.sin(a)*1.3*z,a,l*z*.85,2.7*z)
    d.rond(x,y,1.5*z,90)
def e1(f0,f1):
    d=D(64)
    for cx,cy in((16,16),(48,48)):
        for k in range(8):
            a=k*np.pi/4;l=8.6 if k%2==0 else 5.6;d.goutte(cx+np.cos(a)*2.4,cy+np.sin(a)*2.4,a,l,3.4)
        d.rond(cx,cy,1.9)
        for q in range(4):
            a=q*np.pi/2
            for m in(1,-1): d.boucle(cx+np.cos(a)*13.2,cy+np.sin(a)*13.2,a+np.pi+m*.75,9.5,-m*3.6,1.2)
            d.goutte(cx+np.cos(a)*11.6,cy+np.sin(a)*11.6,a,3.6,2.6)
    # cadre en losange, galbe et perle
    for cx,cy in((16,16),(48,48)):
        for q in range(4):
            a=q*np.pi/2;t=np.linspace(0,1,30);R=20.5;p0=np.array([np.cos(a),np.sin(a)])*R;p1=np.array([np.cos(a+np.pi/2),np.sin(a+np.pi/2)])*R;m=(p0+p1)/2*1.28
            P=((1-t)**2)[:,None]*p0+(2*t*(1-t))[:,None]*m+(t**2)[:,None]*p1;d.trait(P+[cx,cy],1.3)
            for u in(.28,.5,.72): i=int(u*29);d.rond(P[i,0]*.86+cx,P[i,1]*.86+cy,.85)
    return d.rendu(f0,f1)
def e2(f0,f1,f2):
    d=D(64);fleuron(d,16,14,1.05);fleuron(d,16,46,1.05);b=d.rendu(f0,f2)
    x=np.arange(256)%32;c=(x>=16);b2=D(64);[fleuron(b2,8+32*k,y,.92) for k in(0,1) for y in(10,42)];b=b2.rendu(f0,f2)
    r=np.random.default_rng(2);g=1+r.normal(0,.025,(256,256,1));L=hx(f1)*g;b[:,c]=L[:,c];li=(x==17)|(x==30);b[:,li]=(hx(f2)*.86*g)[:,li];return b
def e3(f0,f1):
    d=D(64)
    for x,y in((16,14),(48,14),(0,46),(32,46)): fleuron(d,x,y,1.0)
    for x,y in((0,14),(32,14),(16,46),(48,46)): d.rond(x,y,1.0)
    return d.rendu(f0,f1)
def e4(f0,f1):
    d=D(64);t=np.linspace(-8,72,60)
    for o in(-64,-32,0,32,64):
        d.trait(np.c_[t,t*1.0+o],1.0,200);d.trait(np.c_[t,64-t+o],1.0,200)
    for x,y in((0,0),(32,0),(0,32),(32,32),(16,16),(48,16),(16,48),(48,48)):
        d.rond(x,y,4.6,0)
        for k in range(6): d.goutte(x,y,k*np.pi/3+.5,4.6,2.6)
        d.rond(x,y,1.1,60)
    for x,y in((16,0),(48,0),(0,16),(32,16),(16,32),(48,32),(0,48),(32,48)): fleuron(d,x,y,.62)
    return d.rendu(f0,f1)
planche('/tmp/e/D.png',[[('E1 : damas ton sur ton',e1('#1d4151','#2f5f72')),('E2 : rayures à fleurons',e2('#1b3c4b','#24505f','#b39a5e')),('E3 : semis de fleurons',e3('#1b3c4b','#b39a5e')),('E4 : treillis fleuri',e4('#1b3c4b','#a48d57'))],
 [('E1 en rouge',e1('#4f1519','#742a2b')),('E1 en noir et or',e1('#201c15','#6e6038')),('E3 en rouge',e3('#54171b','#bd9a5a')),('E4 en vert',e4('#1f3b2e','#a48d57'))]],128,3)
