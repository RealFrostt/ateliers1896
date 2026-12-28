"""Meubles d'essai : geometrie en 16e de bloc, faces peintes a 64 px par bloc avec les rampes de pd.py. x a droite, y en haut, z vers nous."""
import numpy as np, sys
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
import pd
for n,s in dict(cognac='1d0e0a 351a11 54291a 743b25 935234 b37350 d9a987',sauge='1c2422 2f3d38 48594f 647669 83937f a5b19a cdd4be',chene='231610 3d281a 5b3d27 7a5637 99714b b88f65 dab88b').items():
    pd.NOMS.append(n);pd.R7=np.vstack([pd.R7,[pd.h(s)]])
RG=np.random.default_rng(7)
def im_(s):
    """rampe adoucie : quatre tons entre deux couleurs, pour les grandes surfaces"""
    q=np.clip(np.round((np.clip(s.t,0,1)*7-.5)*4)/4,0,6);i=np.minimum(q.astype(int),5);e=(q-i)[...,None];c=pd.R7[s.m,i]*(1-e)+pd.R7[s.m,i+1]*e;return Image.fromarray(np.dstack([np.clip(c*(1+s.bruit*.022)[...,None],0,255),s.a*255]).astype('uint8'),'RGBA')
pd.O.im=im_
def O(w,h):
    o=pd.O(max(1,int(round(w))),max(1,int(round(h))),2);o.bruit=np.roll(o.bruit,tuple(RG.integers(0,64,2)),(0,1));return o
def flou(o,s,a): g=gaussian_filter(RG.normal(0,1,o.t.shape),s);return a*g/(g.std()+1e-9)
def biseau(o,k=1.):
    u=.6+.4*(o.bruit>-.5);o.t[0]+=.17*k*u[0];o.t[:,0]+=.08*k*u[:,0];o.t[-1]-=.18*k;o.t[:,-1]-=.12*k;return o
# ------------------------------------------------ matieres
def bois(w,h,v=None,t=.46,mat='bois',b=1,**_):
    o=O(w,h);v=(h>w) if v is None else v;p=RG.uniform(0,20,3);X,Y=(o.y,o.x) if v else (o.x,o.y)
    g=.055*np.sin(Y*2.0+p[0]+1.2*np.sin(X*.16+p[1])+.5*np.sin(X*.4+Y*.3))+.05*np.sin(Y*4.7+X*.09+p[2])+(gaussian_filter(RG.normal(0,1,o.t.shape),(4,.4) if v else (.4,4))*.06)
    o.pose(o.a|True,t+g,mat,bord=0,ombre=0,grain=.015);return biseau(o,b)
def cuir(w,h,mat='cognac',t=.50,**_):
    o=O(w,h);y=o.y/o.h;o.pose(o.a|True,t+.10*(y-.5)+flou(o,5,.030)+flou(o,1.2,.018),mat,bord=0,ombre=0,grain=.012);return biseau(o,.7)
def capiton(w,h,mat='cognac',p=7.,q=8.5,t=.52,y0=None):
    o=cuir(w,h,mat,t);Y=o.y-(o.h/2 if y0 is None else y0);c,d=o.x/p+Y/q,o.x/p-Y/q;f,g=c%1,d%1;b=(16*f*(1-f)*g*(1-g))**.42
    o.t+=.30*(b-.72)+.17*(f-g)-.11*(f+g-1);m,n=np.round(c),np.round(d);X=o.x-(m+n)/2*p;Z=Y-(m-n)/2*q;r=np.hypot(X,Z)
    o.t[r<1.9]-=.13;B=r<1.15;o.t[B]=t+.02+(-X+1.3*Z)[B]*.17;return o
def clous(o,y=None,x=None,pas=3.):
    L=[(a,y) for a in np.arange(-o.w/2+pas/2,o.w/2,pas)] if y is not None else [(x,a) for a in np.arange(pas/2,o.h,pas)]
    for a,b in L: o.boule(a,b,.95,'or_',.4,.58,ombre=.12)
    return o
def moulure(o,x0,y0,x1,y1,filet=1,creux=.10):
    o.rect(x0,y0,x1,y1,.24,'bois',ombre=0,bord=0,grain=.01);e=.75
    if filet: o.rect(x0+e,y0+e,x1-e,y1-e,.52,'or_',bord=.5,ombre=0);e+=.7
    o.rect(x0+e,y0+e,x1-e,y1-e,.50,'bois',bord=1.3,ombre=.1);e+=1.3
    if x1-x0>2*e+2 and y1-y0>2*e+2:
        M=o.rect(x0+e,y0+e,x1-e,y1-e,.42-creux/3,'bois',bord=0,ombre=0,grain=0);g=gaussian_filter(RG.normal(0,1,o.t.shape),(5,.5));o.t[M]+=(.05*np.sin(o.x*1.9+RG.uniform(0,9))+g*.12)[M]
        o.t[M&(o.y>y1-e-1)]-=.13;o.t[M&(o.x<x0+e+.5)]-=.08
    return o
def damas(w,h,mat='rouge',t=.44,**_):
    o=cuir(w,h,mat,t);u,v=o.x/7,o.y/9;q=np.floor(v).astype(int)%2*.5;X=((u+q)%1-.5)*7;Y=(v%1-.5)*9;r=np.hypot(X,Y);a=np.arctan2(X,Y)
    M=(r<2.4+1.3*np.cos(a*2)*1.0+.5*np.cos(a*6))&(r>.9)|(r<.5);o.t[M]+=.13;o.t+=.03*((np.arange(o.t.shape[1])%2)-.5);return o
def frange(o,y,mat='or_',l=3):
    M=(o.y<y)&(o.y>y-l);o.pose(M&(np.floor(o.x*1.0)%2==0),.55-.05*(y-o.y),mat,bord=0,ombre=0);o.pose((o.y<y+1)&(o.y>y-.6),.58,mat,bord=.6);return o
