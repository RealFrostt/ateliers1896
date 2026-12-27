"""Planche de style des petits decors : peinture a plat, 32 ou 64 px par bloc. Coordonnees en 32e de bloc, y vers le haut."""
import numpy as np, sys
from math import *
from PIL import Image, ImageDraw, ImageFont
h=lambda s:[tuple(int(c[i:i+2],16) for i in (0,2,4)) for c in s.split()]
# rampes peintes a la main : ombre froide -> lumiere chaude
RAMPE=dict(
 bois=h('1f1412 33201a 4a2f22 63412c 7d5638 99704a b58d62'),
 noir=h('14100f 201a18 2e2622 3d332d 50443b 695a4d 8a7864'),
 or_=h('2c1c10 4e3318 755023 9a7031 bd9345 dcb869 f6e2a6'),
 cuivre=h('28130f 4a2217 6e3722 955034 b86f48 d79768 f3cda0'),
 rouge=h('200c10 381318 521d20 6e2b28 8a3e34 a65a48 c58468'),
 vert=h('10181a 1b2a26 294036 3a5745 527058 728d6d 9fb08c'),
 bleu=h('10131f 1b2135 2a344f 3c4b69 556786 7888a2 a7b2c0'),
 ocre=h('2a1a10 47301a 684a26 8b6737 ab864b c9a768 e6cc95'),
 papier=h('5c4732 7f6748 a08a64 beaa80 d6c59b e8dbb6 f7efd3'),
 encre=h('1c1512 2b201a 3a2c22 4b3a2c 5e4a38 755d46 8f7557'),
 fer=h('121214 1e1f22 2d2f32 414345 5a5b5a 7c7b75 aba89d'),
 porc=h('5d6470 838891 a5a8a8 c3c3bb dad8cb ebe8da fbf8ee'),
 cobalt=h('131b38 1c2a52 29406f 3a578a 5273a2 7b97b9 aebfd0'),
 verre=h('27332f 3c4d47 566b62 768b7f 9aada0 c2cfc2 f0f5ea'),
 sable=h('5a3c22 7f5b34 a37d4a c09d64 d6b980 e8d29f f6e8c2'),
 rose=h('3a1a22 5c2a33 82404a a65d62 c4817f dba9a0 f1d5c6'),
 ivoire=h('5e5038 857553 a99a74 c8bb95 ded4b3 eee7cd fbf7e6'),
 feuille=h('0f1a14 1a2b1d 2a4229 3f5c36 5a7846 7d975c a9b880'),
 pviolet=h('1c1024 301a3c 482858 643d75 845a92 a884b0 d6bfd4'),
 pvert=h('0f2418 1a3d24 2a5c33 438046 69a45f 9cc886 dcefbf'),
 pambre=h('2c1206 54240a 853f10 b5621c d98c34 f0b964 fde8ab'),
 mer=h('1a2a2e 2a4042 3f5a58 58746c 758f80 98aa94 c3cbb0'),
)
NOMS=list(RAMPE);R7=np.array([RAMPE[n] for n in NOMS],float)
class O:
    def __init__(s,w=40,ht=40,D=1):
        s.D=D;s.w,s.h=w,ht;y,x=np.mgrid[0:ht*D,0:w*D];s.x=(x+.5)/D-w/2;s.y=ht-(y+.5)/D
        s.t=np.zeros(x.shape);s.m=np.zeros(x.shape,int);s.a=np.zeros(x.shape,bool);s.r=np.random.default_rng(4)
        g=s.r.normal(0,1,x.shape);s.bruit=(g+np.roll(g,1,1)+np.roll(g,1,0)+np.roll(g,(1,1),(0,1)))/2
    def pose(s,M,t,mat,bord=1,ombre=.16,grain=.035):
        M=M&np.ones_like(s.a)
        if not M.any(): return M
        d=lambda A,dy,dx:np.roll(A,(dy,dx),(0,1))
        if ombre: # ombre portee sur ce qui est deja peint
            S=(d(M,1,0)|d(M,1,1)|d(M,0,1)|d(M,0,-1)|d(M,-1,0))&~M&s.a;s.t[S]-=ombre
        t=np.broadcast_to(t,s.t.shape).copy()+s.bruit*grain
        if bord:
            t[M&~d(M,1,0)]+=.13*bord;t[M&~d(M,0,1)]+=.05*bord;t[M&~d(M,-1,0)]-=.17*bord;t[M&~d(M,0,-1)]-=.13*bord
        s.t[M]=t[M];s.m[M]=NOMS.index(mat);s.a|=M;return M
    def rect(s,x0,y0,x1,y1,t,mat,**k): return s.pose((s.x>x0)&(s.x<x1)&(s.y>y0)&(s.y<y1),t,mat,**k)
    def veine(s,ang=0,f=1.): # fil du bois
        u,v=(s.x,s.y) if not ang else (s.y,s.x)
        return .075*np.sin(v*2.1*f+1.3*np.sin(u*.21+v*.3)+.6*np.sin(u*.5))+.05*np.sin(v*5.3*f+u*.13)
    def tour(s,cx,prof,mat,lustre=0,base=.5,**k):
        ys=[p[0] for p in prof];r=np.interp(s.y,ys,[p[1] for p in prof]);dr=(np.interp(s.y+.5,ys,[p[1] for p in prof])-np.interp(s.y-.5,ys,[p[1] for p in prof]))
        M=(s.y>ys[0])&(s.y<ys[-1])&(np.abs(s.x-cx)<r);n=np.clip((s.x-cx)/np.maximum(r,.3),-1,1)
        t=base+.30*(1-1.75*np.abs(n+.30)**1.35)-.10*np.clip(dr,-1.6,1.6)
        if lustre: t+=lustre*(np.exp(-((n+.42)/.13)**2)*.42+np.exp(-((n-.72)/.10)**2)*.24-np.exp(-((n-.32)/.20)**2)*.16)
        s.pose(M,t,mat,**k);return M,n
    def boule(s,cx,cy,r,mat,lustre=0,base=.55,**k):
        u,v=(s.x-cx)/r,(s.y-cy)/r;q=np.hypot(u,v);l=np.hypot(u+.38,v-.42);M=q<1
        return s.pose(M,base+.34-.52*l**1.25+.10*(q>.86)*(u>0)+lustre*.6*np.exp(-(l/.2)**2),mat,**k),u,v
    def trait(s,P,e,mat,t=.55,rel=.14,**k):
        P=[np.array(p,float) for p in P];best=np.full(s.t.shape,99.);sg=np.zeros(s.t.shape)
        for a,b in zip(P,P[1:]):
            d=b-a;L=d@d or 1;q=np.clip(((s.x-a[0])*d[0]+(s.y-a[1])*d[1])/L,0,1);dx,dy=s.x-a[0]-q*d[0],s.y-a[1]-q*d[1];D=np.hypot(dx,dy);B=D<best;best[B]=D[B];sg[B]=(-dx+1.2*dy)[B]
        return s.pose(best<e/2,t+rel*np.sign(sg)*(e>1.4),mat,**{'bord':.5,**k})
    def poly(s,P,t,mat,**k):
        M=np.zeros(s.a.shape,bool);n=len(P)
        for i in range(n):
            (x0,y0),(x1,y1)=P[i],P[(i+1)%n]
            if y0!=y1: M^=((s.y>min(y0,y1))&(s.y<=max(y0,y1)))&(s.x<x0+(s.y-y0)*(x1-x0)/(y1-y0))
        return s.pose(M,t,mat,**k)
    def feuille(s,x,y,l,a,mat='feuille',w=.2,t=.5):
        u=(s.x-x)*cos(a)+(s.y-y)*sin(a);v=-(s.x-x)*sin(a)+(s.y-y)*cos(a);q=u/l;M=(q>0)&(q<1)&(np.abs(v)<l*w*np.sin(pi*np.clip(q,0,1))**.8+.25)
        s.pose(M,t+np.where((v>0)==(cos(a)>0),.14,-.10)-.1*(np.abs(v)<.4),mat,bord=.4,ombre=.13)
    def im(s):
        q=np.clip(np.floor(np.clip(s.t,0,.999)*7),0,6).astype(int);c=R7[s.m,q]*(1+s.bruit*.018)[...,None]
        return Image.fromarray(np.dstack([np.clip(c,0,255),s.a*255]).astype('uint8'),'RGBA')
