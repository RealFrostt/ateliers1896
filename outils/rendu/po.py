"""Petits objets a combiner (plusieurs par bloc) et contenu des meubles garnis. Meme repere que lf.py : 16 px par bloc, avant en z+, y=0 sur le support, centre en 0.
Deux plans croises peints comme des volumes tournes, ou quelques boites. Tout est dessine ici."""
import numpy as np,cv2
from math import *
from mb import M
import df,lf,bl
from df import q,rgba,FER,LAI,FEU,CIR,courbe,spirale
from lf import tourne,plan,lisse
from bl import T,TE,OPV,OPB,pave
K=4                                                                             # pixels par unite
def fixe(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],float)
PORC=fixe('6d7480 8f96a0 aeb4bb c9ccce dedfdc edebe4 f8f5ec');PLAT=fixe('6f675c 8f8678 aca291 c5bba8 d8cfbd e7e0d0 f3eee2');PLUME=fixe('8b7d63 ab9d80 c8bb9d ddd2b7 ece4cd f6f0df fdfaf0')
def R7(mat): return TE[mat][[1,3,4,6,8,10,11]] if isinstance(mat,str) else mat
def toile(R,H): return np.zeros((int(round(H*K)),int(round(2*R*K)),4),'uint8')
def prof(L,h):
    H=np.array([a for a,_ in L],float)+np.arange(len(L))*1e-4;return np.interp(h,H,[b for _,b in L])