# ------------------------------------------------ geometrie
class M:
    def __init__(s): s.f=[]
    def quad(s,a,b,c,d,o,uv=(0,0,1,1),dbl=0):
        im=np.asarray(o.im()) if hasattr(o,'im') else o;u0,v0,u1,v1=uv;s.f.append((np.array([a,b,c,d],float),im,np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)],float),dbl))
    def tronc(s,A,B,y0,y1,p=bois,faces='fblrud',sp={},**k):
        """A et B : (x0,z0,x1,z1) en bas et en haut"""
        L=lambda R,y:{'fl':(R[0],y,R[3]),'fr':(R[2],y,R[3]),'bl':(R[0],y,R[1]),'br':(R[2],y,R[1])};a,b=L(A,y0),L(B,y1);h=(y1-y0)*2;W=max(A[2]-A[0],B[2]-B[0])*2;Z=max(A[3]-A[1],B[3]-B[1])*2
        for c,(i,j,w) in dict(f=('fl','fr',W),r=('fr','br',Z),b=('br','bl',W),l=('bl','fl',Z)).items():
            if c in faces: s.quad(a[i],a[j],b[j],b[i],sp.get(c,p)(w,h,**k))
        if 'u' in faces: s.quad(b['fl'],b['fr'],b['br'],b['bl'],sp.get('u',p)(W,Z,**k))
        if 'd' in faces: s.quad(a['bl'],a['br'],a['fr'],a['fl'],sp.get('d',p)(W,Z,**k))
    def boite(s,x0,y0,z0,x1,y1,z1,p=bois,faces='fblrud',sp={},**k): s.tronc((x0,z0,x1,z1),(x0,z0,x1,z1),y0,y1,p,faces,sp,**k)
    def extr(s,P,a0,a1,axe,p,bout=None,centre=None,saute=(),ferme=1):
        """axe x : P en (z,y), devant vers le haut puis dessus vers l'arriere ; axe z : P en (x,y), de gauche a droite par le haut"""
        pt=(lambda q,t:(t,q[1],q[0])) if axe=='x' else (lambda q,t:(q[0],q[1],t));n=len(P)
        for i in range(n if ferme else n-1):
            if i in saute: continue
            a,b=P[i],P[(i+1)%n];l=hypot(a[0]-b[0],a[1]-b[1])*2;s.quad(pt(a,a0),pt(a,a1),pt(b,a1),pt(b,a0),p(i,(a1-a0)*2,l))
        if bout:
            xs,ys=[q[0] for q in P],[q[1] for q in P];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);im=np.asarray(bout((x1-x0)*2,(y1-y0)*2).im());c=centre or (sum(xs)/n,sum(ys)/n);uv=lambda q:((q[0]-x0)/(x1-x0),1-(q[1]-y0)/(y1-y0))
            for t,sg in((a0,-1),(a1,1)):
                for i in range(0,n,2):
                    Q=[c,P[i],P[(i+1)%n],P[(i+2)%n] if i+2<=n else P[(i+1)%n]];V=np.array([pt(q,t) for q in Q],float);s.f.append((V,im,np.array([uv(q) for q in Q]),1))
    def tourne(s,x,z,y0,y1,prof,mat='bois',t=.42,lustre=.25):
        """pied tourne a six pans"""
        s.ronde([(y0+p[0]*(y1-y0),p[1]) for p in prof],(lambda o,L:[o.pose(o.a|True,t+.04+.05*np.sin(o.x*2.2)+flou(o,(5,.6),.03),mat,bord=0,ombre=0,grain=.015),[o.trait([(-o.w/2,y*o.h),(o.w/2,y*o.h)],.7,mat,t-.16,bord=0,ombre=0) for y in L[1:-1]],o][2])(O(max(8,2*pi*max(p[1] for p in prof)*2),(y1-y0)*2),[0]+[p[0] for p in prof[1:-1]]+[1]),6,(x,z))
    def plan(s,x0,y0,x1,y1,z,o): s.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),o,dbl=1)
    def ronde(s,P,o,n=8,c=(0,0),dec=.5):
        im=np.asarray(o.im());L=np.cumsum([0]+[hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(P,P[1:])]);L=L/L[-1]
        for i in range(n):
            a,b=[2*pi*(i+j+dec)/n for j in(0,1)];q=lambda t,p:(c[0]+p[1]*sin(t),p[0],c[1]+p[1]*cos(t))
            for k,(p,r) in enumerate(zip(P,P[1:])): s.f.append((np.array([q(a,p),q(b,p),q(b,r),q(a,r)]),im,np.array([(i/n,1-L[k]),((i+1)/n,1-L[k]),((i+1)/n,1-L[k+1]),(i/n,1-L[k+1])]),0))