arc=lambda cx,cy,rx,ry,a,b,n=36:[(cx+rx*cos(t),cy+ry*sin(t)) for t in np.linspace(a,b,n)]
def dos(o,x0,y0,x1,ep,mat,titre=0):
    """livre couche, dos vers nous : nerfs, filets dores, piece de titre, cuir use aux angles"""
    y1=y0+ep;v=(o.y-y0)/ep;t=.50+.22*np.sin(pi*np.clip(v*.9+.18,0,1))-.12+.05*o.bruit*(o.D>1)
    o.rect(x0,y0,x1,y1,t,mat)
    L=x1-x0
    for f in (.14,.34,.66,.86):
        x=x0+L*f;o.rect(x-.6,y0,x+.6,y1,t+.17,mat,bord=0,ombre=.12)
    for f in (.05,.95): x=x0+L*f;o.rect(x-.5,y0+.4,x+.5,y1-.4,t+.10,'or_',bord=0,ombre=0)
    if titre: o.rect(x0+L*.40,y0+1,x0+L*.60,y1-1,.36,'rouge' if mat!='rouge' else 'noir',bord=0,ombre=.1);o.rect(x0+L*.44,y0+ep/2-.5,x0+L*.56,y0+ep/2+.5,.68,'or_',bord=0,ombre=0)
    U=((np.abs(o.x-x0)<1.2)|(np.abs(o.x-x1)<1.2))&(v>.6)&(v<1)&(o.x>x0)&(o.x<x1)&(o.bruit>.1);o.t[U]+=.16
