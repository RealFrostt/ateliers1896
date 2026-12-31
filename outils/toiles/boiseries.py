"""Panneaux de mur a plat : une seule image par face, ombres et moulures peintes. Ecrit toiles3.txt et toiles/boiserie_*.png.
Rouge : clarte x 100. Vert : 0 matiere principale, 1 fond, 2 filet ; +16 la ou le fil du bois est couche."""
import sys,pathlib,numpy as np
from math import ceil
from PIL import Image
ICI=pathlib.Path(__file__).resolve().parent;R=ICI.parents[1]/'src/main/resources';S=R/'assets/ateliers1896/toiles'
y_,x_=np.mgrid[:32,:32];U=x_+.5;V=31.5-y_;LOIN=99.
# lumiere en haut a gauche. Clarte d'une pente qui regarde : haut, gauche, droite, bas
CREUX=dict(h=.56,g=.66,d=1.16,b=1.26)      # on descend vers le milieu : le bord du haut est a l'ombre
BOSSE=dict(h=1.24,g=1.12,d=.80,b=.66)      # on remonte vers le milieu
def cadre(ga,dr,ha,ba,bas=0,haut=32):
    """distance au bord du panneau, et le cote le plus proche ; un cote raccorde est loin"""
    D=np.stack([haut-V if not ha else V*0+LOIN,U if not ga else U*0+LOIN,32-U if not dr else U*0+LOIN,V-bas if not ba else V*0+LOIN]);return D.min(0),D.argmin(0),D
def cote(q,c): return np.choose(q,[c['h'],c['g'],c['d'],c['b']])
class Dessin:
    def __init__(s): s.k=np.ones((32,32));s.p=np.zeros((32,32),int)
    def met(s,z,k,p=None):
        s.k=np.where(z,k,s.k)
        if p is not None: s.p=np.where(z,p,s.p)
    def image(s):
        a=np.zeros((32,32,4),'uint8');a[...,0]=np.clip(np.round(s.k*100),0,255);a[...,1]=s.p;a[...,3]=255;return a
def montants(s,d,q,D,e,ga,dr):
    """montants debout, traverses couchees entre eux, avec leur joint"""
    tr=((q==0)|(q==3))&(d<e)&(D[1]>=e)&(D[2]>=e);s.p=np.where(tr,s.p|16,s.p)
    for i in(1,2): j=(np.abs(D[i]-e+.5)<.1)&((D[0]<e)|(D[3]<e));s.met(j,.74)
# tons du parquet et leurs prolongements ; le bois de base est au ton 5, l'image ne garde que le rapport
P_=np.array([(43,26,18),(51,31,21),(59,36,25),(71,44,30),(84,53,36),(97,62,43),(110,72,51),(123,83,60),(138,97,72)],float).mean(1);RT=P_/P_[5]
class Tons(Dessin):
    """dessin en tons entiers, comme les meubles : aplats nets, une ligne claire contre une ligne sombre"""
    def __init__(s): super().__init__();s.t=np.full((32,32),5.)
    def ton(s,z,t,p=None,couche=None):
        s.t=np.where(z,t,s.t)
        if p is not None: s.p=np.where(z,p,s.p)
        if couche is not None: s.p=np.where(z,(s.p&15)|(16 if couche else 0),s.p)
    def image(s): s.k=np.interp(s.t,np.arange(9),RT);return super().image()
def moule(s,d,q,D,ga,g=0):
    """panneau creuse : moulure de trois pixels, puis une table en relief si la place le permet. d : distance au bord de la moulure"""
    c=lambda h,g_,b,r:np.choose(q,[h,g_,r,b]).astype(float);n=np.floor(d)
    s.ton(n==0,c(7,6,3,4));s.ton(n==1,c(1,2,7,6));s.ton(n==2,c(1,2,5,4));s.ton(n>=3,4.,1);s.ton(n==3,c(1,2,4,4))
    if g: s.ton(n==3,c(2,3,4,4));s.p=np.where(n>=3,s.p|16,s.p);return
    s.ton(n>=6,np.where(U<16,4.75,5.2),1)
    if ga: s.ton((n>=6)&(U<1),3.)
    s.ton((n>=6)&(np.floor(U)==16),3.);s.ton(n==6,c(6,5.4,3,3))
def panneau(ga,dr,ha,ba):
    s=Tons();d,q,D=cadre(ga,dr,ha,ba);e=4;tr=((q==0)|(q==3))&(d<e)&(D[1]>=e)&(D[2]>=e);s.ton(tr,5.,couche=1)
    for i in(1,2): s.ton((np.floor(D[i])==e-1)&((D[0]<e)|(D[3]<e)),4.)
    s.ton((D[0]<1),6.);s.ton(D[3]<1,3.);s.ton(D[1]<1,4.);s.ton(D[2]<1,2.);moule(s,d-e,q,D,ga);return s
def incruste(ga,dr,ha,ba):
    """marqueterie : rien ne depasse. Une ligne sombre, un filet, le fond"""
    s=Dessin();d,q,D=cadre(ga,dr,ha,ba);e=6;s.met(d<1,cote(q,dict(h=1.08,g=1.04,d=.88,b=.82)));montants(s,d,q,D,e,ga,dr);s.met(d>e,1.,1);s.met((d>e)&(d<e+1),.58)
    # filet double qui se croise aux angles
    for i in range(4):
        z=(D[i]>e+2)&(D[i]<e+3)&(np.where(np.arange(4)[:,None,None]==i,LOIN,D).min(0)>e);s.met(z,1.04,2);z=(D[i]>e+3)&(D[i]<e+4)&(d>e+3);s.met(z,.80)
    return s