def rendu(m,W=620,H=620,lac=32,tan_=20,fov=26,fond=(38,46,42),zoom=1.,sol=True):
    S=2;w,h=W*S,H*S;V=np.concatenate([f[0] for f in m.f]);lo,hi=V.min(0),V.max(0);c=(lo+hi)/2;R=np.linalg.norm(hi-lo)/2;d=R/sin(radians(fov/2))*1.0/zoom;a,b=radians(lac),radians(tan_)
    f=np.array([-sin(a)*cos(b),-sin(b),-cos(a)*cos(b)]);r=np.array([cos(a),0,-sin(a)]);u=np.cross(r,f);C=c-f*d;k=h/2/tan(radians(fov/2))
    # sol et ombre
    n=6;G=int(R/8)+6;T=Image.open(SOL).convert('RGB') if SOL else None
    px=32;I=Image.new('RGB',(2*G*px,2*G*px),(74,52,38))
    if T:
        T=T.crop((0,0,T.width,T.width)).resize((T.width if T.width>=32 else 32,)*2,0)
        for i in range(0,I.width,T.width):
            for j in range(0,I.height,T.width): I.paste(T,(i,j))
    Mk=Image.new('L',I.size,0);D=ImageDraw.Draw(Mk);org=(c[0],c[2]);y=min(0,lo[1])-.05 if lo[1]<3 else lo[1]
    for q,_,_,db in m.f:
        P=[(px*G+(p[0]-org[0]+(p[1]-y)*.22)/16*px,px*G+(p[2]-org[1]-(p[1]-y)*.10)/16*px) for p in q];D.polygon(P,fill=150 if db in (0,3) else 0 if db==4 else 60)
    Mk=np.asarray(Mk.filter(ImageFilter.GaussianBlur(3)))/255.;g=np.dstack([np.asarray(I)*(1-.75*Mk)[...,None]*.92,np.full(Mk.shape,255.)]).astype('uint8');e=G*16;F=m.f
    im=np.ones((h,w,3))*np.array(fond);zb=np.full((h,w),1e9);gy,gx=np.mgrid[0:h,0:w]+.5;D3=f+((gx-w/2)/k)[...,None]*r-((gy-h/2)/k)[...,None]*u;t=(y-C[1])/np.where(D3[...,1]<-1e-6,D3[...,1],-1e-6);X=C[0]+t*D3[...,0]-org[0];Z=C[2]+t*D3[...,2]-org[1]
    ii,jj=((X+e)/16*px).astype(int),((Z+e)/16*px).astype(int);Kf=(ii>=0)&(jj>=0)&(ii<g.shape[1])&(jj<g.shape[0]);nuit=np.clip(1.15-np.hypot(X,Z)/(R*2.6),0,1)[...,None];im[Kf]=(g[jj[Kf],ii[Kf],:3]*nuit[Kf]+np.array(fond)*(1-nuit[Kf]));zb[Kf]=(t*1.0)[Kf]
    if not sol: im[:]=0;zb[:]=1e9
    for q,tx,uv,db in F:
        nr=np.cross(q[1]-q[0],q[2]-q[0])+np.cross(q[2]-q[0],q[3]-q[0]);l=np.linalg.norm(nr)
        if l<1e-9: continue
        nr=nr/l;face=nr@(C-q.mean(0))
        if face<=0:
            if db in (0,3,4): continue
            nr=-nr
        sh=1. if db in (2,3,5) else .62 if db==4 else min(1,nr[0]**2*.6+nr[1]**2*(3+nr[1])/4+nr[2]**2*.8)
        if db==1: sh=max(sh,.8)
        p=q-C;z=p@f;X=w/2+k*(p@r)/z;Y=h/2-k*(p@u)/z
        if db==2: z=np.maximum(z,1e-3)
        for t in((0,1,2),(0,2,3)):
            x_,y_,z_,U=X[list(t)],Y[list(t)],z[list(t)],uv[list(t)];de=(y_[1]-y_[2])*(x_[0]-x_[2])+(x_[2]-x_[1])*(y_[0]-y_[2])
            if abs(de)<1e-9: continue
            i0,i1,j0,j1=max(0,int(x_.min())),min(w,int(x_.max())+2),max(0,int(y_.min())),min(h,int(y_.max())+2)
            if i0>=i1 or j0>=j1: continue
            gy,gx=np.mgrid[j0:j1,i0:i1]+.5;A=((y_[1]-y_[2])*(gx-x_[2])+(x_[2]-x_[1])*(gy-y_[2]))/de;B=((y_[2]-y_[0])*(gx-x_[2])+(x_[0]-x_[2])*(gy-y_[2]))/de;E=1-A-B;In=(A>=-1e-6)&(B>=-1e-6)&(E>=-1e-6)
            if not In.any(): continue
            iz=A/z_[0]+B/z_[1]+E/z_[2];zz=1/np.where(iz==0,1,iz);u_=(A*U[0,0]/z_[0]+B*U[1,0]/z_[1]+E*U[2,0]/z_[2])*zz;v_=(A*U[0,1]/z_[0]+B*U[1,1]/z_[1]+E*U[2,1]/z_[2])*zz
            c_=tx[np.clip((v_*tx.shape[0]).astype(int),0,tx.shape[0]-1),np.clip((u_*tx.shape[1]).astype(int),0,tx.shape[1]-1)];K=In&(c_[...,3]>127)&(zz<=zb[j0:j1,i0:i1]*1.000001);im[j0:j1,i0:i1][K]=c_[K][:,:3]*sh;zb[j0:j1,i0:i1][K]=zz[K]
    if not sol: return Image.fromarray(np.dstack([np.clip(im,0,255),np.where(zb<1e8,255,0)]).astype('uint8')).resize((W,H),Image.BOX)
    loin=zb>=1e8;return Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((W,H),Image.BOX)
SOL='/home/claude/ateliers1896/src/main/generated/assets/ateliers1896/textures/block/parquet.png'
rond=lambda cx,cy,rx,ry,a,b,n:[(cx+rx*cos(t),cy+ry*sin(t)) for t in np.linspace(a,b,n)]
def volute(o,cx,cy,r,mat,t=.3,sens=1):
    o.trait([(cx+sens*r*(1-i/34)*cos(1.6+i*.30),cy+r*(1-i/34)*sin(1.6+i*.30)) for i in range(32)],.8,mat,t,bord=0,ombre=0)
# ------------------------------------------------ meubles
def fauteuil():
    m=M()
    for x in(-6.2,6.2):
        for z in(-6,6): m.tronc((x-.7,z-.7,x+.7,z+.7),(x-1.1,z-1.1,x+1.1,z+1.1),0,2.6,t=.36)
    m.boite(-5,2.4,-6,5,6.6,6.6,cuir,'fbd',sp=dict(f=lambda w,h,**k:clous(cuir(w,h),1.4)))
    A=[(-4.8,2.4),(-7.4,2.4),(-7.4,8),(-8.4,9.2),(-8.5,10.7),(-7.6,12),(-6,12.3),(-4.8,11.2)]
    def bras(i,w,l): return clous(cuir(w,l),1.2) if i==1 else cuir(w,l,t=.50+(.05 if i in(4,5,6) else 0))
    def bout(w,h):
        o=cuir(w,h,t=.46);return o
    for e in(1,-1):
        P=A if e==1 else [(-x,y) for x,y in A][::-1];
        def bt(w,h,e=e):
            o=cuir(w,h,t=.47);cx=-.1*e;cy=h-4.4;o.boule(cx,cy,3.9,'cognac',0,.52,bord=1.2);volute(o,cx,cy,3.1,'cognac',.16,e);o.boule(cx,cy,.9,'or_',.4)
            for y in np.arange(1.4,cy-4.2,2.6):
                for q in(-1,1): o.boule(e*(1.0)+q*1.9,y,.85,'or_',.4,.56,ombre=.1)
            return o
        m.extr(P,-6.4,6.9,'z',(lambda i,w,l:bras(i if e==1 else {0:0}.get(i,(len(A)-1-i)%len(A)-0),w,l)) if e==1 else (lambda i,w,l:clous(cuir(w,l),l-1.2) if i==5 else cuir(w,l,t=.50+(.05 if i in(1,2,3) else 0))),bt,(-6.2*e,8.6),saute=(0,) if e==1 else (7,))
    S=[(6.9,6.6),(7.5,7.4),(7.3,8.9),(6.3,9.7),(-4,9.3)]
    m.extr(S,-4.75,4.75,'x',lambda i,w,l:cuir(w,l,t=(.46,.52,.60,.55,.5)[i]),None,ferme=0)
    D=[(-3.4,9),(-4.9,17.4),(-4.7,18.9),(-5.7,20),(-7.2,19.9),(-8,18.6),(-7.2,16.6),(-6.6,2.4)]
    m.extr(D,-6.9,6.9,'x',lambda i,w,l:capiton(w,l,y0=l-4) if i==0 else cuir(w,l,t=.56 if i in(2,3) else .46),lambda w,h:cuir(w,h,t=.46),(-5.6,12),saute=(7,))
    return m