def tranche(o,x0,y0,x1,ep,mat):
    """livre couche, tranche vers nous : plats de cuir, pages, coiffe"""
    y1=y0+ep;o.rect(x0,y0,x1,y1,.42,mat);o.rect(x0+1,y0+1,x1,y1-1,.60+.10*np.sin(o.y*pi*(1 if o.D==1 else 2)+.5)+.05*np.sin(o.x*.9),'papier',bord=.3,ombre=0)
    o.rect(x0+1,y1-2,x1,y1-1,.36,'papier',bord=0,ombre=0);o.rect(x0,y1-1,x1+.5,y1,.66,mat,bord=0,ombre=0);o.rect(x0,y0,x1+.5,y0+1,.30,mat,bord=0,ombre=0)
def livres(D):
    o=O(D=D);dos(o,-13,0,13,6,'rouge',1);tranche(o,-11,6,12,4,'vert');dos(o,-12,10,10,5,'bleu',1);tranche(o,-8,15,11,3,'ocre');dos(o,-10,18,8,4,'noir')
    o.trait([(4,14),(4.6,10.5),(4,8)],1.2,'rouge',.62);o.poly([(-7,22),(5,22),(6.5,23.6),(-5.5,23.6)],.74,'papier');o.trait([(-4,22.9),(3,22.9)],.7,'encre',.4,bord=0,ombre=0);return o
def grimoire(D):
    o=O(D=D)
    o.poly([(-17,3),(17,3),(15.5,21),(-15.5,21)],.42,'rouge')
    for e in(-1,1):
        P=[(0,5)]+[(e*(x),5-1.3*sin(pi*x/16)+x*.02) for x in range(1,17)]+[(e*(16-(k*1.2/16)),4.8+k) for k in range(1,17)]+[(e*x*.93,20.9+1.2*sin(pi*x/16)) for x in range(16,-1,-2)]
        n=np.clip(np.abs(o.x)/16,0,1);t=.76-.42*np.exp(-(n/.10)**2)+.10*np.sin(pi*n)-(.10*n if e>0 else 0)
        o.poly(P,t,'papier',bord=.6)
    for i in range(6): # texte a gauche
        y=17.2-i*2;o.rect(-13+(i==0)*3,y-.5,-3-(i*5%3),y+.5,.46+.14*(o.bruit>.7),'encre',bord=0,ombre=0,grain=.09)
    o.rect(-13,16.2,-10.8,19,.42,'rouge',bord=.4,ombre=0);o.rect(-12.4,17.2,-11.4,18.2,.8,'or_',bord=0,ombre=0)
    for r,m in((4.6,'encre'),(3.1,'or_')): o.trait(arc(8,13.6,r,r,0,2*pi,40),.75,m,.42,bord=0,ombre=0)
    for k in range(8): a=k*pi/4;o.trait([(8+1.2*cos(a),13.6+1.2*sin(a)),(8+4.4*cos(a),13.6+4.4*sin(a))],.6,'encre',.5,bord=0,ombre=0)
    o.boule(8,13.6,1.5,'or_',bord=0,ombre=0)
    for y in(7.6,6): o.rect(4,y-.4,12,y+.4,.5,'encre',bord=0,ombre=0,grain=.09)
    o.trait([(.2,21),(.6,12),(0,6),(1.4,1.5),(.8,.2)],1.3,'rouge',.66)
    for e in(-1,1): o.poly([(e*17,3),(e*13.6,3),(e*16.8,6.6)],.62,'or_')
    return o