def lignes(s,prof,m=None):
    """bandes horizontales. prof : (bas, haut, clarte, partie), en pixels"""
    for a,b,k,p in prof: z=(V>a)&(V<b);s.met(z,k,p|(16 if p!=2 else 0))
PIED=[(0,1,.62,0),(1,5,1.,0),(5,6,1.22,0),(6,7,.74,0),(7,8,1.08,2),(8,9,.50,0)]
TETE=[(26,27,.60,0),(27,28,1.08,2),(28,29,.62,0),(29,31,1.04,0),(31,32,1.30,0)]
CIM=[8,7,6,3,5,6,4,1,1,3];SOC=[7,5,2,4,4,4,4,3,1]
def lambris(ha,ba):
    """boiserie : un panneau par bloc de large. Sur deux blocs ou plus, un petit panneau couche au-dessus du grand"""
    s=Tons();y=y_
    H=[(9,12),(23,26)] if ba and not ha else [(9,11),(21,23)] if not ha else []
    if not ba and ha: H=[(20,23)]
    P=[(12,23,1),(26,99,0)] if ba and not ha else [(11,21,1)] if not ha else [(-99,99 if ba else 20,0)]
    s.ton((U<1),3.);s.ton(U>31,1.)
    for a,b in H: z=(y>=a)&(y<b)&(U>1)&(U<31);s.ton(z,5.,couche=1)
    for a,b,g in P:
        D=np.stack([y+.5-a,U-4,28-U,b-y-.5]);d,q=D.min(0),D.argmin(0);m=Tons();moule(m,d,q,D,0,g);z=d>0;s.t=np.where(z,m.t,s.t);s.p=np.where(z,m.p,s.p)
    if not ha:
        for i,t in enumerate(CIM): s.ton((y==i)&((i<9)|(U>1)&(U<31)),t,0,1)
    if not ba:
        for i,t in enumerate(SOC): s.ton(y==23+i,t,0,1)
    return s
def encadre(ga,dr,ha,ba):
    """marbre encadre : bordure du filet, fond de la matiere principale"""
    s=Dessin();s.p[:]=0;d,q,D=cadre(ga,dr,ha,ba);s.met(d<5,1.,2);s.met(d<1,cote(q,dict(h=1.24,g=1.12,d=.86,b=.76)));s.met((d>3)&(d<4),cote(q,dict(h=.74,g=.84,d=1.10,b=1.20)));s.met((d>4)&(d<5),cote(q,dict(h=.60,g=.70,d=.98,b=1.08)))
    s.met((d>5)&(d<6),cote(q,dict(h=.52,g=.64,d=.94,b=.98)));s.met((d>6)&(d<7),cote(q,dict(h=.80,g=.86,d=.98,b=1.)));s.met(d>7,1.,1);s.met((d>7)&(d<8),cote(q,dict(h=.98,g=1.,d=1.02,b=1.06)),2);return s
def plinthe():
    s=Dessin();s.p[:]=16;lignes(s,[(0,1,.62,0),(1,14,1.,0),(14,15,.80,0),(15,16,1.22,0),(16,17,1.26,0),(17,18,.70,2),(18,19,1.12,2),(19,20,.56,0),(20,22,.86,0),(22,23,.62,0),(23,24,1.12,0)]);s.p[V>24]=0;s.k[V>24]=1.;s.met((V>31),.96);return s
def cimaise():
    s=Dessin();s.p[:]=16;s.p[V<2]=0;lignes(s,[(2,3,.70,0),(3,4,1.14,0),(4,5,.74,2),(5,6,1.14,2),(6,7,.52,0),(7,8,.78,1),(8,20,1.,1),(20,21,.62,1),(21,22,.52,0),(22,23,.80,2),(23,24,1.14,2),(24,25,.56,0),(25,27,.84,0),(27,30,1.04,0),(30,31,1.14,0),(31,32,1.32,0)])
    return s
def gothique():
    sys.path.insert(0,str(ICI.parent));import peintre;o={}
    for n,(pied,tete) in {'gothique_seul':(1,1),'gothique_0_2':(0,1),'gothique_0_1':(0,0),'gothique_0_0':(1,0),'gothique_deux_0_0':(1,0),'gothique_deux_0_1':(0,1),'gothique_long_0_1':(0,0)}.items():
        if n not in peintre.CARREAUX: continue
        s=Dessin()
        for x0,y0,x1,y1,m,k in peintre.CARREAUX[n]: s.k[32-y1:32-y0,x0:x1]=k;s.p[32-y1:32-y0,x0:x1]=m
        if pied: lignes(s,PIED)
        if tete: lignes(s,TETE);s.met((V>25)&(V<26),s.k*.72)
        o[n]=s
    return o
GO=gothique()
SETS=dict(panneau=[panneau(*[i>>b&1 for b in range(4)]) for i in range(16)],incruste=[incruste(*[i>>b&1 for b in range(4)]) for i in range(16)],lambris=[lambris(i&1,i>>1) for i in range(4)],encadre=[encadre(*[i>>b&1 for b in range(4)]) for i in range(16)],plinthe=[plinthe()],cimaise=[cimaise()],gothique=list(GO.values()))
if __name__=='__main__':
    T=[]
    for n,l in SETS.items():
        h=ceil(len(l)/16);w=16 if h>1 or len(l)==16 else len(l);g=np.zeros((h*32,w*32,4),'uint8')
        for i,s in enumerate(l): g[i//w*32:i//w*32+32,i%w*32:i%w*32+32]=s.image()
        Image.fromarray(g).save(S/f'boiserie_{n}.png');T.append(f't boiserie_{n} {w} {h} k 0')
    (R/'ateliers1896/toiles3.txt').write_text('\n'.join(T)+'\n');print(list(enumerate(GO)))
