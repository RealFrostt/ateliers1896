"""Papiers peints a feuillages courants, dessines pour le mod. Repetition tous les 3 ou 4 blocs, 64 pixels par bloc."""
import numpy as np,cv2
from bruit import hx,fbm
N=256;E=8;S=N*E                                  # dessine huit fois plus grand, puis reduit
class Papier:
    def __init__(s): s.H=np.zeros((S,S),np.uint8)
    def poly(s,P,v):
        P=np.asarray(P,float)*E
        for ox in(-S,0,S):
            for oy in(-S,0,S):
                q=P+[ox,oy]
                if q[:,0].max()<0 or q[:,0].min()>S or q[:,1].max()<0 or q[:,1].min()>S: continue
                cv2.fillPoly(s.H,[np.round(q*16).astype(np.int32)],int(v),cv2.LINE_AA,4)
    def trait(s,P,e0,e1,v=255):
        """tige dont l'epaisseur va de e0 a e1 (en pixels du jeu)"""
        P=np.asarray(P,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.c_[-d[:,1],d[:,0]]
        e=np.linspace(e0,e1,len(P))[:,None]/2;s.poly(np.r_[P+n*e,(P-n*e)[::-1]],v)
    def feuille(s,x,y,a,l,w,c=.4,v=255,nerf=True):
        t=np.linspace(0,1,22);an=a+c*t**1.6;px=x+np.cumsum(np.cos(an))*l/22;py=y+np.cumsum(np.sin(an))*l/22
        p=w*np.sin(np.pi*t**.72)**.9*.5;nx,ny=-np.sin(an),np.cos(an);s.poly(np.r_[np.c_[px+nx*p,py+ny*p],np.c_[px-nx*p,py-ny*p][::-1]],v)
        if nerf and l>8: s.trait(np.c_[px,py][3:-6],.9,.4,120)
        return px[-1],py[-1]
    def trefle(s,x,y,a,l,w):
        """feuille a trois lobes"""
        s.feuille(x+np.cos(a)*l*.12,y+np.sin(a)*l*.12,a-.85,l*.62,w*.8,-.35,215,False);s.feuille(x+np.cos(a)*l*.12,y+np.sin(a)*l*.12,a+.85,l*.62,w*.8,.35,215,False)
        s.feuille(x,y,a,l,w,.05)
    def courbe(s,x,y,a,l,c,p=1.3,n=70):
        t=np.linspace(0,1,n);an=a+c*t**p;return np.c_[x+np.cumsum(np.cos(an))*l/n,y+np.cumsum(np.sin(an))*l/n],an
    def fleur(s,x,y,r,rot=0,n=5):
        for k in range(n):
            a=rot+k*2*np.pi/n;s.poly([(x+np.cos(a)*r*.12+r*(np.cos(a)*(.12+.88*u)-np.sin(a)*w),y+np.sin(a)*r*.12+r*(np.sin(a)*(.12+.88*u)+np.cos(a)*w)) for u,w in [(0,-.08),(.35,-.36),(.72,-.38),(.92,-.18),(1.04,0),(.92,.18),(.72,.38),(.35,.36),(0,.08)]],0)
            s.poly([(x+r*(np.cos(a)*(.10+.84*u)-np.sin(a)*w),y+r*(np.sin(a)*(.10+.84*u)+np.cos(a)*w)) for u,w in [(0,-.05),(.35,-.26),(.72,-.29),(.92,-.14),(1.04,0),(.92,.14),(.72,.29),(.35,.26),(0,.05)]],255)
        for q,v in((.34,0),(.24,255)): s.poly([(x+np.cos(b)*r*q,y+np.sin(b)*r*q) for b in np.linspace(0,6.283,24)],v)
    def rose(s,x,y,r,rot=0):
        f=lambda R,fr,ph,v:s.poly([(x+np.cos(q)*R*(1+.10*np.cos(fr*q+ph)),y+np.sin(q)*R*(1+.10*np.cos(fr*q+ph))) for q in np.linspace(0,6.283,80)],v)
        for R,fr,ph,v in((1.12,6,0,0),(1.0,6,0,255),(.76,5,.9,60),(.66,5,.9,235),(.46,4,.3,60),(.37,4,.3,255),(.18,3,0,70)): f(r*R,fr,ph+rot,v)
    def acanthe(s,x,y,a,l,c,ep,lf,nb=9,p=1.5):
        """grande volute garnie de feuilles recourbees"""
        P,an=s.courbe(x,y,a,l,c,p,120);sg=np.sign(c)
        for k in range(nb,-1,-1):
            q=.06+.80*k/nb;i=int(q*119);L=lf*np.sin(np.pi*min(1,.22+q*.80))**.8
            s.feuille(P[i,0],P[i,1],an[i]-sg*.35,L*1.05,L*.31,-sg*1.9,255,False)
            if k%2==0: s.feuille(P[i,0],P[i,1],an[i]+sg*.45,L*.62,L*.26,sg*1.5,215,False)
        s.trait(P,ep+1.6,1.6,0);s.trait(P,ep,1.0,255);x,y=P[-1];s.poly([(x+np.cos(b)*ep*.62,y+np.sin(b)*ep*.62) for b in np.linspace(0,6.283,20)],255);return P,an
    def garnir(s,vide,taille,seed=3):
        """un petit brin fleuri dans chaque vide, du plus grand au plus petit"""
        r=np.random.default_rng(seed)
        for _ in range(60):
            t=np.tile((cv2.resize(s.H,(N,N),interpolation=cv2.INTER_AREA)<70).astype(np.uint8),(3,3));d=cv2.distanceTransform(t,cv2.DIST_L2,5)[N:2*N,N:2*N]
            i=int(d.argmax());y,x=divmod(i,N);m=d[y,x]
            if m<vide: break
            l=min(m*1.35,taille);a=-1.57+r.uniform(-.7,.7);c=r.choice([-1,1])*1.1
            P,an=s.courbe(x-np.cos(a+c*.4)*l*.62,y-np.sin(a+c*.4)*l*.62,a,l,c,1.2);s.trait(P,1.4,1.2);u=l/16
            for q in(16,38):
                for sg in(1,-1): s.feuille(P[q,0],P[q,1],an[q]+sg*.85,7.5*u,3.6*u,sg*.4,235 if sg>0 else 215,False)
            s.fleur(P[-1,0],P[-1,1],5.6*u,a) if r.random()<.5 else s.trefle(P[-1,0],P[-1,1],an[-1],8.5*u,4.4*u)
    def rendre(s,fond,ors,seuil=.30,n=N):
        """n : pixels pour tout le motif. 192 = trois blocs au lieu de quatre"""
        h=cv2.resize(s.H,(n,n),interpolation=cv2.INTER_AREA).astype(float)/255;f=np.array([hx(c) for c in fond]);o=np.array([hx(c) for c in ors])
        b=np.clip((.5+(fbm(610,20,20,4,n)-.5)*1.5)*len(f),0,len(f)-1).astype(int);im=f[b];m=h>seuil
        v=np.clip((h-seuil)/(.92-seuil),0,1)*(len(o)-1)+(fbm(620,60,60,2,n)-.5)*1.1;im[m]=o[np.clip(np.round(v),0,len(o)-1).astype(int)][m];return im
def rinceaux(fond,ors,gf=1.0,seed=4,n=N):
    """tiges grimpantes, petites feuilles et fleurs : tout le mur est couvert"""
    s=Papier();r=np.random.default_rng(seed);cols=3 if gf<1.2 else 2;W=N/cols;nb=6 if gf<1.2 else 4;H=N/nb
    X=lambda k,y:k*W+W/2+np.sin(2*np.pi*(y/N*(nb//2))+k*2.1)*W*.10
    tete=[]
    for k in range(cols):
        yy=np.linspace(0,N,400);s.trait(np.c_[X(k,yy),yy],1.7*gf**.5,1.7*gf**.5)
        dec=k*H*.47
        for b in range(nb):
            m=1 if b%2 else -1;y=(b*H+dec);x=X(k,y%N);l=W*r.uniform(.98,1.12)
            A=lambda a:a if m>0 else np.pi-a
            P,an=s.courbe(x,y,A(-1.15),l,m*r.uniform(3.3,4.0),1.75);s.trait(P,1.7*gf**.5,1.3)
            for q in range(6):
                i=int((.20+.66*q/6)*69);L=(12-q*.9)*gf
                for sg in(1,-1): s.feuille(P[i,0],P[i,1],an[i]+sg*.85,L,L*.44,sg*-.5 if q%2 else sg*.5,255 if sg>0 else 215,False)
            tete.append((P[-1],r.uniform(0,6)))
            # rameau court oppose, termine par une feuille trilobee
            y2=y-H*.42;x2=X(k,y2%N);P,an=s.courbe(x2,y2,np.pi+1.0 if m>0 else -1.0,W*.34,-m*.9,1.2);s.trait(P,1.5,1.2)
            for q in range(2):
                i=int((.35+.3*q)*69)
                for sg in(1,-1): s.feuille(P[i,0],P[i,1],an[i]+sg*.8,7*gf,3.1*gf,sg*.4,235,False)
            s.trefle(P[-1,0],P[-1,1],an[-1],14*gf,6.6*gf)
            for q in(.2,.62):                             # folioles sur la tige
                y3=y-H*q;s.feuille(X(k,y3%N),y3,-np.pi/2+m*.75,8*gf,3.4*gf,m*.5,235,False)
    for (x,y),a in tete: s.fleur(x,y,9.4*gf,a)
    s.garnir(11.5*gf**.5,17*gf);return s.rendre(fond,ors,n=n)
def arabesques(fond,ors):
    """volutes d'acanthe qui se repondent, roses et boutons"""
    s=Papier();z=.80
    for ox,oy,m in((58,0,1),(58,128,1),(186,64,-1),(186,192,-1)):
        A=lambda a:a if m>0 else np.pi-a
        x0,y0=ox-m*30,oy+92
        s.acanthe(x0,y0,A(1.75),92*z,m*4.4,3.6,21*z,9,1.3)                     # volute basse
        P,an=s.acanthe(x0,y0,A(-1.25),205*z,m*5.7,4.6,34*z,13,1.75)             # grande volute
        i=46;s.acanthe(P[i,0],P[i,1],an[i]-m*.55,112*z,-m*5.0,3.4,23*z,9,1.4)
        i=18;s.acanthe(P[i,0],P[i,1],an[i]-m*.75,74*z,-m*4.6,3.0,18*z,7,1.3)
        x,y=P[-1];s.rose(x,y,11.5,.4)                                           # rose au coeur
        x,y=ox+m*56,oy+112;Q,an=s.courbe(x,y,A(-1.9),40,m*.9,1.1);s.trait(Q,1.6,1.4)
        for q in(8,24,42):
            for sg in(1,-1): s.feuille(Q[q,0],Q[q,1],an[q]+sg*.8,12,5.6,sg*.4,235)
        s.trefle(Q[-1,0],Q[-1,1],an[-1],15,8)
    s.garnir(12.5,24);return s.rendre(fond,ors,n=192)
def tous():
    return {'papier_bleu':rinceaux(['#12303d','#153543','#183b4a','#1c4252'],['#6d5d35','#8d7a44','#a88f50','#bda35f','#cdb36f']),
     'papier_rouge':rinceaux(['#430f12','#4e1216','#58161a','#641b1f'],['#7a5230','#9a6f3c','#b48a4b','#c9a05c','#dab774'],1.5,9,192),
     'papier_noir':arabesques(['#17150f','#1d1a13','#242018','#2b271d'],['#5a5130','#7d713e','#9a8c4d','#b0a05c','#c4b56f'])}