def globe(D):
    o=O(D=D);o.tour(0,[(0,8),(1.4,8),(2,6.4),(3,3),(4.4,2.1),(5.4,3.1),(6.4,3),(7.2,1.6),(9,1.4)],'bois',.35)
    M,u,v=o.boule(0,20,10.4,'mer',.2,.52);n=np.sin(u*4.6+v*2.2+1)+np.sin(v*6-u*2+2.2)+.7*np.sin(u*8+v*7.5)+.35*np.sin(u*17-v*13);t=o.t.copy()
    C=M&(n>.35);o.pose(C,t+.07,'ocre',bord=.35,ombre=.1);o.pose(M&(n>1.35),t+.0,'vert',bord=0,ombre=0)
    z=np.sqrt(np.clip(1-u*u-v*v,0,1));lon=np.arctan2(u,z);G=M&((np.abs(np.sin(lon*3))<.10*(1.2-np.abs(v)))|(np.abs(v-.0)<.04)|(np.abs(np.abs(v)-.5)<.035));o.t[G]-=.11
    a=radians(66);o.trait(arc(0,20,12,12,a,a-pi,50),1.7,'or_',.62)
    for q in(a,a-pi): o.boule(12*cos(q),20+12*sin(q),1.4,'or_',.4)
    o.trait([(0,8),(0,9)],2,'or_',.6);return o
def sablier(D):
    o=O(D=D)
    M,n=o.tour(0,[(3,6.4),(5,7),(8,6.6),(11,4.2),(13.4,1.2),(14.6,1.2),(17,4.2),(20,6.6),(23,7),(25,6.4)],'verre',0,.30,bord=.7)
    r=lambda y:np.interp(y,[3,5,8,11,13.4,14.6,17,20,23,25],[6.4,7,6.6,4.2,1.2,1.2,4.2,6.6,7,6.4])
    I=np.abs(o.x)<r(o.y)-.9;o.pose(I&(o.y>3)&(o.y<8.2-.42*np.abs(o.x)),.62-.03*o.x,'sable',grain=.08,ombre=0);o.pose(I&(o.y>14)&(o.y<19.5+.12*np.abs(o.x)),.60-.035*o.x,'sable',grain=.08,ombre=0);o.trait([(0,14.5),(0,7.5)],.8,'sable',.72,bord=0,ombre=0)
    for y0,y1 in((4.2,8.8),(19,23.6)): o.trait([(-4.7,y0),(-5,(y0+y1)/2),(-4.4,y1)],1.0,'verre',.97,bord=0,ombre=0)
    for y in(0,25): o.tour(0,[(y,9),(y+.9,9.6),(y+2.1,9.6),(y+3,8.6)],'bois',.35);o.tour(0,[(y+1,9.6),(y+2,9.6)],'or_',.9,.52,bord=0,ombre=0)
    for x in(-8,8): o.tour(x,[(3,1.2),(5,.9),(12,1.0),(13,1.7),(15,1.7),(16,1.0),(23,.9),(25,1.2)],'or_',.6,.5)
    return o
def fioles(D):
    o=O(D=D)
    def f(cx,P,liq,niv,col,bouchon):
        ys=[p[0] for p in P];r=np.interp(o.y,ys,[p[1] for p in P]);M,n=o.tour(cx,P,'verre',0,.36,bord=.8)
        I=(np.abs(o.x-cx)<r-.8)&(o.y>ys[0]+.8)&(o.y<niv);o.pose(I,.40+.20*(niv-o.y<1.2)+.16*np.clip(-n,-1,1)+.14*np.exp(-((n-.45)/.25)**2),liq,ombre=0,bord=.2)
        rb=np.interp(ys[0]+3,ys,[p[1] for p in P]);L=[(cx-rb*.58,ys[0]+2),(cx-rb*.64,ys[0]+(niv-ys[0])*.72)];o.trait(L,.95,'verre',.98,bord=0,ombre=0);o.trait([(cx-P[-2][1]*.45,P[-2][0]-3),(cx-P[-2][1]*.45,P[-2][0]-.5)],.8,'verre',.95,bord=0,ombre=0)
        y=ys[-1];o.tour(cx,[(y-1.4,P[-1][1]+.5),(y,P[-1][1]+.7)],'verre',.4,.6);o.tour(cx,[(y,bouchon),(y+2.4,bouchon+.3)],'ocre',0,.46);o.rect(cx-P[-2][1]-.4,P[-2][0]-3.2,cx+P[-2][1]+.4,P[-2][0]-2.2,.5,col,bord=0)
    f(-9.5,[(0,4.6),(1,5.6),(4,6.2),(7,5.4),(9.5,2.4),(11,1.9),(15,1.9),(16,2.3)],'pviolet',7,'or_',1.5)
    f(9.5,[(0,4.4),(.8,4.8),(10.5,4.8),(12,2.4),(13,2),(16,2),(17,2.4)],'pambre',9.4,'rouge',1.6)
    f(0,[(0,4.4),(1,5),(13,3.0),(15,2.2),(22,2.0),(23,2.4)],'pvert',10,'or_',1.6)
    o.rect(6.4,3,12.6,7.4,.70,'papier',bord=.7);[o.rect(7.4,y,11.6-(y>5),y+.8,.4,'encre',bord=0,ombre=0) for y in(4,5.6)]
    return o