def tour2(a,L,mat,cx=0,t=3.1,f=None,force=1.):
    """peint une piece tournee dans l'image : lumiere a gauche, arete claire sous chaque changement de rayon"""
    pal=R7(mat);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K-cx;r=prof(L,h);r=np.where((h<L[0][0])|(h>L[-1][0]),0,r);d=(np.abs(X)<=np.maximum(r,.13))&(r>0);u=np.clip(X/np.maximum(r,.2),-1,1)
    up=prof(L,h+1/K);k=t+force*(1.5-2.3*(u+.32)**2-.5*(u>.72))+np.clip((r-up)*2.2,-1.3,1.6)
    if f is not None: k=f(k,u,h)
    a[d]=np.dstack([pal[np.clip(np.round(k),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[d];return a
def trait(a,pts,ep,mat,t=3.,cx=0):
    H,W=a.shape[:2];k=8;b=np.zeros((H*k,W*k),'uint8');cv2.polylines(b,[np.round([((X+cx+W/2/K)*K*k,(H/K-Y)*K*k) for X,Y in pts]).astype('int32')],False,255,int(ep*k),cv2.LINE_AA);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA)>110;p=np.pad(b,1);s=t+1.5*(b&~p[:-2,1:-1])-1.4*(b&~p[2:,1:-1]);pal=R7(mat);a[b]=np.dstack([pal[np.clip(np.round(s),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[b];return a
def flamme2(a,cx,y,s=1.):
    H,W=a.shape[:2];yy,xx=np.mgrid[:H,:W];h=((H-yy-.5)/K-y)/(2.7*s);X=(xx+.5-W/2)/K-cx-.12*np.sin(h*4)*s;r=.72*s*np.sin(np.clip(h,0,1)**.62*pi)**.8;d=(h>0)&(h<1)&(np.abs(X)<np.maximum(r,.13));k=6.4-np.abs(X)/np.maximum(r,.1)*1.9-np.clip(h-.3,0,1)*5.;a[d]=np.dstack([FEU[np.clip(np.round(k),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[d]
    a[(np.abs(X+.12*np.sin(h*4)*s)<.14)&(h<=.02)&(h>-.16)]=(40,28,18,255);return a
def bougie2(a,cx,y,h,r=.75,s=1.):
    tour2(a,[(y,r),(y+h-.4,r),(y+h,r*.8)],CIR,cx,3.,lambda k,u,H_:k-1.8*(1-np.clip((H_-y)/h,0,1))+1.1*np.clip((H_-y)/h,0,1)+(np.abs(u+.55)<.2)*(H_>y+h*.45)*1.);return flamme2(a,cx,y+h+.35,s)
def croix(m,a,x=0,z=0,y=0,b=None,ang=pi/4): plan(m,x,y,z,a,ang);plan(m,x,y,z,a if b is None else b,ang+pi/2)
def chandelle():
    m=M();a=toile(3,11);tour2(a,[(0,2.7),(.35,2.7),(.6,1.6),(1.1,.6),(2.1,.5),(2.5,1.15),(3.,1.15),(3.4,.55),(4.2,.6),(4.5,1.5),(4.9,1.5)],LAI);bougie2(a,0,4.9,3.,.7);croix(m,a);return m
def chandelier_cinq():
    m=M();a=toile(6.6,14.5);tour2(a,[(0,3.4),(.4,3.4),(.8,2.),(1.4,.7),(3,.55),(3.4,1.2),(4,1.2),(4.5,.5),(6.4,.5),(6.9,1.),(7.4,.6),(8.2,.6),(8.5,1.5),(8.9,1.5)],'fer',t=2.8)
    for s in(-1,1): trait(a,courbe((0,4.4),(s*1.6,2.9),(s*5.2,3.),(s*5.,6.9)),2.3,'fer');trait(a,[(x*s,y) for x,y in spirale(2.5,5.1,1.05,-pi*.5,1.1)],1.5,'fer');tour2(a,[(6.6,.5),(7,.6),(7.3,1.45),(7.7,1.45)],'fer',s*5.);bougie2(a,s*5.,7.7,[2.5,3.][s>0],.68,.85)
    bougie2(a,0,8.9,3.,.75);b=a.copy();croix(m,a,b=b[:,::-1]);return m
def abat(a,y,h,r0,r1,f): return tour2(a,[(y,r0),(y+h,r1)],OPB,0,5.,f,.35)
def lampe_plissee():
    m=M();a=toile(5.4,14);tour2(a,[(0,2.7),(.5,2.7),(.9,1.6),(1.5,.7),(2.4,.6),(3.2,1.5),(4.4,1.7),(5.4,.9),(6,.45),(8,.4)],'bois',t=3.6);L=[(6.2,5.2),(6.9,5.),(8.8,3.9),(10.6,3.1),(12.4,2.7),(12.9,2.8)]
    def f(k,u,h): p=np.sin(np.arcsin(np.clip(u,-1,1))*11);return 5.4+.9*p-2.3*np.abs(u)**2.4-1.5*np.abs((h-9)/4)**2-2.2*((h<6.8)&(h>6.45))-1.9*(h>12.55)
    tour2(a,L,OPB,0,5.,f);tour2(a,[(12.9,.4),(13.2,.75),(13.7,.3)],LAI);croix(m,a);return m
def lampe_vitrail():
    m=M();a=toile(5.7,13);tour2(a,[(0,2.9),(.4,2.9),(.9,1.9),(1.4,.8),(2.6,.55),(3.4,1.05),(4.2,1.05),(5,.5),(7.6,.45)],LAI,t=2.4);L=[(6.4,5.5),(7.2,5.5),(9.2,4.5),(10.8,2.9),(11.6,1.2)];H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K;r=prof(L,h);D=(h>=6.4)&(h<=11.6)&(np.abs(X)<=r);an=np.arcsin(np.clip(X/np.maximum(r,.2),-1,1))/pi*8
    VT=[fixe('6b2016 8f3020 b54a2c d86c3c f0a060'),fixe('38481c 55692a 7a8c3e a5b45e d2d894'),fixe('7a4a14 a87022 d49a3a f0c468 fde8a8'),fixe('8e7a50 b8a474 dccb9c f2e8c4 fffbe6')];rg=np.where(h<7.5,0,np.where(h<8.9,1,np.where(h<10.2,2,3)));v=an+np.where(rg%2==0,0,.5)+.18*np.sin(h*3)*(rg>0);c=np.floor(v).astype(int);w=v-c;pl=((w<.13)|(w>.9)&(rg>1));hb=np.stack([np.abs(h-e)<.13 for e in(7.5,8.9,10.2)]).any(0)
    ch=np.array([[2,3,2,3],[0,1,3,1],[2,0,2,3],[3,1,3,2]]);cc=ch[rg,c%4];kk=np.clip(np.round(3.4-1.6*np.abs(X/np.maximum(r,.2))**2-1.4*np.abs(w-.5)*2+.6),0,4).astype(int);col=np.stack(VT)[cc,kk];col=np.where((pl|hb)[...,None],np.array([46,30,18.]),col);b=(h<6.95);col=np.where(b[...,None],LAI[np.clip(np.round(4.4-1.6*np.abs(X)/5-2*(h<6.65)),0,6).astype(int)],col);a[D]=np.dstack([col,np.full((H,W),255.)]).astype('uint8')[D]
    tour2(a,[(11.5,1.3),(11.9,1.1),(12.2,.4),(12.5,.7),(12.9,.2)],LAI);croix(m,a);return m
def globe_leger():
    m=M();a=toile(5,12);tour2(a,[(0,2.6),(.4,2.6),(.8,1.4),(1.3,.5),(2.4,.45)],'bois',t=3.8);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K;cy=6.6;R=3.7;d=np.hypot(X,h-cy)<R
    n=np.sin(X*1.25+.6)*np.cos((h-cy)*1.05)+.55*np.sin(X*2.3-(h-cy)*1.7+1.2);k=4.2-2.2*((X+1.2)**2+(h-cy-1.2)**2)/14;C1=fixe('8d7448 a88d5c c2a873 d6c08e e5d4a9 f0e4c2 f8f0da');C2=fixe('5c4a24 74602f 8d7940 a59252 bba968 cebf82 ddd09a');g=np.abs(h-cy)<.13
    col=np.where((n>.42)[...,None],C2[np.clip(np.round(k),0,6).astype(int)],C1[np.clip(np.round(k+.4-1.2*g),0,6).astype(int)]);a[d]=np.dstack([col,np.full((H,W),255.)]).astype('uint8')[d];trait(a,[(4.25*cos(t),cy+4.25*sin(t)) for t in np.linspace(-pi*.5,pi*.55,40)],1.7,LAI);tour2(a,[(2.2,.4),(2.9,.7),(3.1,.3)],LAI);tour2(a,[(10.3,.3),(10.8,.65),(11.3,.2)],LAI);croix(m,a);return m
def voilier():
    m=M();a=toile(6.4,13);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K
    def met(d,mat,k): pal=R7(mat);a[d]=np.dstack([pal[np.clip(np.round(np.broadcast_to(k,d.shape)),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[d]
    tour2(a,[(0,2.2),(.6,2.2),(.9,.5),(1.6,.4)],'bois',t=3);ha=3.7+.045*X**2+.35*(X<-3.6);bas=1.4+.11*np.abs(X)**1.7;met((np.abs(X)<5.2)&(h<ha)&(h>bas),'bois',3.4+1.6*(ha-h<.3)-1.*((h-bas)<.5)-.9*(np.abs((h-bas)%.9-.45)<.13))
    for xm,ht in((-2.4,10.2),(.8,12.6)): met((np.abs(X-xm)<.17)&(h>3.4)&(h<ht),'bois',4)
    for xm,y0,y1,w0,w1 in((-2.4,4.3,6.8,1.9,1.6),(-2.4,7.1,9.3,1.5,1.1),(.8,4.4,7.4,2.1,1.8),(.8,7.7,10.1,1.7,1.3),(.8,10.3,12.,1.1,.7)):
        v=(h-y0)/(y1-y0);w=w0+(w1-w0)*v;u=(X-xm-.35)/w;d=(v>0)&(v<1)&(np.abs(u)<1-.12*np.sin(v*pi));met(d,PLUME,4.6-1.5*np.abs(u+.2)-1.1*(v<.14)-.8*(np.abs(u*2%1-.5)<.06))
    d=(X>1.3)&(X<5.9)&(h<10.6-1.42*(X-1.3))&(h>4.1+.1*(X-1.3))&((X-1.3)>(h-4.1)*.1);met(d,PLUME,4.4-.5*(X-1.3)/2);trait(a,[(3.8,4.2),(6.1,5.)],1.4,'bois');plan(m,0,0,0,a,0)
    b=toile(2.4,13);tour2(b,[(0,2.),(.6,2.),(.9,.4)],'bois',t=2.8);tour2(b,[(1.4,.3),(2.4,1.4),(3.9,1.7)],'bois',t=3.);tour2(b,[(4.4,1.7),(5.8,2.),(7.4,1.5)],PLUME,0,3.4);tour2(b,[(7.7,1.3),(9,1.6),(10.1,1.1)],PLUME,0,3.4);plan(m,.8,0,0,b,pi/2);return m
def plume2(a,cx,y,h,p=.16):
    H,W=a.shape[:2];yy,xx=np.mgrid[:H,:W];v=((H-yy-.5)/K-y)/h;X=(xx+.5-W/2)/K-cx-p*h*np.clip(v,0,2)**1.7;w=1.25*np.sin(np.clip((v-.2)/.8,0,1)**.75*pi)**.8;d=(v>.2)&(v<1)&(np.abs(X)<w)&~((np.floor(v*h*K+X*2)%7==0)&(np.abs(X)>w*.55));k=4.6-1.4*(X>0)-.9*(np.floor(v*h*K+np.abs(X)*3)%3==0);a[d]=np.dstack([PLUME[np.clip(np.round(k),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[d];a[(v>0)&(v<.94)&(np.abs(X)<.15)]=(142,116,74,255);return a
def plume_encrier():
    m=M();tourne(m,0,0,0,[(0,1.35),(.3,1.6),(1.3,1.55),(1.7,.8),(2.2,.85)],TE['fer'][[1,2,3,5,7,9,11]],6,2.4,bas=0,haut=1);a=toile(2.6,10.5);plume2(a,-.5,1.6,8.6);croix(m,a);return m
def chouette():
    m=M();a=toile(2.8,7.6);L=[(0,1.7),(.4,2.),(2.4,2.3),(4.2,1.9),(4.9,2.),(6.2,1.9),(6.9,1.2)];f=lambda k,u,h:k-1.1*((np.floor(h*2.2)+np.floor(u*4))%2==0)*((h>.8)&(h<4.2)&(np.abs(u)<.62));tour2(a,L,PORC,0,3.6,f);b=a.copy();H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K
    for s in(-1,1): o=np.hypot(X-s*.85,h-5.5);a[o<.8]=(*LAI[5],255);a[o<.42]=(30,24,20,255);e=(np.abs(X-s*1.45)<.42-(h-6.7)*.3)&(h>6.2)&(h<7.5);a[e]=(*PORC[3],255)
    a[(np.abs(X)<.3-(5.1-h)*.35)&(h<5.1)&(h>4.4)]=(*LAI[4],255);plan(m,0,0,.35,a,0);plan(m,0,0,0,b,pi/2);return m
def buste():
    m=M();a=toile(3.2,10);tour2(a,[(0,1.9),(.6,1.9),(.9,1.2),(1.6,1.1)],PLAT,0,3.2);tour2(a,[(1.6,1.6),(3.,2.6),(4.,2.3),(4.6,1.),(5.4,.85)],PLAT,0,3.4,lambda k,u,h:k-1.*(np.abs(u*1.4+(h-3)*.5)<.14));L=[(5.2,.7),(5.8,1.15),(7.2,1.5),(8.4,1.45),(9.2,.8)];tour2(a,L,PLAT,0,3.7,lambda k,u,h:k-1.7*((np.abs(np.abs(u+.05)-.42)<.13)&(np.abs(h-7.2)<.16))-1.2*((np.abs(u+.05)<.1)&(h>6.4)&(h<7.3))-1.4*((np.abs(u+.05)<.24)&(np.abs(h-6.05)<.13))-1.3*((h>8.)&(np.sin(u*14+h*5)>.35)))
    b=toile(3.2,10);tour2(b,[(0,1.9),(.6,1.9),(.9,1.2),(1.6,1.1)],PLAT,0,2.8);tour2(b,[(1.6,1.2),(3.,1.6),(4.,1.3),(4.6,.9),(5.4,.85)],PLAT,0,2.9);tour2(b,[(5.2,.7),(5.8,1.2),(7.2,1.6),(8.4,1.5),(9.2,.8)],PLAT,0,3.1,lambda k,u,h:k-1.2*(np.sin(u*13+h*5)>.35)*(h>7));plan(m,0,0,0,a,0);plan(m,0,0,0,b,pi/2);return m
def poser(m,w,d,im,y=.06,a=0.,x=0,z=0):
    c,s=cos(a),sin(a);P=lambda X,Z:(x+X*c+Z*s,y,z-X*s+Z*c);q(m,[P(-w/2,d/2),P(w/2,d/2),P(w/2,-d/2),P(-w/2,-d/2)],im,5)
def feuille(w,h,g,t=9.6,lignes=1,marge=3):
    r=np.random.default_rng(g);W,H=int(w*K),int(h*K);k=t+r.normal(0,.35,(H,W));k[0]-=.9;k[-1]-=1.4;k[:,-1]-=1.
    if lignes:
        for y in range(marge+1,H-marge,3): e=W-marge-int(r.integers(0,W//3));k[y,marge:e]-=3.6*(r.random(e-marge)>.16)
    return T('lin',k)
def journal():
    m=M();a=feuille(8.6,6.4,4,8.8,0);H,W=a.shape[:2];r=np.random.default_rng(3);k=np.full((H,W),8.8)+r.normal(0,.3,(H,W));k[2:4,3:W-3]=3.4
    for c in range(3):
        x=3+c*11
        for y in range(6,H-2,2): k[y,x:x+9]-=3.*(r.random(9)>.2)
    yy,xx=np.mgrid[:H,:W];im=(xx>14)&(xx<23)&(yy>8)&(yy<17);k[im]=3.+2.6*(np.hypot(xx-18.5,yy-12)<3)[im];k[:,W//2-1]-=1.2;poser(m,8.6,6.4,T('lin',k),.12,.3);poser(m,8.2,6,feuille(8.2,6,9,7.4,0),.05,.12);return m
def lettres():
    m=M()
    for i,(x,z,w,h,a) in enumerate(((-2,.8,4.6,6.2,.5),(1.9,-.9,5.,3.6,-.35),(.3,1.5,4.4,6,-1.1))):
        im=feuille(w,h,i+20,9.4-.7*i,i!=1)
        if i==1: H,W=im.shape[:2];y,x_=np.mgrid[:H,:W];e=np.abs(y-H*.62*(1-np.abs(x_-W/2+.5)/(W/2)))<.6;im[e]=T('lin',np.full((1,1),5.))[0,0];s=np.hypot(x_-W/2,y-H*.6)<2.4;im[s]=T('rouge',np.full((1,1),6.))[0,0];im[np.hypot(x_-W/2+.8,y-H*.6+.8)<.8]=T('rouge',np.full((1,1),9.))[0,0]
        poser(m,w,h,im,.05+.05*i,a,x,z)
    return m
def livre(m,y,w,h,d,mat,a=0.,x=0,z=0,g=0):
    """livre a plat : couverture, dos a gauche, tranches claires"""
    c,s=cos(a),sin(a);P=lambda X,Y,Z:(x+X*c+Z*s,y+Y,z-X*s+Z*c);W,D,Hh=w/2,d/2,h;co=np.full((int(d*K),int(w*K)),5.);r=np.random.default_rng(g);co+=r.normal(0,.35,co.shape);co[0]+=1.2;co[-1]-=1.2;im=T(mat,co);H_,W_=co.shape;yy,xx=np.mgrid[:H_,:W_];b=np.minimum(np.minimum(xx,W_-1-xx),np.minimum(yy,H_-1-yy));o=(b==2)|(np.abs(np.abs(xx-(W_-1)/2)+np.abs(yy-(H_-1)/2)*.8-3)<.5);im[o]=T('or',np.full((1,1),6.))[0,0]
    q(m,[P(-W,Hh,D),P(W,Hh,D),P(W,Hh,-D),P(-W,Hh,-D)],im,0);do=np.full((max(2,int(h*K)),int(d*K)),4.4);do[0]+=1.3;do[-1]-=1.2;di=T(mat,do)
    for e in(.16,.3,.7,.84): di[:,int(e*di.shape[1])]=T('or',np.full((1,1),6.))[0,0]
    q(m,[P(-W,0,-D),P(-W,0,D),P(-W,Hh,D),P(-W,Hh,-D)],di,0)
    def tr(n): k=np.full((max(3,int(h*K)),n),8.6);k[1::2]-=1.1;t=T('lin',k);t[0]=t[-1]=T(mat,np.full((1,1),4.))[0,0];return t
    q(m,[P(-W,0,D),P(W,0,D),P(W,Hh,D),P(-W,Hh,D)],tr(int(w*K)),0);q(m,[P(W,0,D),P(W,0,-D),P(W,Hh,-D),P(W,Hh,D)],tr(int(d*K)),0);q(m,[P(W,0,-D),P(-W,0,-D),P(-W,Hh,-D),P(W,Hh,-D)],tr(int(w*K)),0)
def un_livre(mat): m=M();livre(m,0,4.6,1.4,6.2,mat);return m
def livres_travers(): m=M();livre(m,0,5.4,1.5,7,'cuir',.25,g=1);livre(m,1.5,5,1.2,6.4,'vert',-.35,.2,.1,2);livre(m,2.7,4.4,1.3,5.8,'rouge',.7,-.2,.2,3);return m
def livre_ouvert():
    m=M();pave(m,-4.6,0,-3.3,4.6,.3,3.3,5.,mat='cuir',g=61)
    for s in(-1,1):
        im=feuille(4.3,6,31+s,9.8,1);x0,x1=(0,4.35);A=[(s*x0,1.05),(s*2.,1.25),(s*x1,.75)]
        for i in range(2):
            (a,ya),(b,yb)=A[i],A[i+1];W=im.shape[1];n0,n1=(i*W//2,(i+1)*W//2);pc=im[:,n0:n1] if s>0 else im[:,W-n1:W-n0];p=[(a,ya,3),(b,yb,3),(b,yb,-3),(a,ya,-3)] if s>0 else [(b,yb,3),(a,ya,3),(a,ya,-3),(b,yb,-3)];q(m,p,pc,0)
        k=np.full((3,24),8.);k[1]-=1.4;f=[(s*x1,.3,3*s),(s*x1,.3,-3*s),(s*x1,.75,-3*s),(s*x1,.75,3*s)];q(m,f,T('lin',k),0)
        for z in(1,-1): k=np.full((4,17),8.2);k[1::2]-=1.2;f=[(0,.3,3*z),(s*x1,.3,3*z),(s*x1,.75,3*z),(0,1.05,3*z)];q(m,f if s*z>0 else [f[1],f[0],f[3],f[2]],T('lin',k),0)
    return m
def lunettes():
    m=M();a=toile(2.5,2.4);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K
    for s in(-1,1): o=np.hypot((X-s*1.25)*1.0,h-1.2);a[(o<1.05)&(o>.72)]=(*LAI[4],255);a[(o<1.05)&(o>.72)&(h>1.6)]=(*LAI[6],255)
    a[(np.abs(X)<.35)&(np.abs(h-1.5)<.16)]=(*LAI[5],255);q(m,[(-2.5,0,.9),(2.5,0,.9),(2.5,2.3,.6),(-2.5,2.3,.6)],a,5);b=lisse(.3,3.4,LAI,lambda u,v:np.full(np.shape(u+v),4.))
    for s in(-1,1): q(m,[(s*2.3-.12,1.35,.75),(s*2.3+.12,1.35,.75),(s*1.7+.12,.12,-2.9),(s*1.7-.12,.12,-2.9)],b,5)
    return m
def tasse():
    m=M();tourne(m,0,0,0,[(0,1.2),(.25,1.9),(.55,2.3)],PORC,8,3.8,bas=0,haut=1);tourne(m,0,.5,0,[(0,.7),(.3,.8),(1.1,1.25),(1.9,1.4)],PORC,8,4.1,bas=0);P=lambda i,r:(r*sin(2*pi*(i+.5)/8),2.1,r*cos(2*pi*(i+.5)/8));t=fixe('3a1e10 4a2814 5c3418 6e4120 7e4d28 8e5a30 9e683c')
    for i in range(3): q(m,[P(i,1.33),P(i+1,1.33),P(6-i,1.33),P(7-i,1.33)],rgba(np.tile(t[3+i%2],(3,4,1))),0)
    a=toile(1.,1.6);trait(a,[(-.9,.3),(.1,.2),(.55,.8),(.1,1.35),(-.9,1.4)],1.5,PORC,4.);q(m,[(1.1,.6,0),(3.1,.6,0),(3.1,2.2,0),(1.1,2.2,0)],a,5);return m
def theiere():
    m=M();tourne(m,0,0,0,[(0,1.7),(.4,1.9),(1.8,2.9),(3.2,2.7),(4.3,1.5)],PORC,8,3.7,bas=0);tourne(m,0,4.3,0,[(0,1.6),(.5,1.2),(.9,.4),(1.2,.6),(1.6,.2)],LAI,6,3.6,bas=0);a=toile(5.2,6.4);trait(a,courbe((-2.3,1.7),(-4.,1.7),(-3.6,3.9),(-4.8,4.6)),3.6,PORC,3.6);trait(a,courbe((2.2,3.9),(5.2,4.9),(5.,1.),(2.4,1.5)),2.4,LAI,3.6);plan(m,0,0,0,a,0);return m
def biscuits():
    m=M();tourne(m,0,0,0,[(0,1.6),(.3,2.4),(.7,3.3)],PORC,8,3.9,bas=0,haut=1);B=fixe('5c3a18 7a5024 966832 b28245 c99c5c dcb67a ead0a0')
    for i,(x,z,y) in enumerate(((-1.2,.6,.7),(1.1,.7,.7),(.1,-1.2,.7),(0,.3,1.25))): tourne(m,x,y,z,[(0,1.15),(.35,1.2),(.55,.95)],B,6,3.6-.3*(i%2),bas=0,haut=1)
    return m
def fiole(mat,forme):
    m=M();L=[[(0,1.4),(.3,1.6),(2.6,1.6),(3.4,.6),(4.6,.6)],[(0,1.2),(.6,2.),(1.9,2.),(3.2,.6),(5.2,.55)],[(0,1.3),(3.6,1.1),(4.2,.55),(4.8,.55)]][forme];H=L[-1][0];a=toile(2.3,H+1.4);n=H*.5;tour2(a,L,mat,0,3.2,lambda k,u,h:np.where(h<n,k+.2-.9*(np.abs(h-n)<.14),k+1.7)+1.7*(np.abs(u+.5)<.14));tour2(a,[(H,.5),(H+.9,.6),(H+1.1,.5)],'bois',t=4.)
    if forme!=1:
        A,W=a.shape[:2];y,x=np.mgrid[:A,:W];h=(A-y-.5)/K;X=(x+.5-W/2)/K;e=(np.abs(X)<.9)&(np.abs(h-1.5)<.65);a[e]=T('lin',np.full((1,1),9.))[0,0];a[e&(np.abs(h-1.6)<.13)&(np.abs(X)<.6)]=T('lin',np.full((1,1),4.))[0,0]
    croix(m,a);return m
def cadre_photo():
    m=M();W,H=22,28;y,x=np.mgrid[:H,:W];b=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y));k=5.+1.8*((b==0)|(b==3))-1.6*(b==4)+1.*((x+y)%4==0)*((b==1)|(b==2));im=T('or',k);s=fixe('4a3c2c 6a5740 8a7456 a99270 c6b18e dccbaa ece0c6');u=(x-10.5)/6;v=(y-10)/6;kk=4.6-.5*np.abs(u);kk=np.where((v>.3)&(np.abs(u)<np.minimum(.3+(v-.3)*1.6,.85)),1.3,kk);kk=np.where((np.abs(u)<.16)&(v>.3)&(v<.75),5.6,kk);kk=np.where(np.hypot(u,(v+.38)*.9)<.46,.9,kk);kk=np.where(np.hypot(u,(v+.2)*.85)<.36,5.6,kk);p=b>4;im[p]=rgba(s[np.clip(np.round(kk),0,6).astype(int)])[p]
    z=lambda Y:1.1-.32*Y;q(m,[(-2.75,0,z(0)),(2.75,0,z(0)),(2.75,6.8,z(6.8)),(-2.75,6.8,z(6.8))],im,0);q(m,[(2.75,0,z(0)-.4),(-2.75,0,z(0)-.4),(-2.75,6.8,z(6.8)-.4),(2.75,6.8,z(6.8)-.4)],T('bois',np.full((H,W),4.)),0);c=T('or',np.full((28,2),4.))
    for s_ in(-1,1): f=[(s_*2.75,0,z(0)-.4),(s_*2.75,0,z(0)),(s_*2.75,6.8,z(6.8)),(s_*2.75,6.8,z(6.8)-.4)];q(m,f if s_<0 else [f[1],f[0],f[3],f[2]],c,0)
    q(m,[(-2.75,6.8,z(6.8)),(2.75,6.8,z(6.8)),(2.75,6.8,z(6.8)-.4),(-2.75,6.8,z(6.8)-.4)],T('or',np.full((2,22),7.)),0);q(m,[(-.6,0,-2.6),(.6,0,-2.6),(.5,5,z(5)-.4),(-.5,5,z(5)-.4)],T('bois',np.full((20,4),4.)),5);return m
def loupe():
    m=M();a=toile(1.8,7);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K;o=np.hypot(X,h-5.2);a[o<1.4]=(206,222,220,255);a[(o<1.4)&(X+h-5.2>.7)]=(236,244,240,255);a[(o<1.75)&(o>=1.35)]=(*LAI[4],255);a[(o<1.75)&(o>=1.35)&(X-h+5.2<-.6)]=(*LAI[6],255);tour2(a,[(0,.35),(.5,.5),(2.6,.35),(3.7,.3)],'bois',t=3.8);poser(m,3.6,7,a,.14,.6);return m
def coffret_bijoux():
    m=M();pave(m,-2.6,0,-1.7,2.6,2.4,1.7,5.4,sans='u',g=71);pave(m,-2.8,2.4,-1.9,2.8,3.3,1.9,6.4,g=72);q(m,[(-.5,1.5,1.93),(.5,1.5,1.93),(.5,2.9,1.93),(-.5,2.9,1.93)],T('or',np.array([[7,8,8,6],[6,7,7,5],[6,2,2,5],[6,2,3,5],[5,6,5,4.]])),0)
    for s in(-1,1): q(m,[(s*2.1-.3,0,1.93),(s*2.1+.3,0,1.93),(s*2.1+.3,3.3,1.93),(s*2.1-.3,3.3,1.93)],T('or',np.tile([[7.,5.]],(13,1))),0)
    return m
def valise():
    m=M();pave(m,-5,0,-1.7,5,6.4,1.7,5.6,mat='cuir',g=73)
    for s in(-1,1):
        for z,f in((1.76,0),(-1.76,1)): p=[(s*2.9-.5,0,z),(s*2.9+.5,0,z),(s*2.9+.5,6.4,z),(s*2.9-.5,6.4,z)];im=T('cuir',np.tile([[4.,3.,3.,2.]],(26,1)));im[5:8,1:3]=T('or',np.full((1,1),8.))[0,0];q(m,p if not f else [p[1],p[0],p[3],p[2]],im,0)
        q(m,[(s*2.9-.5,6.45,1.7),(s*2.9+.5,6.45,1.7),(s*2.9+.5,6.45,-1.7),(s*2.9-.5,6.45,-1.7)],T('cuir',np.full((14,4),3.4)),0)
    a=toile(2.,1.6);trait(a,[(-1.5,0),(-1.4,1.1),(1.4,1.1),(1.5,0)],2.2,'cuir',3.);q(m,[(-2,6.4,0),(2,6.4,0),(2,8,0),(-2,8,0)],a,5);return m
def violette():
    m=M();tourne(m,0,0,0,[(0,1.5),(2.2,2.1),(2.3,2.4),(3.,2.5)],fixe('4a2214 64301c 7e4026 975232 ae6842 c48058 d69a74'),8,3.3,bas=0,haut=1);r=np.random.default_rng(8);F=fixe('1c2e14 28401c 365426 486a32 5e8240 789a54 96b46e');V=fixe('3c2454 573674 745094 9270b0 b092c8 ccb2dc e4d2ee')
    def touffe():
        a=toile(4.6,7.6);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K
        for i in range(26): an=r.uniform(.12,pi-.12);d=r.uniform(.8,3.3);cx,cy=d*cos(an)*1.05,2.8+d*sin(an)*.85;t=r.uniform(-.9,.9)+an-pi/2;u=(X-cx)*cos(t)+(h-cy)*sin(t);v=-(X-cx)*sin(t)+(h-cy)*cos(t);e=(u/.95)**2+(v/.75)**2<1;k=2.2+r.uniform(0,1.8)+.5*(cy-3)+.9*(v>0)-1.2*(np.abs(u)<.12);a[e]=np.dstack([F[np.clip(np.round(k),0,6).astype(int)],np.full((H,W),255.)]).astype('uint8')[e]
        for i in range(8): an=r.uniform(.4,pi-.4);d=r.uniform(1.8,3.6);cx,cy=d*cos(an),3.2+d*sin(an);o=np.hypot(X-cx,h-cy);w=np.arctan2(h-cy,X-cx);e=o<.78*(.72+.28*np.abs(np.cos(w*2.5+i)));a[e]=(*V[3+i%3],255);a[o<.2]=(236,200,90,255)
        return a
    croix(m,touffe(),b=touffe());return m
def sonnette():
    m=M();tourne(m,0,0,0,[(0,1.9),(.5,1.9),(.9,1.6),(.9,1.5),(2.,1.2),(2.5,.4),(2.8,.35),(3.1,.55),(3.4,.2)],LAI,8,3.4,bas=0);return m
def rouleaux():
    m=M()
    for i,(x,z,a,L,y) in enumerate(((-1.2,.4,.2,7,0),(1.1,-.3,-.15,6.2,0),(0,.1,.5,6.6,1.5))):
        c,s=cos(a),sin(a);n=6;P=lambda k,e:(x+.95*cos(2*pi*(k+.5)/n)*c+e*s,y+.85+.95*sin(2*pi*(k+.5)/n),z-.95*cos(2*pi*(k+.5)/n)*s+e*c)
        for k in range(n): im=T('lin',np.full((3,int(L*K)),7.6+1.8*sin(2*pi*(k+1)/n)));w=im.shape[1]//2;im[:,w-1:w+2]=T('rouge',np.full((1,1),5.5+1.5*sin(2*pi*(k+1)/n)))[0,0];q(m,[P(k,-L/2),P(k,L/2),P(k+1,L/2),P(k+1,-L/2)][::-1],im,1)
        for e in(-1,1): im=T('lin',np.array([[8,6,8,8],[6,9,6,8],[8,6,4,8],[8,8,8,8.]]));f=[P(k,e*L/2) for k in(0,1,2,3)];g=[P(k,e*L/2) for k in(3,4,5,0)];q(m,f,im,1);q(m,g,im,1)
    return m
def mortier():
    m=M();G=fixe('34363a 484a4e 5e6064 76787a 8e8f8e a6a6a2 bebdb6');tourne(m,0,0,0,[(0,1.8),(.5,1.8),(.9,1.2),(2.4,2.1),(3.3,2.3)],G,8,3.2,bas=0,haut=1);a=toile(2.6,6);trait(a,[(-.2,2.9),(1.6,5.4)],3.4,G,3.6);plan(m,.2,0,0,a,.5);return m
def montre():
    m=M();a=toile(1.7,4.4);H,W=a.shape[:2];y,x=np.mgrid[:H,:W];h=(H-y-.5)/K;X=(x+.5-W/2)/K;o=np.hypot(X,h-1.6);a[o<1.6]=(*LAI[4],255);a[(o<1.6)&(h-X>2.6)]=(*LAI[6],255);a[o<1.2]=(240,234,214,255);a[(np.abs(X)<.13)&(h>1.6)&(h<2.5)]=(40,30,24,255);a[(np.abs(h-1.6)<.13)&(X>0)&(X<.7)]=(40,30,24,255);a[(np.abs(X)<.35)&(h>3.1)&(h<3.7)]=(*LAI[5],255);poser(m,3.4,4.4,a,.35,-.4);b=toile(3,3);trait(b,courbe((-2.6,.4),(-1,2.8),(1.4,-.6),(2.6,2.4)),1.3,LAI,4.);poser(m,6,3,b,.08,.5,1.6,-2.4);return m
# ---------------------------------------------------------------- contenu des meubles garnis
def rang(w,g,h=8.,pen=0):
    """livres debout : une boite, dos peints ; le dessus montre les tranches"""
    m=M();a=bl.livres(w,h,g);q(m,[(-w/2,0,1.9),(w/2,0,1.9),(w/2,h,1.9),(-w/2,h,1.9)],np.where((a[...,:3].astype(int).sum(-1)<=int(TE['bois'][0].sum())+3)[...,None],0,a).astype('uint8'),3);yy,xx=np.mgrid[:12,:a.shape[1]];ht=(a[...,:3].astype(int).sum(-1)>int(TE['bois'][0].sum())+3).argmax(0).max();y=h-ht/K-.5;q(m,[(-w/2,y,1.85),(w/2,y,1.85),(w/2,y,-2.2),(-w/2,y,-2.2)],T('lin',6.5-1.6*(xx%5==0)),0)
    for s in(-1,1): p=[(s*w/2,0,-2.2),(s*w/2,0,1.88),(s*w/2,y,1.88),(s*w/2,y,-2.2)];q(m,p if s<0 else [p[1],p[0],p[3],p[2]],T(['cuir','rouge','vert'][g%3],np.full((int(y*K),16),3.6)),0)
    return m
def assiettes(): m=M();[tourne(m,0,.55*i,0,[(0,1.3),(.5,2.5)],PORC,8,3.4+.3*(i%2),bas=0,haut=i==4) for i in range(5)];return m
def assiette_debout():
    m=M();y,x=np.mgrid[:22,:22];o=np.hypot(x-10.5,y-10.5);k=4.6-.12*(x-y)/2-.9*(np.abs(o-7)<.6);im=rgba(PORC[np.clip(np.round(k),0,6).astype(int)]);im[(np.abs(o-9)<.7)&((np.arctan2(y-10.5,x-10.5)*8/pi).round()%2==0)]=(74,98,140,255);im[(o<3.6)&(np.abs(np.sin(np.arctan2(y-10.5,x-10.5)*2.5))*3.4>o)]=(74,98,140,255);im[o>10.8]=0;z=lambda Y:.9-.28*Y;q(m,[(-2.75,0,z(0)),(2.75,0,z(0)),(2.75,5.5,z(5.5)),(-2.75,5.5,z(5.5))],im,5);return m
def soupiere(): m=M();tourne(m,0,0,0,[(0,1.6),(.5,1.2),(1.1,2.4),(2.6,2.9),(3,3.1),(3.1,2.9),(4.2,1.8),(4.5,.5),(5.2,.7),(5.5,.2)],PORC,8,3.8,bas=0);return m
def linge(g):
    """draps plies : bords nets, un pli par epaisseur"""
    m=M();r=np.random.default_rng(g);y=0
    for i in range(3):
        h=r.uniform(1.1,1.5);e=r.uniform(0,.25);x0,x1=-2.7+e,2.7-e;mat='lin' if g<3 or i==1 else ['bleu','','rouge'][i];t=[10.2,8.8,11.][(i+g)%3] if mat=='lin' else 7.
        k=np.full((max(4,int(h*4)),int((x1-x0)*4)),t);k[0]+=1;k[-1]-=2.2;k[len(k)//2]-=.9;c=np.full((k.shape[0],18),t-1.);c[-1]-=1.8;q(m,[(x0,y,2.2),(x1,y,2.2),(x1,y+h,2.2),(x0,y+h,2.2)],T(mat,k),0)
        for s_ in(-1,1): X=x0 if s_<0 else x1;p=[(X,y,-2.3),(X,y,2.2),(X,y+h,2.2),(X,y+h,-2.3)];q(m,p if s_<0 else [p[1],p[0],p[3],p[2]],T(mat,c),0)
        if i==2: k=np.full((18,20),t+.6);k[:,9]-=1.;k[8]-=1.;q(m,[(x0,y+h,2.2),(x1,y+h,2.2),(x1,y+h,-2.3),(x0,y+h,-2.3)],T(mat,k),0)
        else: q(m,[(x0,y+h,2.2),(x1,y+h,2.2),(x1,y+h,-2.3),(x0,y+h,-2.3)],T(mat,np.full((4,4),t-1.5)),0)
        y+=h
    return m
def panier():
    m=M();O=fixe('3e2a14 57401f 70552c 8a6c3a a3844a ba9d60 d0b67c');tourne(m,0,0,0,[(0,1.9),(1.4,2.4),(2.8,2.6),(3.2,2.7)],O,8,3.2,bas=0,haut=1);a=toile(2.8,6);trait(a,[(2.5*cos(t),3+2.8*sin(t)) for t in np.linspace(0,pi,20)],1.8,O,3.6);plan(m,0,0,0,a,0);return m
def mineral():
    m=M();C=fixe('2c2440 44385e 5e5080 7c6ca2 9c8ec2 beb2dc e0daf2');tourne(m,0,0,0,[(0,1.7),(.6,1.5)],'x' and fixe('2a2622 3a342e 4c453d 60574c 766b5e 8c8072 a49888'),6,3,bas=0,haut=1)
    for x,z,h,r in((0,0,4.2,.8),(-.9,.3,2.6,.6),(.8,.4,3.,.55),(.2,-.8,2.4,.5)): tourne(m,x,.4,z,[(0,r),(h*.7,r*.9),(h,.1)],C,5,3.4,bas=0)
    return m
def coquille(): m=M();C=fixe('7a5a44 9c7a5e ba9878 d2b496 e4ccb2 f0decb f9efe2');a=toile(2.6,4);[trait(a,[(0,.2),(2.3*cos(t),.2+3.4*sin(t))],3.4,C,3.+1.2*(i%2)) for i,t in enumerate(np.linspace(.5,pi-.5,9))];z=lambda Y:.7-.35*Y;q(m,[(-2.6,0,z(0)),(2.6,0,z(0)),(2.6,4,z(4)),(-2.6,4,z(4))],a,5);return m
# id, nom, fonction, lumiere
CAT=[('chandelle','Chandelle',chandelle,11),('chandelier_cinq','Chandelier à cinq branches',chandelier_cinq,14),('lampe_plissee','Lampe à abat-jour plissé',lampe_plissee,14),('lampe_vitrail','Lampe à vitrail',lampe_vitrail,14),('plume_encrier',"Plume dans l'encrier",plume_encrier,0),('journal','Journal',journal,0),('lettres','Lettres éparses',lettres,0),
 ('livre_ouvert','Livre ouvert',livre_ouvert,0),('lunettes','Lunettes',lunettes,0),('livre_cuir','Livre de cuir',lambda:un_livre('cuir'),0),('livre_vert','Livre vert',lambda:un_livre('vert'),0),('livre_rouge','Livre rouge',lambda:un_livre('rouge'),0),('livres_travers','Livres en travers',livres_travers,0),('tasse','Tasse de thé',tasse,0),('theiere','Théière',theiere,0),('biscuits','Assiette de biscuits',biscuits,0),
 ('fiole_verte','Fiole verte',lambda:fiole('vert',0),0),('fiole_ambre','Fiole ambrée',lambda:fiole(fixe('5a2c0c 7c4212 9e5c1c c07a2c d89a48 ecba70 f8d8a0'),1),0),('fiole_bleue','Fiole bleue',lambda:fiole('bleu',2),0),('cadre_photo','Cadre photo',cadre_photo,0),('loupe','Loupe',loupe,0),('coffret_bijoux','Petit coffret',coffret_bijoux,0),('valise','Valise',valise,0),('violette','Violette en pot',violette,0),('sonnette','Sonnette de table',sonnette,0),
 ('rouleaux','Rouleaux de parchemin',rouleaux,0),('mortier','Mortier',mortier,0),('montre','Montre à gousset',montre,0),('globe_leger','Petit globe',globe_leger,0),('voilier','Maquette de voilier',voilier,0),('chouette','Chouette de porcelaine',chouette,0),('mineral','Cristaux',mineral,0),('coquille','Coquillage',coquille,0)]
GARNI=[(f'ga_livres_{i}',lambda w=w,i=i,h=h:rang(w,40+i,h)) for i,(w,h) in enumerate(((3.4,5.4),(5.6,5.8),(4.2,7.4),(6.6,7.8),(5,9.6)))]+[('ga_assiettes',assiettes),('ga_assiette',assiette_debout),('ga_soupiere',soupiere),('ga_linge_0',lambda:linge(0)),('ga_linge_1',lambda:linge(1)),('ga_linge_2',lambda:linge(4)),('ga_panier',panier)]
SETS=[('Livres','ga_livres_0 ga_livres_1 ga_livres_2 ga_livres_3 ga_livres_4 ga_livres_1 ga_livres_3 livres_travers rouleaux'),('Vaisselle','ga_assiettes ga_assiette ga_assiette ga_soupiere tasse tasse theiere ga_assiettes'),('Fioles','fiole_verte fiole_ambre fiole_bleue fiole_verte fiole_ambre mortier fiole_bleue'),('Linge','ga_linge_0 ga_linge_1 ga_linge_2 ga_linge_0 ga_panier'),('Curiosités','mineral coquille chouette globe_leger voilier coffret_bijoux ga_livres_1 cadre_photo fiole_ambre livres_travers mineral'),('Un peu de tout','ga_livres_1 ga_livres_3 coffret_bijoux ga_livres_2 violette livres_travers cadre_photo ga_panier fiole_verte ga_livres_0 rouleaux chouette')]
if __name__=='__main__':
    import oeil;U=lambda m:[(v/16,im,uv,1 if d in(1,5) else 0,d in(0,1)) for v,im,uv,d in m.f];L=[]
    for i,f in [(c[0],c[2]) for c in CAT]+GARNI: Q=U(f());o=oeil.Oeil(Q);L.append((f'{i} {len(Q)}',o,o.c+np.array([.75,.75,1.7])*max(o.R,.12),o.c,58))
    oeil.planche(L,300,8).save('/tmp/po.png')