def canape():
    m=M();F='sauge'
    for x in(-19,-6.5,6.5,19):
        for z in(-5.6,6):m.tronc((x-.5,z-.5,x+.5,z+.5),(x-1.1,z-1.1,x+1.1,z+1.1),0,4.4,t=.40)
    def ceint(w,h,**k):
        o=bois(w,h,0,.44);X=np.abs((o.x+6)%12-6);o.trait([(-w/2+2,h-1.6),(w/2-2,h-1.6)],.7,'or_',.55,ombre=0,bord=0)
        for x in(-24,0,24):
            for e in(-1,1): o.trait(pd.arc(x+e*3.4,2.8,2.4,1.5,pi/2,pi/2+e*4.4),.8,'or_',.55,bord=.3)
            o.boule(x,2.8,1.3,'or_',.4)
        return o
    m.boite(-20,4.4,-6,20,7.2,7,bois,'fblrd',sp=dict(f=ceint));m.extr([(7,7.2),(7.4,8.2),(7,9.6),(6,10.3),(-5,10)],-18.4,18.4,'x',lambda i,w,l:cuir(w,l,F,(.46,.54,.62,.56,.5)[i]),None,ferme=0)
    bos=lambda x:17.2+4.0*cos(x/20*pi)*.5+1.0*exp(-(x/6)**2);P=[(-20,7)]+[(-20,14.6)]+[(x,bos(x)) for x in np.linspace(-18.4,18.4,15)]+[(20,14.6),(20,7)]
    def dos(w,h):
        Q=[((x)*2,(y-7)*2) for x,y in P];o=capiton(w,h,F,8,9,.56,y0=h*.35);p=O(w,h);p.poly(Q,.5,'bois',bord=0,ombre=0);d=edt(np.pad(p.a,((1,0),(1,1))))[1:,1:-1]/2;B=bois(w,h,0,.44);M_=d<2.6;o.t[M_]=B.t[M_]+.12*(1.3-np.abs(d-1.3))[M_];o.m[M_]=pd.NOMS.index('bois');L=(d>2.4)&(d<3.1);o.t[L]=.55;o.m[L]=pd.NOMS.index('or_');L=(d>3.1)&(d<4);o.t[L]-=.14;return o
    m.extr(P,-7,-4.6,'z',lambda i,w,l:bois(l,w,0,.50) if False else bois(w,l,1,.5),dos,(0,11),saute=(len(P)-1,))
    o=O(20,10);o.trait([(-8,1.5),(-5,3),(-2.6,5)],1.6,'bois',.5);o.trait([(8,1.5),(5,3),(2.6,5)],1.6,'bois',.5)
    for e in(-1,1): volute(o,e*5.4,3.6,2.4,'or_',.58,e)
    for a in np.linspace(.35,pi-.35,7): o.trait([(0,2),(5*cos(a),2+6*sin(a))],1.7,'or_',.55,bord=.7)
    o.boule(0,2.2,1.6,'or_',.4);m.plan(-5,19.4,5,24.4,-4.5,o);
    A=[(-18.2,7),(-20.4,7),(-20.4,11.4),(-21.2,12.4),(-21,13.8),(-19.8,14.5),(-18.4,13.9),(-18.2,12.6)]
    for e in(1,-1):
        P2=A if e==1 else [(-x,y) for x,y in A][::-1]
        def bt(w,h,e=e): o=bois(w,h,1,.44);o.boule(-.0*e,h-3.2,2.6,'bois',.1,.5);volute(o,0,h-3.2,2.1,'or_',.5,e);return o
        m.extr(P2,-5,6.6,'z',lambda i,w,l:cuir(w,l,F,.55),bt,(-19.5*e,10.6),saute=(0,) if e==1 else (7,))
    return m
TP=[(0,.6),(.08,.9),(.14,.65),(.24,1.05),(.52,.6),(.58,1.0),(.66,.62),(.80,1.05),(1,1.0)]
def chaise():
    m=M()
    for x in(-5.4,5.4): m.tourne(x,5,0,9,TP)
    for x in(-5.2,5.2):
        m.tronc((x-.65,-7.0,x+.65,-5.7),(x-.75,-6,x+.75,-4.5),0,9,t=.42);m.tronc((x-.75,-6,x+.75,-4.5),(x-.6,-8.2,x+.6,-7),9,20.6,t=.42)
    m.tronc((-6.3,-6.2,6.3,6.3),(-6.7,-6.4,6.7,6.7),8.8,10,t=.44,faces='fblrd');m.extr([(6.3,10),(6,10.9),(4.8,11.4),(-4.6,11.2),(-5.6,10)],-6.2,6.2,'x',lambda i,w,l:clous(cuir(w,l,'vert',.5),.9) if i==0 else cuir(w,l,'vert',(.5,.6,.55,.46)[i]),lambda w,h:cuir(w,h,'vert',.46),(0,10.2),ferme=0)
    for z,y in((5,3.2),(-5.6,4.4)): m.boite(-5.2,y,z-.4,5.2,y+.9,z+.4,t=.40,faces='fbud')
    for x in(-5.3,5.3): m.boite(x-.4,5,-5.4,x+.4,5.9,5,t=.40,faces='lrud')
    P=[(-6.8,17.6),(-7,20.2),(-5,21),(-2.4,22.4),(0,22.9),(2.4,22.4),(5,21),(7,20.2),(6.8,17.6),(3,18.4),(0,18.6),(-3,18.4)]
    def cr(w,h):
        o=bois(w,h,0,.47);
        for e in(-1,1): volute(o,e*5.4,h*.55,2.3,'or_',.52,e);o.trait([(e*3,h*.45),(e*.9,h*.62)],.8,'or_',.55,bord=0)
        o.boule(0,h*.62,1.5,'or_',.4);return o
    m.extr(P,-8.4,-7.1,'z',lambda i,w,l:bois(w,l,1,.5),cr,(0,20))
    o=O(20,16);[o.tour(x,[(0,.8),(2,1),(3,.7),(7,1.25),(8,.8),(9,1.25),(13,.7),(14,1),(16,.8)],'bois',.25,.44) for x in(-7.4,-3.7,0,3.7,7.4)];m.quad((-5,10.4,-5.4),(5,10.4,-5.4),(5,18.2,-7.4),(-5,18.2,-7.4),o,dbl=1);return m
def plateau(w,h,**k):
    n=max(2,round(h/6));o=O(w,h)
    for i in range(n):
        a,b=i*h/n,(i+1)*h/n;q=bois(w,h,0,.50+RG.uniform(-.05,.05),'chene',0);K=(o.y>=a)&(o.y<b);o.t[K]=q.t[K]+(.10*(o.y>b-.5)-.16*(o.y<a+.5))[K];o.m[K]=q.m[K]
    o.a|=True
    for _ in range(3): # taches d'encre et rayures
        x,y=RG.uniform(-w*.4,w*.4),RG.uniform(2,h-2);o.t[np.hypot(o.x-x,o.y-y)<RG.uniform(.6,1.4)]-=.24;o.trait([(x+4,y),(x+9,y+RG.uniform(-2,2))],.5,'chene',.38,bord=0,ombre=0)
    return biseau(o)