def chaudron(D):
    o=O(D=D)
    for x in(-8,8): o.trait([(x,5),(x*1.12,0)],2.6,'fer',.40)
    o.trait(arc(0,17,12.6,13,0.05,pi-.05),1.5,'fer',.52)
    M,n=o.tour(0,[(1.4,4),(3,8),(6,11.4),(9.5,12.8),(13,12.4),(16,10.8)],'cuivre',.55,.44,grain=.03)
    B=M&(np.sin(o.x*1.35+np.sin(o.y*1.9)*1.5)*np.sin(o.y*1.45+o.x*.35)>.72);o.t[B]+=.09 # martele
    S=M&(o.y<6)&(o.bruit>-.3);o.t[S]-=.12 # suie
    o.tour(0,[(16,12.4),(16.8,13.2),(18.6,13.2),(19.2,12.4)],'cuivre',.9,.66);o.pose((np.abs(o.x)<11.2)&(o.y>18.8)&(o.y<19.9),.42+.2*(np.sin(o.x*1.4)>.4),'pvert',bord=0,ombre=0)
    for x,r in((-6,1.6),(-3,1.1),(4,1.9),(7.4,1.1)): o.boule(x,20.1,r,'pvert',.5,.55)
    for x in(-9,-4.5,0,4.5,9): o.boule(x,14.6,.8,'or_',.3,.6)
    for e in(-1,1): o.boule(e*12.6,17.6,1.5,'fer',.3)
    return o
def balance(D):
    o=O(D=D);o.rect(-10,0,10,2.6,.42+o.veine(),'bois');o.rect(-9,2.6,9,4,.52+o.veine(),'bois');o.rect(-2.4,.8,2.4,1.9,.62,'or_',bord=.4,ombre=.1)
    o.tour(0,[(4,4.4),(5,4),(6,1.8),(8,1.1),(14,.9),(15,1.7),(16,1.7),(17,.9),(26,.9),(27,1.7),(28.4,1.7)],'or_',.6,.5)
    o.trait([(-13.6,28.3),(-7,26.6),(0,27.6),(7,28.6),(13.6,26.3)],1.5,'or_',.62)
    for x,y,b in((-13,28,13.2),(13,26,11.2)):
        for q in(-4.4,4.4): o.trait([(x,y-.8),(x+q,b+1)],.55,'or_',.44,bord=0,ombre=0)
        o.tour(x,[(b-1.8,2),(b-1,4.4),(b,5.4),(b+.9,5.6)],'or_',.7,.52)
    o.boule(0,29.6,1.5,'or_',.5);o.boule(-14.6,14.9,1.3,'pvert',.2,.5);o.boule(-12,14.9,1.2,'feuille',.2,.5);o.tour(13,[(12,1.5),(14.6,1.5),(15,.9),(16,1)],'or_',.6,.46);o.boule(0,27.7,.9,'fer');return o
