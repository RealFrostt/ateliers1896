"""Cinquieme planche : lampes refaites d'apres les images de reference (bougies en gros pixels sur fer noir, abat-jour allume, lanterne ouvragee, reverbere).
Tout est dessine pixel par pixel ici ; deux pixels par unite pour la cire et les flammes, quatre pour le metal et les ajours."""
import sys,cv2
import numpy as np
from math import *
from PIL import Image,ImageFilter
import mb,mj
from mb import M
from mj import place,paroi,titre,charge
from dd import canape_
H=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],float)
FER=H('0e1013 16191d 20242a 2c3138 3b424a 525a63 78818a');LAI=H('24160a 3c2712 5a3c1b 7d5727 a37836 c99d4e ecca80');CUI=H('26120b 43200f 6a3418 91502a b56f3e d6965c f0bf8a');ARG=H('1e2024 303339 474c52 636a70 838a8e a6abab ced1cc');VER=H('0a1c13 10291b 183b27 214f35 2e6645 4a8860 8fc096')
UV=np.array([(0,1),(1,1),(1,0),(0,0)],float);R0=np.random.default_rng(4)
def rgba(a): return np.dstack([np.clip(a,0,255).astype('uint8'),np.full(a.shape[:2],255,'uint8')])
def q(m,p,im,d=0): m.f.append((np.array(p,float),im,UV.copy(),d))
def metal(w,h,r,t=3.,haut=1):
    """plaque de metal : lumiere en haut a gauche, ombre en bas a droite, quelques pixels d'usure"""
    w,h=max(1,int(round(w))),max(1,int(round(h)));y,x=np.mgrid[:h,:w];k=np.full((h,w),float(t));k+=np.where(x==0,1.,0)-np.where(x==w-1,1.,0)
    if h>1: k+=np.where(y==0,1.2*haut,0)-np.where(y==h-1,.8,0)
    if w*h>10: g=R0.random((h,w));k+=np.where(g>.88,.9,np.where(g<.12,-.9,0))
    return rgba(r[np.clip(np.round(k),0,6).astype(int)])
def boite(m,x0,y0,z0,x1,y1,z1,r=FER,t=3.,dessous=0,f=None,d=0,dessus=1):
    F=f or (lambda w,h,c:metal(w,h,r,t+{'u':1,'d':-1.5}.get(c,0)));w,h,p=(x1-x0)*4,(y1-y0)*4,(z1-z0)*4
    q(m,[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],F(w,h,'f'),d);q(m,[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],F(w,h,'b'),d);q(m,[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],F(p,h,'l'),d);q(m,[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],F(p,h,'r'),d)
    if dessus: q(m,[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],F(w,p,'u'),d)
    if dessous: q(m,[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],F(w,p,'d'),d)