def treteau(m,x,z0,y1,l,e=1.):
    B=dict(mat='chene',t=.44);m.tronc((x-e,z0-l,x+e,z0+l),(x-e,z0-l+1.4,x+e,z0+l-1.4),0,1.8,**B);m.tronc((x-e*.7,z0-l*.42,x+e*.7,z0+l*.42),(x-e*.7,z0-l*.27,x+e*.7,z0+l*.27),1.8,y1*.42,faces='fblr',**B);m.tronc((x-e*.7,z0-l*.27,x+e*.7,z0+l*.27),(x-e*.7,z0-l*.5,x+e*.7,z0+l*.5),y1*.42,y1-1.5,faces='fblr',**B);m.tronc((x-e,z0-l*.72,x+e,z0+l*.72),(x-e,z0-l*.86,x+e,z0+l*.86),y1-1.5,y1,**B)
def table():
    m=M();C=dict(mat='chene');m.boite(-16,14.4,-12,16,16,1,bois,sp=dict(u=plateau),t=.48,**C)
    for x in(-12.5,12.5):treteau(m,x,-5.5,14.4,5.8);treteau(m,x,9.5,7.4,3.2,.8)
    m.boite(-11.8,4.2,-6,11.8,5.8,-5,t=.44,faces='fbud',**C);m.boite(-15.5,7.4,6.6,15.5,8.6,12.4,bois,sp=dict(u=plateau),t=.48,**C);m.boite(-12,2.6,9.1,12,3.8,9.9,t=.42,faces='fbud',**C)
    for x in(-13.8,13.8): m.tronc((x-.4,-6.3,x+.4,-4.7),(x-.4,-6,x+.4,-5),3.6,6.4,t=.52,**C)
    return m
def lit():
    m=M();PO=[(0,1.45),(.06,1.0),(.16,1.6),(.32,.85),(.37,1.3),(.42,.85),(.62,1.3),(.84,.75),(.90,1.2),(1,1.1)]
    for x in(-15,15):
        for z in(-17,17): m.boite(x-1.7,0,z-1.7,x+1.7,11,z+1.7,lambda w,h,**k:moulure(bois(w,h,1,.42),-w/2+1,4,w/2-1,h-1.5,0),'fblru');m.tourne(x,z,11,35,PO,lustre=.2)
    for x in(-15,15): m.boite(x-.8,4.4,-15.3,x+.8,8.6,15.3,lambda w,h,**k:moulure(bois(w,h,0,.44),-w/2+2,1.5,w/2-2,h-1.5) if h<12 and w>12 else bois(w,h),'lru')
    m.boite(-13.3,4.4,16.3,13.3,9.4,17.6,bois,'fbu',sp=dict(f=lambda w,h,**k:moulure(moulure(bois(w,h,0,.44),-w/2+2,1.6,-1,h-1.6),1,1.6,w/2-2,h-1.6)))
    def tete(w,h,**k):
        o=bois(w,h,0,.42)
        for i in range(3):
            x=(i-1)*w/3;moulure(o,x-w/6+1.2,16,x+w/6-1.2,h-2)
            for e in(-1,1):
                for f in(-1,1): volute(o,x+e*2.6,h*.68+f*3.8,1.9,'or_',.5,e)
            o.boule(x,h*.68,1.5,'or_',.4,.5)
        return o
    m.boite(-13.3,4.4,-17.6,13.3,27,-16.2,bois,'fblru',sp=dict(f=tete,b=lambda w,h,**k:bois(w,h,0)))
    m.boite(-13.6,7,-16.2,13.6,11.4,16.2,lambda w,h,**k:cuir(w,h,'ivoire',.62),'fblr')
    def cv(w,h,**k): return damas(w,h,'rouge',.46)
    def bordc(w,h,**k): return frange(damas(w,h,'rouge',.42),3)
    m.extr([(-7,11.4),(-7,12.2)],0,0.01,'x',lambda *a:cuir(2,2),None,ferme=0);m.f.pop()
    # couverture : dessus bombe et retombees
    m.tronc((-14,-6,14,16.6),(-12.6,-6,12.6,15.4),11.2,12.6,cv,'flru');
    for e in(-1,1): m.quad(*[(e*14.2,y,z) for y,z in(((5.6,16.4),(5.6,-6),(11.3,-6),(11.3,16.4)) if e>0 else ((5.6,-6),(5.6,16.4),(11.3,16.4),(11.3,-6)))],bordc(45,11.4),dbl=1)
    m.tronc((-14.1,-9.6,14.1,-5.6),(-12.8,-9.4,12.8,-5.8),11.3,13,lambda w,h,**k:cuir(w,h,'ivoire',.74),'fblru')
    for x in(-6.4,6.4): m.extr([(-9.8,11.4),(-9.2,13),(-11,14.6),(-14,15),(-15.8,13.8),(-16,11.4)],x-5.6,x+5.6,'x',lambda i,w,l:cuir(w,l,'ivoire',(.66,.8,.84,.74,.6,.5)[i]),lambda w,h:cuir(w,h,'ivoire',.62),(-13,12.6))
    # ciel de lit
    def frise(w,h,**k):
        o=bois(w,h,0,.44);o.trait([(-w/2,1),(w/2,1)],.8,'or_',.52,bord=0,ombre=0);o.trait([(-w/2,h-1),(w/2,h-1)],.8,'or_',.6,bord=0,ombre=0)
        for x in np.arange(-w/2+4,w/2-2,8): o.trait([(x-3.2+i*.4,h/2+1.5*sin(i*.79)) for i in range(17)],.75,'or_',.48,bord=.3);o.boule(x,h/2,.8,'or_',.3)
        return o
    m.tronc((-16.2,-18.2,16.2,18.2),(-16.4,-18.4,16.4,18.4),35,38.6,frise,'fblrd',sp=dict(d=lambda w,h,**k:damas(w,h,'rouge',.4)));m.tronc((-16.4,-18.4,16.4,18.4),(-18,-20,18,20),38.6,40.4,faces='fblr',t=.52);m.boite(-18,40.4,-20,18,41.2,20,faces='fblru',t=.56)
    def lamb(w):
        o=O(w,11);n=round(w/14);l=w/n;X=(o.x+w/2)%l/l;y=3.2+3.6*(np.abs(2*X-1))**2;o.pose(o.y>y,.50+.10*np.cos(X*2*pi*2+(o.y-y)*.35)+.05*np.cos((o.y-y)*1.7),'rouge',bord=.4);o.pose((o.y<=y)&(o.y>y-2.2)&(np.floor(o.x*1.0)%2==0),.56,'or_',bord=0,ombre=0);o.pose((np.abs(o.y-y-.5)<.55),.6,'or_',bord=.4,ombre=.1);return o
    m.plan(-15.5,30,15.5,35.2,17.2,lamb(62));[m.quad((x,30,17),(x,30,-17),(x,35.2,-17),(x,35.2,17),lamb(68),dbl=1) for x in(-15.4,15.4)]
    def rid(g):
        o=O(18,46);k=17/46.;ye=16;L=np.where(o.y>ye,5+12*((o.y-ye)/30)**1.7,5+5*((ye-o.y)/16)**.8);X=(o.x+9 if g else 9-o.x);u=X/L;o.pose((X<L)&(o.y>1),.46+.15*np.cos(u*pi*5.2+.4)+.06*np.cos(u*pi*11)-.10*(o.y>40),'rouge',bord=.6);o.pose((X<L)&(o.y<2.6),.56,'or_',bord=.3);o.pose((X<5.8)&(np.abs(o.y-ye)<1.1),.6,'or_',bord=1);o.trait([(-6 if g else 6,ye),(-5.4 if g else 5.4,ye-5)],1.2,'or_',.55);return o
    for x in(-15.2,15.2):
        for z,g in((16.4,1),(-16.4,0)):
            z2=z-9*(1 if g else -1);q=((x,9,z),(x,9,z2),(x,33,z2),(x,33,z));o=rid(1);m.quad(*q,o,dbl=1)
    return m