def vase(D):
    o=O(D=D);r=np.random.default_rng(3)
    for x,y,a in((-3,17,2.4),(3,17,.8),(-1,18,1.8),(2,18,1.25),(0,18,1.55)): o.trait([(x*.6,14),(x*1.6,y+3),(x+7*cos(a),y+9*sin(a))],.9,'feuille',.5,bord=0)
    for i in range(24): x,y=r.uniform(-7,7),r.uniform(16,28);a=(r.uniform(-.5,1) if x>0 else r.uniform(2.1,3.6));o.feuille(x,y,r.uniform(4.5,7.5),a,t=.36+.15*(y-16)/12)
    def fleur(cx,cy,R,m,k):
        for i in range(6): a=2*pi*i/6+k;o.boule(cx+R*.52*cos(a),cy+R*.52*sin(a),R*.56,m,0,.44,ombre=.12,bord=.7)
        o.boule(cx,cy,R*.62,m,0,.56,ombre=.16,bord=.6)
        for q,(ra,l) in enumerate(((.46,2.6),(.28,2.9))): o.trait([(cx+R*ra*cos(k+q*2.2+u),cy+R*ra*sin(k+q*2.2+u)) for u in np.linspace(0,l,12)],.75,m,.24,bord=0,ombre=0)
        o.boule(cx+.2,cy-.1,R*.14,m,0,.2,ombre=0,bord=0)
    for f in((-8,23,4.2,'rose',0),(7.5,25,4.4,'ivoire',1),(-1.5,30.5,4.6,'ivoire',2),(1,21.5,4.8,'rose',.5),(10.5,19,3.2,'rose',2),(-9.5,16.8,3,'ivoire',1)): fleur(*f)
    M,n=o.tour(0,[(0,4.4),(1,4.6),(2,3.4),(4,4.6),(7,7),(10,7.4),(12.4,5.6),(14,3.8),(15.4,4.2),(16.4,5)],'porc',.45,.60)
    v=o.y;w=np.arcsin(np.clip(n,-.99,.99));t=o.t.copy()
    K=M&(((v>1)&(v<2))|((v>13.6)&(v<14.6))|((v>4)&(v<5))|((np.abs(np.sin(w*3)*3-(v-8.4))<.55)&(v>5.2)&(v<12))|((np.hypot(w*5.2,v-8.6)<2.0)&(np.hypot(w*5.2,v-8.6)>1)));o.pose(K,t-.12,'cobalt',bord=0,ombre=0);return o
def malle(D):
    o=O(D=D);W=17
    o.rect(-W,1,W,22,.44+.03*np.sin(o.x*.5),'ocre',grain=.018);o.poly([(-W,17),(W,17),(W,20),(W-1.4,23),(-W+1.4,23),(-W,20)],.50,'ocre',grain=.018)
    U=o.a&(o.bruit>1.9);o.t[U]+=.10;U=o.a&(o.bruit<-1.9);o.t[U]-=.10
    for x in(-11,11): o.rect(x-2,1,x+2,23,.46+o.veine(1),'bois')
    for y0,y1 in((1,3.4),(14.8,17),(17,19)): o.rect(-W,y0,W,y1,.50+o.veine(),'bois')
    for x in(-11,11):
        for y in(2.2,16,18,10,21.4): o.boule(x,y,.8,'or_',.3,.6)
    for e in(-1,1):
        for Y,s in((1,1),(23,-1)): o.poly([(e*W,Y),(e*(W-4.4),Y),(e*(W-4),Y+s*1.5),(e*(W-1.5),Y+s*4),(e*W,Y+s*4.4)],.58,'or_');o.boule(e*(W-1.4),Y+s*1.5,.7,'or_',.3,.4,ombre=0)
    o.rect(-3,12.6,3,19,.56,'or_');o.rect(-2,16.4,2,17.4,.30,'or_',bord=0,ombre=0);o.boule(0,14.9,.9,'noir',0,.1,bord=0,ombre=0);o.rect(-.4,13.2,.4,15,.05,'noir',bord=0,ombre=0)
    o.rect(-7.6,5,-2,9.6,.70,'papier');o.rect(-6.8,6,-3,6.9,.4,'encre',bord=0,ombre=0);o.rect(-6.8,7.7,-4,8.6,.44,'rouge',bord=0,ombre=0)
    for e in(-1,1): o.rect(e*12-2,0,e*12+2,1,.25,'bois',bord=0)
    return o
