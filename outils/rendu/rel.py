"""Sculpteur de textures : on modele un relief fin, on l'eclaire, on le reduit a 32 px par bloc.
Resultat : une matiere (choisie par le joueur) x une clarte. Hauteurs et longueurs en pixels finaux (1/32 de bloc)."""
import numpy as np,cv2
from math import *
S=6
def lisse(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
class R:
    def __init__(s,w,h,px=32):
        s.w,s.h,s.px=w,h,px;s.W,s.H=int(round(w*px)),int(round(h*px));y,x=np.mgrid[:s.H*S,:s.W*S].astype(np.float32);s.x=(x+.5)/S;s.y=s.H-(y+.5)/S
        s.z=np.zeros(s.x.shape,np.float32);s.m=np.zeros(s.x.shape,np.int16);s.t=np.zeros(s.x.shape,bool);s.pal=[];s.k0=np.ones(s.x.shape,np.float32)
    # matieres : 0 P, 1 D, 2 F ; couleurs fixes a partir de 10
    def coul(s,c):
        c=tuple(float(v) for v in c)
        if c not in s.pal: s.pal.append(c)
        return 10+s.pal.index(c)
    def mat(s,q): return {'P':0,'D':1,'F':2}[q] if isinstance(q,str) else s.coul(q)
    def pose(s,M,z,q=None,k=None):
        s.z=np.where(M,z,s.z).astype(np.float32)
        if q is not None: s.m=np.where(M,s.mat(q),s.m)
        if k is not None: s.k0=np.where(M,k,s.k0).astype(np.float32)
    def haut(s,M,z,q=None):
        """ne garde que ce qui depasse"""
        G=M&(z>s.z);s.pose(G,z,q);return G
    def rect(s,x0,y0,x1,y1,z,q=None,b=1.5):
        d=np.minimum(np.minimum(s.x-x0,x1-s.x),np.minimum(s.y-y0,y1-s.y));s.pose(d>0,z-(b*(1-np.clip(d/b,0,1))**1.6 if b else 0),q);return d
    def dcadre(s,x0,y0,x1,y1): return np.minimum(np.minimum(s.x-x0,x1-s.x),np.minimum(s.y-y0,y1-s.y))
    def profil(s,d,P):
        """moulure : P = [(d0,z0),(d1,z1,...)], suit la distance d ; matiere facultative du troncon qui commence la"""
        for a,b in zip(P,P[1:]):
            M=(d>=a[0])&(d<b[0]);t=np.clip((d-a[0])/max(1e-6,b[0]-a[0]),0,1);f=a[3] if len(a)>3 else 'l'
            z={'l':a[1]+(b[1]-a[1])*t,'d':a[1]+(b[1]-a[1])*np.sqrt(np.clip(1-(1-t)**2,0,1)),'c':a[1]+(b[1]-a[1])*(1-np.sqrt(np.clip(1-t*t,0,1))),'b':a[1]+(max(a[1],b[1])*0+ (b[0]-a[0])/2)*np.sqrt(np.clip(1-(2*t-1)**2,0,1))}[f];s.pose(M,z,a[2] if len(a)>2 else None)
    def jonc(s,C,r,z,q=None,r1=None,plat=1.,creux=0):
        """boudin le long d'une courbe, rayon r -> r1"""
        C=np.array(C,float);n=len(C);r1=r if r1 is None else r1;L=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];d=np.full(s.x.shape,99.,np.float32);rr=np.full(s.x.shape,r,np.float32)
        x0,y0=C.min(0)-max(r,r1)-1;x1,y1=C.max(0)+max(r,r1)+1;i0,i1=max(0,int(x0*S)),min(s.W*S,int(x1*S)+1);j0,j1=max(0,int((s.H-y1)*S)),min(s.H*S,int((s.H-y0)*S)+1)
        if i0>=i1 or j0>=j1: return
        w=np.s_[j0:j1,i0:i1];X,Y=s.x[w],s.y[w];D=d[w].copy();Q=rr[w].copy()
        for i,(a,b) in enumerate(zip(C,C[1:])):
            ab=b-a;t=np.clip(((X-a[0])*ab[0]+(Y-a[1])*ab[1])/max(1e-9,ab@ab),0,1);l=np.hypot(X-a[0]-t*ab[0],Y-a[1]-t*ab[1]);u=(L[i]+t*(L[i+1]-L[i]))/L[-1];rl=r+(r1-r)*u;l=l/rl;m=l<D;D=np.where(m,l,D);Q=np.where(m,rl,Q)
        M=D<1;h=z+Q*plat*np.sqrt(np.clip(1-D*D,0,1))-(creux*np.clip(1-D*2.2,0,1) if creux else 0);G=M&(h>s.z[w]);s.z[w]=np.where(G,h,s.z[w])
        if q is not None: s.m[w]=np.where(G,s.mat(q),s.m[w])
    def boule(s,cx,cy,rx,ry,z,q=None,plat=1.):
        e=((s.x-cx)/rx)**2+((s.y-cy)/ry)**2;s.haut(e<1,z+min(rx,ry)*plat*np.sqrt(np.clip(1-e,0,1)),q)
    def fleur(s,cx,cy,r,n,z,q=None,c=None,ph=0):
        a=np.arctan2(s.y-cy,s.x-cx)+ph;d=np.hypot(s.x-cx,s.y-cy)/r;p=np.abs(np.cos(a*n/2));b=.55+.45*p**.55;M=d<b;h=z+r*.42*np.sqrt(np.clip(1-(d/b)**2*.9,0,1))*(.55+.45*p**.8)+r*.10*np.sin(np.clip(d/b,0,1)*pi);s.haut(M,h,q);s.boule(cx,cy,r*.30,r*.30,z+r*.28,c or q,.9)
    def feuille(s,x,y,l,a,w,z,q=None,courbe=0.):
        """petite feuille galbee, nervure en relief, bord souleve"""
        X,Y=s.x-x,s.y-y;u=(X*cos(a)+Y*sin(a))/l;v=(-X*sin(a)+Y*cos(a))/l-courbe*u*u;M=(u>0)&(u<1);b=w*np.clip(np.sin(pi*np.clip(u,0,1)**.8),0,1)**.9;M&=np.abs(v)<b;t=np.abs(v)/np.maximum(b,1e-4);s.haut(M,z+l*.10*(1-.75*(t-.55)**2*2)+l*.06*(t<.14)+l*.05*u,q)
    def rinceau(s,x0,y0,x1,y1,z,q=None,r=1.3,mir=1,f=None):
        """tige ondulante, volutes et feuilles, d'un bout a l'autre d'une bande"""
        n=max(1,int(round((x1-x0)/(y1-y0)/1.0)));p=(x1-x0)/n;A=(y1-y0)/2;cy=(y0+y1)/2
        for i in range(n):
            g=mir*(1 if i%2 else -1);cx=x0+(i+.5)*p;R0=min(p*.44,A*.86);T=np.linspace(0,1,46);an=pi*(1 if g>0 else -1)*1.0+T*g*-4.0*pi*.78;ra=R0*(1-.80*T**.85)
            C=np.stack([cx+ra*np.cos(an)*1.0,cy+ra*np.sin(an)],1);s.jonc(C,r,z,q,r*.7);s.fleur(C[-1,0],C[-1,1],R0*.36,5,z+r*.3,f or q)
            for t,l in((.10,.62),(.26,.60),(.42,.48)):
                j=int(t*45);d=C[min(45,j+1)]-C[max(0,j-1)];a=atan2(d[1],d[0]);s.feuille(C[j,0],C[j,1],R0*l,a+g*.85,.30,z+r*.2,q,-g*.35)
            if i<n-1: s.jonc([(cx+R0*.94,cy+0),(cx+p*.5,cy+g*A*.12),(cx+p-R0*.94,cy)],r*.9,z,q)
    def perles(s,x0,x1,y,pas,r,z,q=None):
        n=int(round((x1-x0)/pas))
        for i in range(n): s.boule(x0+(i+.5)*(x1-x0)/n,y,r,r,z,q)
    def oves(s,x0,x1,y0,y1,pas,z,q=None):
        n=max(1,int(round((x1-x0)/pas)));p=(x1-x0)/n;h=y1-y0
        for i in range(n):
            c=x0+(i+.5)*p;e=((s.x-c)/(p*.42))**2+((s.y-y1)/(h*.98))**2;s.haut((e<1)&(s.y<y1)&(s.y>y0),z+1.6*np.clip(1-np.abs(e-.82)/.18,0,1),q);s.boule(c,y1-h*.40,p*.22,h*.42,z,q,1.0);s.boule(x0+i*p,y0+h*.45,p*.07,h*.4,z,q,1.6)
    def denticules(s,x0,x1,y0,y1,pas,z,q=None):
        n=int(round((x1-x0)/pas));p=(x1-x0)/n;u=((s.x-x0)%p)/p;s.pose((s.x>x0)&(s.x<x1)&(s.y>y0)&(s.y<y1)&(u>.22)&(u<.78),z,q)
    def ouvre(s,O,P,zf=0,fond=None):
        """O : ouvertures. Le reste devient un remplage mouluré : P = profil selon la distance au bord de l'ouverture"""
        s.di=cv2.distanceTransform(O.astype(np.uint8),cv2.DIST_L2,5)/S;s.de=cv2.distanceTransform((~O).astype(np.uint8),cv2.DIST_L2,5)/S;s.profil(np.where(O,-1,s.de),P)
        if fond is not None: s.pose(O,zf,fond)
    # -------- eclairage
    def clarte(s,force=1.,ref=None):
        z=cv2.GaussianBlur(s.z,(0,0),S*.16);P_=lambda a:cv2.copyMakeBorder(a,1,1,1,1,cv2.BORDER_REPLICATE);q=P_(z);gx=(q[1:-1,2:]-q[1:-1,:-2])*S/2;gy=(q[:-2,1:-1]-q[2:,1:-1])*S/2
        n=1/np.sqrt(1+(gx*.8)**2+(gy*.8)**2);Lx,Ly,Lz=-.38,.66,.65;d=(-gx*.8*Lx-gy*.8*Ly+Lz)*n/Lz
        ao=np.ones(z.shape,np.float32)
        for sg,c in((1.3,.075),(3.5,.055)):
            g=cv2.GaussianBlur(cv2.resize(z,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),sg*S/4,borderType=cv2.BORDER_REPLICATE);ao-=c*np.clip(cv2.resize(g,z.shape[::-1])-z,0,6)
        om=np.zeros(z.shape,np.float32);H,W=z.shape
        for t in(.6,1.2,2,3,4.2,5.6,7.2):   # ombre portee, vers le bas et un peu a droite
            dx,dy=int(t*.38/.76*S),int(t*S);b=cv2.copyMakeBorder(z,dy,0,dx,0,cv2.BORDER_REPLICATE)[:H,:W];om=np.maximum(om,np.clip((b-z-t*.85)*1.2,0,1)*(1-t/11))
        k=np.clip(.42+.60*np.clip(d,0,1.75),.2,1.62)*np.clip(ao,.42,1)*(1-.46*om)*s.k0;return 1+(k-1.02)*force
    def pixels(s,force=1.,crans=26):
        k=s.clarte(force);k=cv2.resize(k,(s.W,s.H),interpolation=cv2.INTER_AREA);f=cv2.GaussianBlur(k,(0,0),.9);k=np.clip(k+(k-f)*.65,.2,1.7);k=np.round(k*crans)/crans
        n=10+len(s.pal);v=np.stack([cv2.resize((s.m==i).astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_AREA) if (i<3 or i>=10) else np.zeros((s.H,s.W),np.float32) for i in range(n)]);m=v.argmax(0);tr=cv2.resize(s.t.astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_AREA)>.5;return k,m,tr
    def rendre(s,P,D=None,F=None,force=1.,grain=.03,seed=1,crans=26):
        """images de matiere (repetees) -> image finale, masque plein"""
        k,m,tr=s.pixels(force,crans);A=np.zeros((s.H,s.W,3));y,x=np.mgrid[:s.H,:s.W]
        for i,T in enumerate((P,D if D is not None else P,F if F is not None else P)):
            M=m==i;T=np.asarray(T,float);A[M]=T[y%T.shape[0],x%T.shape[1]][M]
        r=np.random.default_rng(seed).normal(0,grain,(s.H,s.W))
        for i,c in enumerate(s.pal): M=m==10+i;A[M]=(np.array(c)*(1+r)[...,None])[M]
        return np.clip(A*k[...,None],0,255).astype('uint8'),~tr