def armoire():
    m=M();m.tronc((-16.4,-7,16.4,7.4),(-16.4,-7,16.4,7.4),0,2,t=.40,faces='fblr');m.tronc((-16.4,-7,16.4,7.4),(-15.4,-7,15.4,6.4),2,3.2,t=.48,faces='fblr')
    def porte(o,cx,y0,w,h):
        moulure(o,cx-w/2,y0,cx+w/2,y0+h,0);x0,x1=cx-w/2+2.6,cx+w/2-2.6;o.rect(x0,y0+3,x1,y0+h-2.6,.20,'bois',bord=0,ombre=0)
        for s in(-1,1): # deux lancettes
            c=cx+s*(x1-x0)/4;r=(x1-x0)/4-.5;yb,yt=y0+4,y0+h*.70;ogi=[(c-r,yb),(c-r,yt)]+[(c+r-2*r*cos(t),yt+2*r*sin(t)) for t in np.linspace(0,pi/3,8)]+[(c-r+2*r*cos(t),yt+2*r*sin(t)) for t in np.linspace(pi/3,0,8)]+[(c+r,yb)]
            K=o.poly(ogi,.42,'bois',bord=0,ombre=0,grain=0);g=gaussian_filter(RG.normal(0,1,o.t.shape),(5,.5));o.t[K]+=(.05*np.sin(o.x*2)+.13*g)[K];o.trait(ogi+[ogi[0]],1.1,'bois',.58,rel=.16);o.trait(ogi[1:-1],.5,'or_',.58,bord=0,ombre=0)
            o.trait([(c,yb),(c,yt+1)],.8,'bois',.54);o.trait(pd.arc(c,yt+1.6,r*.55,r*.55,0,2*pi),.8,'bois',.58)
        o.trait(pd.arc(cx,y0+h-7.2,2.7,2.7,0,2*pi),1.1,'bois',.58);[o.boule(cx+1.2*cos(a),y0+h-7.2+1.2*sin(a),.9,'or_',.3,.5,ombre=0) for a in np.arange(4)*pi/2]
    def face(w,h,**k):
        o=bois(w,h,1,.43);d=(w/2-5)/1
        for s in(-1,1):
            porte(o,s*(w/4-1),17,w/2-4,h-18.5);moulure(o,s*(w/4-1)-(w/4-2),2,s*(w/4-1)+(w/4-2),14.6);x=s*(w/4-1);o.trait(pd.arc(x,8.6,2,1.7,pi,2*pi),1,'or_',.6);[o.boule(x+e*2,8.8,.9,'or_',.4) for e in(-1,1)]
            for y in(23,h-8): o.rect(s*(w/2-1.6)-.8,y,s*(w/2-1.6)+.8,y+4,.56,'or_')
        o.rect(-.5,16.6,.5,h-1,.16,'bois',bord=0,ombre=0);o.rect(1,h*.5,2.6,h*.5+5,.56,'or_');o.boule(1.8,h*.5+2.9,.6,'noir',0,.08,bord=0,ombre=0);o.boule(-1.9,h*.5+2.6,1,'or_',.4);return o
    cote=lambda w,h,**k:moulure(moulure(bois(w,h,1,.42),-w/2+3,3,w/2-3,h*.36,0),-w/2+3,h*.41,w/2-3,h-3,0)
    m.boite(-14.4,3.2,-7,14.4,42,5.4,bois,'fblr',sp=dict(f=face,l=cote,r=cote))
    CO=[(0,1.5),(.05,1.45),(.08,.95),(.52,1.0),(.55,1.4),(.58,1.0),(.90,.9),(.94,1.5),(1,1.5)]
    for x in(-14.4,14.4): m.tourne(x,5.4,3.2,41,CO,lustre=.15)
    m.tronc((-15.4,-7,15.4,6.6),(-15.4,-7,15.4,6.6),41,43.4,lambda w,h,**k:[o:=bois(w,h,0,.44),[o.trait([(x-2.4,.8),(x,3.6),(x+2.4,.8)],.7,'or_',.52,bord=.2) for x in np.arange(-w/2+3,w/2,5)]][0],'fblrd');m.tronc((-15.4,-7,15.4,6.6),(-17.2,-7,17.2,8.4),43.4,45.4,t=.50,faces='fblr');m.boite(-17.2,45.4,-7,17.2,46.4,8.4,t=.54,faces='fblru')
    o=O(64,20);o.rect(-31,0,31,1.6,.5,'bois')
    o.trait([(-20,1.4),(-8,5),(-2,13)],1.8,'bois',.5);o.trait([(20,1.4),(8,5),(2,13)],1.8,'bois',.5);o.trait(pd.arc(0,5,3,3,0,2*pi),1.2,'bois',.55);[o.boule(1.3*cos(a),5+1.3*sin(a),1,'or_',.3) for a in np.arange(4)*pi/2]
    for x in np.arange(-28,29,4):
        if abs(x)>21: o.trait([(x-2,1.4),(x,4),(x+2,1.4)],.9,'bois',.52)
    for x,h_ in((-30,11),(30,11),(0,19)): b=0 if x else 11;o.tour(x,[(b,1.5),(b+2,1.6),(b+2.6,1),(b+5,1.5),(b+5.6,.8),(h_,.3)],'bois' if x else 'or_',.3,.5)
    m.plan(-16,46.4,16,56.4,7.6,o);return m