def rouleaux(D):
    o=O(D=D)
    for x,y,L,a,m in((-4,30,20,1.72,1),(3,33,22,1.45,0),(8,27,18,1.18,1),(-9,25,16,2.05,0),(0,27,16,1.57,1)):
        c,s_=cos(a),sin(a);u=(o.x-x)*c+(o.y-y)*s_;v=-(o.x-x)*s_+(o.y-y)*c;M=(u<0)&(u>-L)&(np.abs(v)<2.6);o.pose(M,.62-.07*(v*-1)-.03*v*v+.05*(np.sin(u*1.7)>.8),'papier');q=(np.hypot(u/1.1,v/2.6)<1);o.pose(q,.70,'papier',ombre=.1);o.pose(np.abs(np.hypot(u/1.1,v/2.6)-.5)<.16,.22,'papier',bord=0,ombre=0)
        if m: o.pose((np.abs(u+6.5)<.75)&(np.abs(v)<2.7),.55-.06*v*-1,'rouge',bord=0)
    o.boule(-3,23.3,1.7,'rouge',.5,.6)
    M,n=o.tour(0,[(0,8),(1,8.6),(14,10),(16,10.4)],'ocre',0,.46);w=np.arcsin(np.clip(n,-.99,.99))*7;c=np.floor(o.y/2).astype(int)+np.floor(w/2.4).astype(int)
    o.t[M]+=np.where(c%2==0,.10,-.10)[M]+(.07*np.sin(w*2.6))[M];o.tour(0,[(15,10.6),(17,10.9)],'ocre',0,.60);o.t[(o.y>15)&(o.y<17)&(np.sin(o.x*1.6+o.y*1.6)>.3)&(np.abs(o.x)<10.6)]-=.17;o.tour(0,[(0,8.6),(1.6,8.8)],'ocre',0,.40);return o
def pendule(D):
    o=O(D=D);o.rect(-13,0,13,2.4,.40+o.veine(),'bois');o.rect(-12,2.4,12,4,.56+o.veine(),'bois');o.rect(-12,2.4,12,3.1,.6,'or_',bord=0,ombre=0)
    o.poly([(-10,4),(10,4),(10,18)]+arc(0,18,10,9,0,pi,30)+[(-10,18)],.44+o.veine(1),'bois')
    for x in(-9,9): o.tour(x,[(4,2),(5,2),(5.4,1.4),(17,1.3),(17.6,2),(19,2.2)],'or_',.6,.46)
    o.poly([(-5.6,5.4),(5.6,5.4),(5.6,8.4),(-5.6,8.4)],.32,'bois');[o.trait(arc(e*2.6,6.7,1.8,.9,0,2*pi),.7,'or_',.6,bord=0) for e in(-1,1)];o.boule(0,6.8,1.1,'or_',.4)
    M,u,v=o.boule(0,17,7.8,'or_',.2,.5);o.boule(0,17,6.4,'ivoire',0,.78);
    for k in range(12): a=k*pi/6;o.trait([(4.5*cos(a),17+4.5*sin(a)),(5.5*cos(a),17+5.5*sin(a))],.9 if k%3 else 1.2,'encre',.2,bord=0,ombre=0)
    o.trait([(0,17),(-2.6,19.2)],1.1,'noir',.15,bord=0,ombre=.08);o.trait([(0,17),(1.6,20.8)],.8,'noir',.15,bord=0,ombre=.08);o.boule(0,17,.9,'or_',0,.5,ombre=0)
    o.tour(0,[(26.6,5),(27.6,4.6),(28.4,2),(29.6,1.4),(30.4,2.3),(32,2.5),(33.4,1.5),(35,.5)],'or_',.6,.52)
    for x in(-11,11): o.tour(x,[(19,1.9),(20,1.9),(21,1),(22,1.8),(23.4,1.6),(24.8,.5)],'or_',.5,.52)
    return o