def bloc(m,x,y,z,r,h,mat=FER,t=3.,**k): boite(m,x-r,y,z-r,x+r,y+h,z+r,mat,t,**k)
def tour(m,x,z,L,n=8,mat=LAI,t=3.,f=None,d=0,chap=1,ph=.5):
    """solide a n pans : L = [(y, rayon)]"""
    P=lambda i,y,r:(x+r*sin(2*pi*(i+ph)/n),y,z+r*cos(2*pi*(i+ph)/n))
    for (y0,r0),(y1,r1) in zip(L,L[1:]):
        for i in range(n):
            w=max(1,2*max(r0,r1)*sin(pi/n)*4);h=max(1,hypot(y1-y0,r1-r0)*4);a=2*pi*(i+ph+.5)/n;im=f(i,w,h) if f else metal(w,h,mat,t+.8*(cos(a+.7))+(1 if r1<r0 else -.6 if r1>r0 else 0));q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],im,d)
    if chap and L[-1][1]>.3:
        y,r=L[-1]
        for i in range(0,n//2-1): q(m,[P(i,y,r),P(i+1,y,r),P(n-2-i,y,r),P(n-1-i,y,r)],metal(max(1,r*4),max(1,r*2),mat,t+1),d)
# ------------------------------------------------ feu et cire
FL={'.':None,'r':'b8321a','o':'ef7d1a','y':'ffc52e','j':'ffe066','w':'fff6c2'}
def sprite(L,P,k=1):
    a=np.zeros((len(L),len(L[0]),4),'uint8')
    for y,l in enumerate(L):
        for x,c in enumerate(l):
            if P.get(c): a[y,x]=(*[int(P[c][i:i+2],16) for i in(0,2,4)],255)
    return a.repeat(k,0).repeat(k,1)
FLAMMES=['..r.. ..r.. .ro.. .oo.. .oyr. .yyo. .jwy. ..w..'.split(),'..... ..r.. ..o.. .roo. .oyo. .yjo. .jwy. ..w..'.split(),'..... .r... .or.. .oo.. .oyo. .yyo. .yww. ..w..'.split()]
def flamme(m,x,y,z,n=0,k=1.):
    im=sprite(FLAMMES[n%3],FL);w,h=1.25*k,4*k
    for a in(pi/4,-pi/4): c,s=cos(a)*w,sin(a)*w;q(m,[(x-c,y-.1,z-s),(x+c,y-.1,z+s),(x+c,y+h,z+s),(x-c,y+h,z-s)],im,5)
CIR=H('7a4c20 aa7636 cc9c50 e2ba72 f0d294 f8e4b4 fdf2d0')
def cire(m,x,y,z,h,r=1.,n=0):
    """cire eclairee par sa flamme : claire en haut, ambree en bas, une coulure"""
    def f(w,hh,c):
        w,hh=max(1,int(round(w/2))),max(1,int(round(hh/2)));yy,xx=np.mgrid[:hh,:w]
        if c=='u': k=np.full((hh,w),5.6);k[(yy==hh//2)&(xx==w//2)]=2
        else:
            k=6-3.9*(yy/max(1,hh-1))**.8+np.where(xx==0,.4,0)-np.where(xx==w-1,.7,0);g=np.random.default_rng(int(n*7+ord(c)));u=g.integers(0,w);l=g.integers(1,max(2,hh//2+1));k[:l,u]+=1.1
        return rgba(CIR[np.clip(np.round(k),0,6).astype(int)])
    boite(m,x-r,y,z-r,x+r,y+h,z+r,f=f,d=3);flamme(m,x,y+h,z,n)
def bobeche(m,x,y,z,h,r=1.,mat=FER,n=0,pied=2.6):
    """porte-bougie de fer en gradins, puis la bougie"""
    bloc(m,x,y,z,.8,pied*.45,mat,3);bloc(m,x,y+pied*.45,z,1.25,pied*.25,mat,3.6);bloc(m,x,y+pied*.7,z,.8,pied*.3,mat,3);bloc(m,x,y+pied,z,1.9,.75,mat,3.4,dessous=1);bloc(m,x,y+pied+.75,z,1.35,.6,mat,4);cire(m,x,y+pied+1.35,z,h,r,n)
# ------------------------------------------------ ferronnerie decoupee
def fer_plat(w,h,traits,mat=FER,e=2.6,t=3.,points=()):
    """traits en unites, origine en bas a gauche ; image de 4 px par unite, arete claire en haut a gauche"""
    W,Hh=int(round(w*4)),int(round(h*4));k=8;a=np.zeros((Hh*k,W*k),'uint8')
    for l,ep in [(l,ep) for l,ep in traits]: cv2.polylines(a,[np.round(np.array([(x*4*k,(h-y)*4*k) for x,y in l])).astype('int32')],False,255,int(ep*k),cv2.LINE_AA)
    for x,y,r in points: cv2.circle(a,(int(x*4*k),int((h-y)*4*k)),int(r*4*k),255,-1)
    b=cv2.resize(a,(W,Hh),interpolation=cv2.INTER_AREA)>118;p=np.pad(b,1);s=np.full((Hh,W),float(t));s+=np.where(b&~p[:-2,1:-1],1.6,0)+np.where(b&~p[1:-1,:-2],.8,0)-np.where(b&~p[2:,1:-1],1.2,0)-np.where(b&~p[1:-1,2:],.7,0);im=rgba(mat[np.clip(np.round(s),0,6).astype(int)]);im[~b]=0;return im
def spirale(cx,cy,r,a0,tours,s=1,fin=.18): n=int(26*tours);return [(cx+r*(1-(1-fin)*i/n)*cos(a0+s*2*pi*tours*i/n),cy+r*(1-(1-fin)*i/n)*sin(a0+s*2*pi*tours*i/n)) for i in range(n+1)]
def courbe(*p,n=24):
    p=np.array(p,float);o=[]
    for t in np.linspace(0,1,n):
        c=p.copy()
        while len(c)>1: c=c[:-1]*(1-t)+c[1:]*t
        o.append(tuple(c[0]))
    return o
def chaine(m,x,y0,y1,z):
    n=max(2,int((y1-y0)*4));y,_=np.mgrid[:n,:3];M_=[['.a.','a.b','a.b','.b.','.a.','.b.'][i%6] for i in range(n)];im=sprite(M_,{'a':'6d747c','b':'2c3138'})
    for a in(pi/4,-pi/4): c,s=cos(a)*.375,sin(a)*.375;q(m,[(x-c,y0,z-s),(x+c,y0,z+s),(x+c,y1,z+s),(x-c,y1,z-s)],im,5)
# ------------------------------------------------ verre allume
FEU=H('8c4a14 c47a24 eaa63c fccb62 ffe594 fff6cc fffdf2')
def vitre(w,h,mat=FER,orne=1,croix=0):
    """carreau lumineux dans son cadre : dentelle de fer en haut"""
    w,h=max(4,int(round(w))),max(4,int(round(h)));y,x=np.mgrid[:h,:w];u=(x-(w-1)/2)/(w/2);v=(y-(h-1)*.56)/(h/2);k=6.4-3.*np.hypot(u,v)**1.5;im=rgba(FEU[np.clip(np.round(k),0,6).astype(int)]);f=(x==0)|(x==w-1)|(y==0)|(y==h-1);b=mat[3].astype('uint8');c=mat[5].astype('uint8')
    if orne:
        d=np.abs(x-(w-1)/2);bas=1+np.where(d<1,4.4,np.where(d<w*.27,1.5,np.where(d<w*.36,3.4,1)))*(h/28)
        f|=y<=bas;f&=~((np.abs(d-w*.2)<1)&(np.abs(y-1.4)<.8))
    if croix: f|=np.abs(x-(w-1)/2)<.6;f|=np.abs(y-h*.42)<.6
    im[f,:3]=b;g=f&((y==0)|(x==0));im[g,:3]=c;return im
def lanterne(m,x,y,z,mat=FER,r0=2.2,r1=3.1,h=7.,pend=1):
    P=lambda i,r,Y:(x+r*[-1,1,1,-1][i%4],Y,z+r*[1,1,-1,-1][i%4])
    if pend:                                                   # culot et chainettes
        tour(m,x,z,[(y-3.6,.1),(y-3.1,.55),(y-2.6,.3),(y-1.9,.7),(y-1.2,.4),(y-.1,r0)],4,mat,3,chap=0);im=fer_plat(8,4,[(courbe((.6,4),(1.6,.2),(4,1.4)),1.7),(courbe((7.4,4),(6.4,.2),(4,1.4)),1.7)],mat,points=[(.7,3.2,.35),(7.3,3.2,.35)])
        for a in(pi/4,-pi/4): c,s=cos(a)*4,sin(a)*4;q(m,[(x-c,y-3.3,z-s),(x+c,y-3.3,z+s),(x+c,y+.7,z+s),(x-c,y+.7,z-s)],im,5)
    bloc(m,x,y,z,r0+.45,.7,mat,3.4,dessous=1);Y=y+.7
    for i in range(4): q(m,[P(i,r0,Y),P(i+1,r0,Y),P(i+1,r1,Y+h),P(i,r1,Y+h)],vitre((r0+r1)*4,h*4,mat),3)
    for i in range(4): a,b=P(i,r0,Y),P(i,r1,Y+h);e=.38;q(m,[(a[0]-e,a[1],a[2]),(a[0]+e,a[1],a[2]),(b[0]+e,b[1],b[2]),(b[0]-e,b[1],b[2])],metal(3,h*4,mat,3.6),5);q(m,[(a[0],a[1],a[2]-e),(a[0],a[1],a[2]+e),(b[0],b[1],b[2]+e),(b[0],b[1],b[2]-e)],metal(3,h*4,mat,3),5)
    T=Y+h;bloc(m,x,T,z,r1+.9,.65,mat,3.6,dessous=1);tour(m,x,z,[(T+.65,(r1+.5)*1.414),(T+1.7,(r1-.5)*1.414),(T+2.5,1.5*1.414)],4,mat,3.4,chap=0)
    g=sprite(['a.a.a.a.a.a','abababababa','bbbbbbbbbbb','c.c.c.c.c.c','bbbbbbbbbbb'],{'a':'78818a','b':'3b424a','c':'20242a'})
    for i in range(4): q(m,[P(i,1.5,T+2.5),P(i+1,1.5,T+2.5),P(i+1,1.5,T+3.8),P(i,1.5,T+3.8)],g,5)
    tour(m,x,z,[(T+2.5,1.6),(T+4,.9),(T+4.6,.45),(T+5.1,.65),(T+5.7,.1)],4,mat,4,chap=0);return T+5.4
def l_potence():
    m=M();t=lanterne(m,0,1.4,2.4,r0=1.9,r1=2.7,h=6);w,h=13,13;L=[([(0,11.6),(13,11.9)],3.4),(courbe((0,.8),(4.6,1.2),(6.4,6.4),(10.8,8.2),(11.6,11.6)),2.8),(spirale(3.6,7.2,3.3,-pi*.62,1.35),2.4),(spirale(7.9,9.2,1.6,pi*.9,1.1,-1),1.8),(courbe((2.2,3.2),(1.2,4),(1.4,5.6)),1.8)];im=fer_plat(w,h,L,points=[(6.1,4.6,.6),(11.9,11.7,.75)])
    q(m,[(0,3.2,-8),(0,3.2,5),(0,16.2,5),(0,16.2,-8)],im,5);boite(m,-.45,14.5,-8,.45,15.3,3.2,FER,3.4,dessous=1);boite(m,-1.1,13.2,-8,1.1,16.4,-7.3,FER,3);boite(m,-1.1,2.8,-8,1.1,5,-7.3,FER,3);return m
def l_suspendue(): m=M();t=lanterne(m,0,1.2,0);chaine(m,0,t-.3,t+7,0);return m
def l_posee():
    m=M();t=lanterne(m,0,.2,0,pend=0);im=fer_plat(6,4,[(courbe((.6,0),(.2,4.6),(5.8,4.6),(5.4,0)),2)])
    q(m,[(-3,t-1.6,0),(3,t-1.6,0),(3,t+2.4,0),(-3,t+2.4,0)],im,5);return m
def bougies_mur(L):
    def f():
        m=M()
        for i,(x,y,z,h) in enumerate(L): bobeche(m,x,y,z,h,n=i);boite(m,x-.55,y+.3,-8,x+.55,y+1.3,z-.6,FER,2.8,dessous=1);boite(m,x-1.2,y-.9,-8,x+1.2,y+2.3,-7.4,FER,3)
        return m
    return f
def bougeoir():
    m=M();tour(m,0,0,[(0,2.7),(.5,2.9),(.8,1.6),(1.6,.9),(2.6,.8),(3.1,1.5)],8,ARG,3.2,chap=0);tour(m,0,0,[(3.1,3.3),(3.6,3.9),(4,3.9)],8,ARG,3.6);tour(m,0,0,[(4,1.5),(4.9,1.4)],8,ARG,4);cire(m,0,4.8,0,6.2,1.05,1)
    im=fer_plat(5,5,[(spirale(1.9,2.4,1.9,.2,1.15,1,.45),2.3),([(3.6,3.4),(5,3.6)],2.3)],ARG);q(m,[(-8.4,.6,0),(-3.4,.6,0),(-3.4,5.6,0),(-8.4,5.6,0)],im,5);return m
def chandelier():
    m=M();bloc(m,0,0,0,3.1,.7,FER,3.4);bloc(m,0,.7,0,2.1,.7,FER,3.6);bloc(m,0,1.4,0,.75,5,FER,3);bloc(m,0,3.4,0,1.25,.9,FER,4);bobeche(m,0,6.4,0,5,n=0,pied=2)
    im=fer_plat(13,6,[(courbe((1.5,5.6),(1.3,.4),(5.4,1.2),(6.5,3.2)),2.6),(courbe((11.5,5.6),(11.7,.4),(7.6,1.2),(6.5,3.2)),2.6),(spirale(4.4,3.6,1.1,-pi*.8,1.1),1.6),(spirale(8.6,3.6,1.1,-pi*.2,1.1,-1),1.6)]);q(m,[(-6.5,2.4,0),(6.5,2.4,0),(6.5,8.4,0),(-6.5,8.4,0)],im,5)
    for i,x in enumerate((-5,5)): bobeche(m,x,7.4,0,3.6,n=i+1,pied=.9)
    return m
ABJ=H('865a20 b48234 d6a64c ecc46c f8da90 fce8b0 fff4d0')
def pan(coul,mat):
    def f(i,w,h):
        w,h=max(4,int(round(w))),max(6,int(round(h)));y,x=np.mgrid[:h,:w];k=5.2-2.2*np.abs(y/h-.62)**1.1*1.8;k+=np.where(x%3==0,-1.0,np.where(x%3==1,.5,0));k-=.35*(i%2);a=rgba(coul[np.clip(np.round(k),0,6).astype(int)]);a[0,:,:3]=mat[4];a[1,:,:3]=mat[2];a[h-2,:,:3]=mat[4];a[h-1,::2,:3]=mat[5];a[h-1,1::2,:3]=mat[2];return a
    return f
def lampe():
    m=M();tour(m,0,0,[(0,2.9),(.6,2.9),(1,1.9),(1.7,1.5),(2.2,.6),(3.4,.6),(4.2,1.5),(5.4,1.7),(6.4,.9),(7,.5),(9,.5)],8,LAI,2.3,chap=0);tour(m,0,0,[(8.2,5.9),(14,3.1)],8,f=pan(ABJ,LAI),d=5,chap=0);tour(m,0,0,[(13.7,.4),(14.6,.35),(15,.8),(15.8,.1)],4,LAI,3.4,chap=0)
    im=np.zeros((3,3,4),'uint8');im[1,1]=(200,150,60,255);chaine(m,2.6,5.6,8.3,2.6);return m
def banquier():
    m=M();tour(m,0,-.6,[(0,3.2),(.7,3.2),(1.1,2),(1.6,.7),(4,.55),(4.6,1),(5.2,.55),(9.4,.5)],8,LAI,2.6,chap=0);P=[(3.7,8.4),(3.3,10.2),(1.9,11.4),(0,11.8),(-1.9,11.4),(-3.3,10.2),(-3.7,8.4)];L=6
    for i,((z0,y0),(z1,y1)) in enumerate(zip(P,P[1:])):
        w=L*8;h=max(4,int(round(hypot(z1-z0,y1-y0)*4)));y,x=np.mgrid[:h,:w];k=np.full((h,w),[3.,3.8,4.4,3.6,2.6,1.8][i]);k+=np.where((np.abs(x-w*.24)<3),1,0)+np.where(R0.random((h,w))>.93,.7,0)
        if i in(0,5): k=np.where(y>=h-3,5.4,np.where(y>=h-5,4.4,k))
        im=rgba(VER[np.clip(np.round(k),0,6).astype(int)]);im[:,[0,-1],:3]=LAI[4]
        if i in(0,5): im[-1,:,:3]=LAI[5]
        q(m,[(-L,y0,z0),(L,y0,z0),(L,y1,z1),(-L,y1,z1)],im,3)
    for s in(-1,1):
        w,h=30,14;y,x=np.mgrid[:h,:w];zz=(x+.5)/4-3.75;yy=(h-y-.5)/4;d=(zz/3.75)**2+(yy/3.45)**2;im=rgba(VER[np.clip(np.round(3.4-d*1.2-(s<0)*.8),0,6).astype(int)]);im[d>1]=0;im[(d<=1)&(d>.8),:3]=LAI[4];v=[(s*L,8.4,3.75),(s*L,8.4,-3.75),(s*L,11.9,-3.75),(s*L,11.9,3.75)];q(m,v,im,5)
    y,x=np.mgrid[:28,:48];k=6.2-np.hypot((x-23.5)/24,(y-13.5)/14)*2.4;q(m,[(-L,8.45,-3.7),(L,8.45,-3.7),(L,8.45,3.7),(-L,8.45,3.7)],rgba(FEU[np.clip(np.round(k),0,6).astype(int)]),5);return m
def reverbere():
    m=M();tour(m,0,0,[(0,4.6),(2,4.6),(2.6,3.9),(3.4,3.9),(4,3),(9,2.3),(9.6,2.9),(10.6,2.9),(11.2,1.5)],8,CUI,2.4,chap=0)
    def fut(i,w,h): a=metal(w,h,CUI,2.6+.9*cos(2*pi*(i+1)/8+.7));return a
    tour(m,0,0,[(11.2,1.25),(33.4,1.0)],8,f=fut,chap=0);tour(m,0,0,[(33.4,1.7),(34.2,1.9),(34.8,1.2),(35.6,2.2),(36.3,2.4)],8,CUI,3,chap=0);r0,r1,Y,h=2.3,3.7,36.3,7.6
    tour(m,0,0,[(Y,r0),(Y+h,r1)],8,f=lambda i,w,hh:vitre(w,hh,CUI,0),d=3,chap=0);T=Y+h;tour(m,0,0,[(T-.1,4.6),(T+.7,4.8),(T+1.3,3.7),(T+2,3.7),(T+2.9,2.6),(T+3.5,2.6),(T+4.4,1.2),(T+5,.5),(T+5.6,.9),(T+6.4,.1)],8,CUI,3.4,chap=0);tour(m,0,0,[(T-.1,r1-.2),(T-.1,4.6)][::-1],8,CUI,1.5,chap=0);return m
def lustre():
    m=M();R=11;n=8;y=2
    for i in range(n):
        a,b=[2*pi*(i+j)/n for j in(0,1)];p=lambda t,r,Y:(r*sin(t),Y,r*cos(t));w=int(2*R*sin(pi/n)*4)
        def bande(t): im=metal(w,7,FER,t);im[3,3::8,:3]=FER[6];im[4,3::8,:3]=FER[1];return im
        q(m,[p(a,R+.6,y),p(b,R+.6,y),p(b,R+.6,y+1.8),p(a,R+.6,y+1.8)],bande(3));q(m,[p(b,R-.6,y),p(a,R-.6,y),p(a,R-.6,y+1.8),p(b,R-.6,y+1.8)],bande(2.2));q(m,[p(a,R+.6,y+1.8),p(b,R+.6,y+1.8),p(b,R-.6,y+1.8),p(a,R-.6,y+1.8)],metal(w,5,FER,4));q(m,[p(a,R-.6,y),p(b,R-.6,y),p(b,R+.6,y),p(a,R+.6,y)],metal(w,5,FER,1.4))
        x,_,z=p(a,R,0);bloc(m,x,y+1.8,z,1.8,.7,FER,3.5,dessous=1);bloc(m,x,y+2.5,z,1.3,.6,FER,4);cire(m,x,y+3.1,z,[4.6,3.8,5.2][i%3],1,i)
    for k in range(2):
        a=pi*k/2+pi/4;x,z=R*sin(a),R*cos(a);im=fer_plat(R*2,6,[([(0,1),(R*2,1)],3),(spirale(5.2,3,1.9,-pi/2,1.2),2),(spirale(R*2-5.2,3,1.9,-pi/2,1.2,-1),2)]);q(m,[(-x,y,-z),(x,y,z),(x,y+6,z),(-x,y+6,-z)],im,5)
        for s in(-1,1): im=sprite([['.a.','a.b','a.b','.b.','.a.','.b.'][i%6] for i in range(66)],{'a':'6d747c','b':'2c3138'});c,d=cos(a)*.38,-sin(a)*.38;q(m,[(s*x-c,y+1.8,s*z-d),(s*x+c,y+1.8,s*z+d),(c,18,d),(-c,18,-d)],im,5)
    tour(m,0,0,[(-.6,.1),(0,.9),(1,1.5),(2.6,1.2),(3.4,.5),(17,.45)],6,FER,3,chap=0);bloc(m,0,17,0,1.1,1.2,FER,3.6,dessous=1);chaine(m,0,18.2,24,0);return m
def candelabre():
    m=M();im=fer_plat(12,6,[(courbe((1,.6),(1.2,4.6),(5,2.2),(6,5.6)),3),(courbe((11,.6),(10.8,4.6),(7,2.2),(6,5.6)),3)],points=[(1.1,.8,.7),(10.9,.8,.7)])
    for a in(pi/4,-pi/4): c,s=cos(a)*6,sin(a)*6;q(m,[(-c,0,-s),(c,0,s),(c,6,s),(-c,6,-s)],im,5)
    bloc(m,0,4.4,0,.8,16,FER,3);bloc(m,0,8,0,1.3,1,FER,4);bloc(m,0,15.4,0,1.4,1.1,FER,4);bobeche(m,0,20.4,0,4.6,n=0,pied=2)
    im=fer_plat(14,7,[(courbe((1.4,6.8),(1,.6),(5.6,.4),(7,3)),2.8),(courbe((12.6,6.8),(13,.6),(8.4,.4),(7,3)),2.8),(spirale(4.6,3.9,1.3,-pi*.7,1.2),1.8),(spirale(9.4,3.9,1.3,-pi*.3,1.2,-1),1.8)])
    for j,(a,dy) in enumerate(((0,0),(pi/2,-1.6))):
        c,s=cos(a)*7,sin(a)*7;q(m,[(-c,13+dy,-s),(c,13+dy,s),(c,20+dy,s),(-c,20+dy,-s)],im,5)
        for i,k in enumerate((-1,1)): bobeche(m,k*cos(a)*5.6,19.4+dy,k*sin(a)*5.6,3.4+.6*i,n=i+j+1,pied=.7)
    return m
CAT=[('Lanterne à potence',l_potence),('Lanterne suspendue',l_suspendue),('Lanterne à poser',l_posee),('Trois bougies au mur',bougies_mur([(-4.4,3.4,-4.6,4),(0,6,-3.2,5.2),(4.4,2.2,-4.6,4.6)])),('Deux bougies au mur',bougies_mur([(-2.6,2.6,-4.6,4),(2.6,5,-4.2,5.4)])),('Bougeoir à anse',bougeoir),('Chandelier de fer',chandelier),('Lampe à abat-jour',lampe),('Lampe de banquier',banquier),('Réverbère (3 blocs)',reverbere),('Lustre de fer (2 blocs)',lustre),('Candélabre sur pied (2 blocs)',candelabre)]
def lueur(I,f=.32):
    """halo doux autour des parties allumees, comme avec un shader leger"""
    a=np.asarray(I,float);l=a.max(-1);c=(l>225)&(a[...,0]>a[...,2]+18);b=np.where(c[...,None],a,0).astype('uint8');g=sum(np.asarray(Image.fromarray(b).filter(ImageFilter.GaussianBlur(r)),float)*k for r,k in((8,.7),(34,1.)));return Image.fromarray(np.clip(a+g*f*[1,.82,.5],0,255).astype('uint8'))
if __name__=='__main__':
    W=500;J=Image.new('RGB',(W*4,W*3+900));F_=dict(CAT)
    for i,(n,f) in enumerate(CAT):
        m=f();mur='mur' in n or 'potence' in n;I=mb.rendu(m,W,W,zoom=1.0,tan_=14 if 'Lustre' not in n else 6,lac=38 if 'potence' in n else 24 if mur else 28);J.paste(titre(lueur(I),f'{i+1}. {n}  ·  {len(m.f)} f.',17),(i%4*W,i//4*W))
    P=lambda k:next(f for n,f in CAT if n.startswith(k))()
    s=place((canape_('canape_sculpte'),0,0,-13,0),(charge('table_basse'),0,0,14,0),(P('Bougeoir'),-4,8.1,14,0),(charge('commode'),66,0,-15,0),(P('Lampe à'),57,16,-15,0),(P('Chandelier'),74,16,-14,0),(charge('bureau_ministre'),-66,0,-14,0),(P('Lampe de b'),-72,16,-15,0),(P('Lanterne à poser'),-55,16,-15,0),(P('Trois'),-26,32,-16,0),(P('Deux'),26,32,-16,0),(P('Lustre'),0,46,4,0),(P('Lanterne à pot'),94,28,-16,0),(P('Candélabre'),-96,0,-8,0),(P('Réverbère'),112,0,4,0));paroi(s,-128,128,80,-24,'papier_ovale_vert')
    I=mb.rendu(s,W*4,900,lac=-3,tan_=9,zoom=3.55,fov=22);a=np.asarray(I,float)*.62;J.paste(titre(lueur(I,.42),'En situation',24),(0,W*3));J.save('/home/claude/dessin/lampes-essai-5.png')