def malle():
    m=M();L=13;Z=8
    for x in(-11,11):
        for z in(-6,6): m.boite(x-1.4,0,z-1.4,x+1.4,1,z+1.4,t=.34,faces='fblr')
    def cotte(w,h,**k):
        o=cuir(w,h,'cognac',.47);[o.t.__setitem__(o.bruit>1.9,o.t[o.bruit>1.9]+.1)]
        for y in(1.4,h-1.5): o.rect(-w/2,y-1.4,w/2,y+1.4,.46,'bois');clous(o,y,None,5)
        for e in(-1,1):
            o.poly([(e*w/2,0),(e*(w/2-5),0),(e*(w/2-4.4),2),(e*(w/2-2),4.4),(e*w/2,5)],.56,'or_');o.boule(e*(w/2-1.6),1.7,.8,'or_',.3,.4,ombre=0)
        return o
    def bout(w,h,**k): o=cotte(w,h);o.trait(pd.arc(0,10.4,4,2.6,pi,2*pi),1.4,'cognac',.36);[o.boule(e*4,10.6,1.2,'or_',.4) for e in(-1,1)];return o
    m.boite(-L,1,-Z,L,10,Z,cotte,'fblrd',sp=dict(l=bout,r=bout))
    P=[(Z,10),(Z,11.6),(6.6,14.2),(3.4,16),(-3.4,16),(-6.6,14.2),(-Z,11.6),(-Z,10)]
    def cou(i,w,l):
        o=cuir(w,l,'cognac',(.46,.52,.58,.56,.52,.48,.44)[i])
        if i in(0,6): o.rect(-w/2,0,w/2,l,.48,'bois');clous(o,l/2,None,5)
        for e in(-1,1): o.rect(min(e*w/2,e*(w/2-2.4)),0,max(e*w/2,e*(w/2-2.4)),l,.54,'or_',bord=.6)
        return o
    m.extr(P,-L,L,'x',cou,lambda w,h:clous(cuir(w,h,'cognac',.46),1.2,None,4),(0,12),saute=(7,))
    S=[(z*1.045,y+(.35 if y>12 else 0)) for z,y in P]
    for x in(-7.6,7.6):
        m.extr(S,x-1.3,x+1.3,'x',lambda i,w,l:clous(bois(w,l,1,.50),l/2,None,5.2),lambda w,h:bois(w,h,1,.36),(0,12),saute=(7,));m.boite(x-1.3,1,Z,x+1.3,10,Z+.36,lambda w,h,**k:[o:=bois(w,h,1,.46),o.boule(0,2,.9,'or_',.4),o.boule(0,h-2.5,.9,'or_',.4)][0],'flr')
    def ser(w,h,**k):
        o=O(w,h);o.pose(o.a|True,.52,'or_',bord=0,ombre=0,grain=.03);biseau(o);o.boule(0,h*.45,1,'noir',0,.08,bord=0,ombre=0);o.rect(-.5,1.6,.5,h*.45,.08,'noir',bord=0,ombre=0);[o.boule(a*(w/2-1),b,.6,'or_',.4,.66) for a in(-1,1) for b in(1,h-1)];return o
    m.boite(-2,7,Z,2,12,Z+.7,ser,'flrud');return m
def caisse():
    m=M()
    def pl(w,h,**k):
        o=O(w,h)
        for i in range(4):
            a,b=i*h/4,(i+1)*h/4;q=bois(w,h,0,.44+RG.uniform(-.06,.06),'chene',0);K=(o.y>=a)&(o.y<b);o.t[K]=q.t[K]+(.10*(o.y>b-.5)-.22*(o.y<a+.6))[K];o.m[K]=q.m[K]
        o.a|=True;o.t-=.05
        o.trait([(-w/2+3,3),(w/2-3,h-3)],4,'chene',.50,rel=.03,ombre=.2,bord=1)
        for a,b,c,d in((-w/2,0,-w/2+4,h),(w/2-4,0,w/2,h),(-w/2,0,w/2,4),(-w/2,h-4,w/2,h)): K=o.rect(a,b,c,d,.50,'chene',bord=1,ombre=.2);q=bois(w,h,d-b>c-a,.5,'chene',0);o.t[K]+=(q.t-.5)[K]
        for a in(-1,1):
            for y in(2,h-2):
                for e in(0,3.4): o.boule(a*(w/2-1.6-e),y,.75,'fer',.2,.36)
        return biseau(o)
    m.boite(-7.5,0,-7.5,7.5,14,7.5,pl,'fblru');return m
def chaudron():
    m=M();P=[(1.6,2.4),(2.6,4.8),(4.8,6.8),(7.6,7.5),(10.2,7),(12,6),(12.6,6.2),(13,7.2),(14,7.2),(14,6.4),(12.5,6.4)];n=8;W=88;L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+hypot(a[0]-b[0],a[1]-b[1])*2)
    o=O(W,L[-1]);v=o.y;mat='fer';o.pose(o.a|True,.44+flou(o,4,.05)+flou(o,1.2,.04)+.10*np.sin(np.clip((v-L[2])/(L[5]-L[2]),0,1)*pi),mat,bord=0,ombre=0,grain=.03)
    o.t[v<L[2]]-=.12*(1-v/L[2])[v<L[2]]
    for y in(L[4]-1,L[5]-.5): o.trait([(-W/2,y),(W/2,y)],1.1,mat,.56,ombre=.12)
    for i in range(16): o.boule(-W/2+(i+.5)*W/16,(L[4]+L[5])/2-.4,1,'cuivre',.4,.55)
    o.pose((v>L[6]),.56,mat,bord=0);o.t[(v>L[7])&(v<L[8])]+=.08;m.ronde(P,o,n)
    q=np.array([(6.6*sin(2*pi*(i+.5)/n),6.6*cos(2*pi*(i+.5)/n)) for i in range(n)]);l=O(28,28);r=np.hypot(l.x,l.y-14);l.pose(l.a|True,.44+.12*np.sin(r*.9+2*np.arctan2(l.y-14,l.x))+flou(l,2,.05),'pvert',bord=0,ombre=0)
    for x,y,s in((-5,17,2),(3,9,1.6),(6,18,1.2),(-3,8,1),(1,20,1.4),(-8,11,1.2)): l.boule(x,y,s,'pvert',.6,.6)
    m.quad((-6.4,12.7,6.4),(6.4,12.7,6.4),(6.4,12.7,-6.4),(-6.4,12.7,-6.4),[l.pose(False&l.a,0,'pvert'),[l.a.__setitem__(np.maximum(np.abs(l.x),np.abs(l.y-14))+.41*np.minimum(np.abs(l.x),np.abs(l.y-14))>13.2,False)],l][2])
    for a in(.5,.5+2*pi/3,.5+4*pi/3):
        x,z=sin(a),cos(a);m.tronc((x*7-.6,z*7-.6,x*7+.6,z*7+.6),(x*5.4-1,z*5.4-1,x*5.4+1,z*5.4+1),0,4.6,lambda w,h,**k:cuir(w,h,'fer',.42),'fblr')
    h=O(36,26);h.trait(pd.arc(0,2,15.4,22,.05,pi-.05),1.5,'fer',.5);[h.boule(e*15.2,2.2,2,'fer',.3,.5) for e in(-1,1)];c=9*sqrt(.5);m.quad((-9,11.4,0),(9,11.4,0),(9*.96,24.2,-2.4),(-9*.96,24.2,-2.4),h,dbl=1);return m