def the(D):
    o=O(D=D);o.pose((((o.x+3)/16)**2+((o.y-1.2)/1.4)**2<1)|((np.abs(o.x)<17)&(o.y>.3)&(o.y<1.6)),.58,'or_')
    cx=-4;o.trait(arc(cx+7.6,8.8,4.6,4.2,-1.7,1.7),1.5,'porc',.60);o.trait([(cx-6,6),(cx-9.6,8),(cx-11,12.6),(cx-12.6,13.6)],2.2,'porc',.62)
    M,n=o.tour(cx,[(1.4,4.6),(2.4,4.2),(4,6.4),(7.6,8),(11,7),(13,4.8)],'porc',.45,.60);t=o.t.copy();w=np.arcsin(np.clip(n,-.99,.99))
    q=np.hypot(w*5.4,(o.y-7.8));F=M&(q<2.9);o.pose(F&(np.cos(np.arctan2(o.y-7.8,w*5.4)*5)*1.0+2.0>q),.60-.05*q,'rose',bord=0,ombre=0);o.pose(M&(q<.9),.7,'or_',bord=0,ombre=0)
    for e in(-1,1): o.feuille(cx+e*2.6,7.2,3.4,(.35 if e>0 else pi-.35),t=.5)
    o.pose(M&(np.abs(o.y-11.4)<.5),t,'or_',bord=0,ombre=0);o.tour(cx,[(13,5),(14,4.6),(15.4,2)],'porc',.45,.62);o.pose((np.abs(o.x-cx)<5)&(np.abs(o.y-13.4)<.5),.62,'or_',bord=0,ombre=0);o.boule(cx,16.2,1.4,'or_',.5)
    o.trait(arc(15.2,6.2,1.9,1.8,-1.6,1.6),1,'porc',.6);o.tour(10.8,[(1.4,5.8),(2.4,6.2)],'porc',.4,.62);M,n=o.tour(10.8,[(2.4,2),(3.4,2.4),(6,4),(8.6,4.6)],'porc',.45,.62);o.pose(M&(o.y>7.6),.62,'or_',bord=0,ombre=0);o.pose(M&(np.hypot(o.x-10.4,(o.y-5.4)*1.1)<1.4),.56,'rose',bord=0,ombre=0);return o
LISTE=[('Pile de livres',livres),('Grimoire ouvert',grimoire),('Parchemins en panier',rouleaux),('Sablier',sablier),('Globe',globe),('Balance',balance),('Fioles',fioles),('Chaudron',chaudron),('Malle',malle),('Pendule',pendule),('Vase de fleurs',vase),('Service à thé',the)]
def planche(D,out,L=LISTE,col=4,Z=12):
    T='/home/claude/ateliers1896/src/main/resources/assets/ateliers1896/textures/block/'
    c=40;hh=44;lig=ceil(len(L)/col);W,H=col*c,lig*hh;rng=np.random.default_rng(1);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',24)
    I=Image.new('RGB',(W*Z,H*Z));o=O(W,H,1);X,Y=o.x,o.y%hh;p=np.floor((X+W/2)/8);g=np.random.default_rng(5).normal(0,.03,(40,))[p.astype(int)]
    mur=.30+.02*np.sin(X*.8);o.pose(o.a|True,mur-.10*(Y>hh-5),'vert',bord=0,ombre=0,grain=.012)
    o.pose(Y<4,.52+o.veine(),'bois',bord=0,ombre=0);o.t[(Y>3)&(Y<4)]+=.16;o.t[Y<1]-=.2;o.pose((Y>1.6)&(Y<2.4),.42,'or_',bord=0,ombre=0);o.t[(Y>4)&(Y<5)]-=.10
    I=o.im().convert('RGB').resize((W*Z,H*Z),0).convert('RGBA');d=ImageDraw.Draw(I)
    for i,(n,fn) in enumerate(L):
        a=fn(D).im();a=a.resize((40*Z,40*Z),0);x,y=i%col*c*Z,i//col*hh*Z;S=Image.new('RGBA',a.size,(8,4,4,0));S.putalpha(a.split()[3].point(lambda v:v*90//255));I.alpha_composite(S,(x+Z,y)) if y==0 else I.alpha_composite(S,(x+Z,y));I.alpha_composite(a,(x,y));t=f'{i+1}. {n}';w=d.textlength(t,font=f);d.text((x+c*Z/2-w/2,y+hh*Z-40),t,font=f,fill=(246,232,196),stroke_width=3,stroke_fill=(20,12,10))
    I.convert('RGB').save(out)
if __name__=='__main__':
    planche(1,'/home/claude/dessin/decor32.png');planche(2,'/home/claude/dessin/decor64.png')
    # 32 contre 64
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',24);A=[];C=[LISTE[i] for i in(4,6,9)]
    for D in(1,2): planche(D,'/tmp/x.png',C,3);A.append(Image.open('/tmp/x.png').convert('RGB'))
    I=Image.new('RGB',(1480,2*528+60),(20,16,14));d=ImageDraw.Draw(I)
    for i,(a,t) in enumerate(zip(A,('A. 32 px par bloc, comme les murs','B. 64 px par bloc, deux fois plus fin'))): d.text((20,i*558),t,font=f,fill=(246,232,196));I.paste(a,(20,30+i*558))
    I.crop((0,0,1480,1116)).save('/home/claude/dessin/decor-finesse.png')