def globe():
    m=M();R=7;cy=19;n,k=12,6;W,H=84,44;o=O(W,H);u=(o.x+W/2)/W*2*pi;v=(o.y/H-.5)*pi;X,Y,Z=np.cos(v)*np.cos(u),np.sin(v),np.cos(v)*np.sin(u);f=0
    for i in range(9): a=RG.normal(0,1,3);a*=(2+i*.8)/np.linalg.norm(a);f=f+np.sin(a[0]*X+a[1]*Y+a[2]*Z+RG.uniform(0,6))/(1+i*.28)
    f/=f.std();o.pose(o.a|True,.52+flou(o,4,.05),'papier',bord=0,ombre=0);o.m[:]=pd.NOMS.index('mer');o.t+=.05
    T=o.pose(f>.0,.62+flou(o,2,.05),'ocre',bord=.4,ombre=.16);o.pose(f>.95,.5,'vert',bord=0,ombre=0,grain=.06);o.pose((np.abs(v)>1.38),.7,'papier',bord=0,ombre=0)
    G=(np.abs((u*12/(2*pi))%1-.5)>.47)|(np.abs((v*6/pi)%1)<.045);o.t[G]-=.12;m.ronde([(cy+R*sin(t),max(.01,R*cos(t))) for t in np.linspace(-pi/2,pi/2,k+1)],o,n,dec=0)
    r=O(36,36);d=np.hypot(r.x,r.y-18);r.pose((d<17.2)&(d>15),.56+.12*np.sin(np.arctan2(r.y-18,r.x)-.8)*-1,'or_',bord=.7);r.t[(np.floor(np.arctan2(r.y-18,r.x)*18)%2==0)&(d>16.2)&(d<16.9)]-=.2;a=radians(20);s=9;c=(0,cy,0)
    m.quad((-s,cy-s,0),(s,cy-s,0),(s,cy+s,0),(-s,cy+s,0),r,dbl=1)
    h=O(44,44);X_,Y_=np.abs(h.x),np.abs(h.y-22);d=np.maximum(np.maximum(X_,Y_),(X_+Y_)*.7071);K=(d<21)&(d>14.8);h.pose(K,.50+flou(h,2,.04),'bois',bord=.8);h.pose(K&(d>16)&(d<18.6),.66,'papier',bord=.3,ombre=0);h.t[K&(d>16.4)&(d<18.2)&(np.floor(np.arctan2(h.y-22,h.x)*14)%2==0)]-=.22;h.pose(K&(np.abs(d-19.2)<.4),.55,'or_',bord=0,ombre=0)
    q=11;m.quad((-q,cy,q),(q,cy,q),(q,cy,-q),(-q,cy,-q),h,dbl=1);m.ronde([(cy-1.4,10.6*1.05),(cy,10.6*1.08)],bois(88,3,0,.44),8)
    for x in(-6.6,6.6):
        for z in(-6.6,6.6): m.tourne(x,z,0,cy-.3,TP+[],t=.44)
    for e in(-1,1): w=6.6;m.quad((-w,2.6,-e*w),(w,2.6,e*w),(w,4,e*w),(-w,4,-e*w),bois(36,3,0,.42),dbl=1)
    m.tourne(0,0,3,cy-R-.2,[(0,.6),(.2,1.3),(.4,.6),(.6,1.4),(.8,.6),(1,1.6)],'or_',.5,.6);return m
L=[('Fauteuil club en cuir',fauteuil,1.05),('Canapé',canape,1.0),('Chaise',chaise,1.02),('Table et banc d\'école',table,1.0),('Lit à baldaquin',lit,1.04),('Armoire gothique',armoire,1.05),('Malle',malle,1.02),('Caisse',caisse,.95),('Chaudron',chaudron,1.1),('Globe sur pied',globe,1.08)]
if __name__=='__main__':
    q=sys.argv[1:];W=640;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',22)
    for i,(n,fn,z) in enumerate(L):
        if q and fn.__name__ not in q: continue
        m=fn();I=rendu(m,W,W,zoom=z);d=ImageDraw.Draw(I);d.text((14,W-38),f'{i+1}. {n}',font=f,fill=(246,232,196),stroke_width=3,stroke_fill=(20,12,10));I.save(f'/home/claude/dessin/mb_{fn.__name__}.png');print(n,len(m.f),'faces')
    J=Image.new('RGB',(W*4,W*3),(20,16,14))
    for i,(n,fn,z) in enumerate(L): J.paste(Image.open(f'/home/claude/dessin/mb_{fn.__name__}.png'),(i%4*W,i//4*W))
    def place(*q):
        t=M()
        for fn,x,z,a in q:
            c,n=cos(radians(a)),sin(radians(a))
            for v,i,uv,d in fn().f: t.f.append((np.stack([v[:,0]*c+v[:,2]*n+x,v[:,1],-v[:,0]*n+v[:,2]*c+z],1),i,uv,d))
        return t
    t=place((armoire,-58,-22,0),(lit,-14,-14,0),(globe,16,-20,0),(canape,48,-16,0),(malle,-14,14,0),(chaise,-46,8,40),(caisse,-66,10,15),(chaudron,-34,22,0),(fauteuil,22,16,-35),(table,58,22,0));I=rendu(t,W*2,W,lac=8,tan_=22,fov=22,zoom=1.75);d=ImageDraw.Draw(I);d.text((14,W-38),'Tous à la même échelle',font=f,fill=(246,232,196),stroke_width=3,stroke_fill=(20,12,10));J.paste(I,(W*2,W*2));I.save('/home/claude/dessin/meubles-echelle.png')
    J.save('/home/claude/dessin/meubles-essai.png')
