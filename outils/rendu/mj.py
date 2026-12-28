"""Meubles recus (modeles Blockbench) : lecture, repeinture par matiere ; et petits decors dans les memes palettes. 64 px par bloc, 13 tons par matiere."""
import json,glob,sys,os
import numpy as np
from math import *
from PIL import Image,ImageDraw,ImageFont
import pd, mb
from mb import M,O,flou,biseau,rendu,gaussian_filter
Z='/home/claude/ateliers1896/meubles/recus/';B='/home/claude/ateliers1896/src/main/generated/assets/ateliers1896/textures/block/'
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
TE={k:np.array([hx(c) for c in v]) for k,v in json.load(open(Z+'teintes.json')).items()}
for n,s in dict(lin='',ocre2='',terre='2a1610 4a2618 6b3a24 8a5034 a56a48 bd8863 d8ae8a',lavande='1f1a2e 322a45 483f5e 62587a 7d7394 9b92ac bdb6c6').items():
    pd.NOMS.append(n);pd.R7=np.vstack([pd.R7,[pd.h(s)] if s else [TE[dict(lin='lin',ocre2='ocre')[n]][::2]]])
def tons(n):
    a=pd.R7[pd.NOMS.index(n)];k={'or_':'or','cognac':'cuir','ocre2':'ocre'}.get(n,n)
    if k in TE and k!='ocre' or n=='ocre2': return TE[k].astype(float)
    return np.array([a[i//2] if i%2==0 else (a[i//2]+a[i//2+1])/2 for i in range(13)]).round()
R13=np.array([tons(n) for n in pd.NOMS])
def im13(s): q=np.clip((np.clip(s.t,0,.999)*13).astype(int),0,12);return Image.fromarray(np.dstack([R13[s.m,q],s.a*255]).astype('uint8'),'RGBA')
pd.O.im=im13
# ------------------------------------------------ peinture d'une texture recue
IDX={tuple(c):(m,i) for m,v in TE.items() for i,c in enumerate(v)}
VELOURS=dict(velours_bleu='0d101c 171f35 24314f 35466b 4b5e84 6c7ea0 9ba9c0',velours_bordeaux='1a070c 330d17 501722 6e2430 8c3843 aa5a60 c98c8c',velours_moutarde='261a0c 443015 654a20 846533 a0804a bb9d6b d6c199',noyer='120c0a 211613 33231c 473228 5d4435 765a47 947962',acajou='1f0b08 38140e 562218 733324 8f4a34 a96849 c79070',ivoire='')
def rampe(s): a=np.array(pd.h(s),float);return np.array([a[i//2] if i%2==0 else (a[i//2]+a[i//2+1])/2 for i in range(13)])
def bloc(nom):
    a=np.array(Image.open(B+nom+'.png').convert('RGB')).astype(float);a=a[:a.shape[1]];return np.repeat(np.repeat(a,2,0),2,1) if a.shape[0]==32 else a
def peindre(im,modeles,**choix):
    """matiere=rampe de 13 tons, ou matiere='bloc:nom' : la texture du bloc, ombree par le ton d'origine"""
    a=np.array(im.convert('RGBA'));o=a.copy();H,W=a.shape[:2];c=a[...,:3].astype(int);cl=(c[...,0]<<16)|(c[...,1]<<8)|c[...,2]
    couche=np.zeros((H,W),bool) # fil du bois couche ou debout, face par face
    for m in modeles:
        for e in m['elements']:
            for f in e['faces'].values():
                u=[int(round(v*W/16)) for v in f['uv']];x0,x1=sorted((u[0],u[2]));y0,y1=sorted((u[1],u[3]));q=c[y0:y1,x0:x1].sum(2).astype(float)
                if q.size>4: couche[y0:y1,x0:x1]=(np.abs(np.diff(q,axis=1)).mean() if q.shape[1]>1 else 9)<(np.abs(np.diff(q,axis=0)).mean() if q.shape[0]>1 else 0)
    yy,xx=np.mgrid[0:H,0:W]
    for mat,ch in choix.items():
        L=TE[mat][:].dot([.3,.59,.11])
        for i,k in enumerate(TE[mat]):
            K=(cl==((int(k[0])<<16)|(int(k[1])<<8)|int(k[2])))&(a[...,3]>0)
            if isinstance(ch,str):
                t=bloc(ch);n=t.shape[0];p=np.where(couche[...,None],t.transpose(1,0,2)[yy%n,xx%n],t[yy%n,xx%n]) if mat=='bois' else t[yy%n,xx%n];s=min(1.75,.22+.78*L[i]/L[7]);o[K,:3]=np.clip(p[K]*s,0,255)
            else: o[K,:3]=ch[i]
    return Image.fromarray(o)
def rot(v,r):
    o=np.array(r['origin'],float);v=v-o;A=[(r['axis'],r['angle'])] if 'axis' in r else [(k,r.get(k,0)) for k in 'xyz']
    for k,g in A:
        c,s=cos(radians(g)),sin(radians(g));R={'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[k];v=v@np.array(R).T
        if r.get('rescale'): v=v*np.array([1 if q==k else 1/max(abs(c),abs(s)) for q in 'xyz'])
    return v+o
def charge(nom,morceaux=None,**choix):
    """morceaux : [(fichier, decalage)] ; rend le meuble, avant vers nous, centre"""
    m=M();mo=morceaux or [(nom,(0,0,0))];js={n:json.load(open(f'{Z}{nom}/{n}.json')) for n,_ in mo};tx={}
    for n in js:
        p=js[n]['textures']['0'].split('/')[-1];im=Image.open(f'{Z}{nom}/{p}.png');tx[n]=np.asarray(peindre(im,js.values() if len(set(js))>1 else [js[n]],**choix) if choix else im.convert('RGBA'))
    for n,d in mo:
        for e in js[n]['elements']:
            (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']
            F=dict(north=[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],south=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],west=[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],east=[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
            for k,f in e['faces'].items():
                v=np.array(F[k],float);u0,v0,u1,v1=[q/16 for q in f['uv']];uv=np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]);uv=np.roll(uv,-(f.get('rotation',0)//90),0)
                if 'rotation' in e: v=rot(v,e['rotation'])
                v=v+np.array(d)*16-np.array([8,0,8]);v=v*np.array([-1,1,-1]);m.f.append((v,tx[n],uv,3))
    xs=np.concatenate([f[0] for f in m.f]);cx=(xs[:,0].min()+xs[:,0].max())/2 if morceaux or True else 0;m.f=[(f[0]-np.array([cx,0,0]),*f[1:]) for f in m.f];return m
def canape_(nom,n=1,**k): return charge(nom,[(nom+'_droite',(0,0,0))]+[(nom+'_milieu',(i+1,0,0)) for i in range(n)]+[(nom+'_gauche',(n+1,0,0))],**k)
# ------------------------------------------------ petits decors
def croix(m,o,x=0,y=0,z=0,a=45,fl=1):
    w,h=o.w/4,o.h/2
    for g in(a,a+90): c,s=cos(radians(g))*w,sin(radians(g))*w;m.quad((x-c,y,z+s),(x+c,y,z-s),(x+c,y+h,z-s),(x-c,y+h,z+s),o,dbl=5)
    return m
def sol(m,o,x=0,z=0,y=.1,a=0):
    w,h=o.w/4,o.h/4;c,s=cos(radians(a)),sin(radians(a));p=lambda u,v:(x+u*c+v*s,y,z-u*s+v*c);m.quad(p(-w,h),p(w,h),p(w,-h),p(-w,-h),o,dbl=5);return m
def mur(m,o,x=0,y=0,z=.2): m.plan(x-o.w/4,y,x+o.w/4,y+o.h/2,z,o);v,i,u,_=m.f[-1];m.f[-1]=(v,i,u,5);return m
def lisse(o): o.bruit=gaussian_filter(o.bruit,.6)*1.6;return o
def fiole(P,liq,niv,col='or_',etiq=0,bouche='ocre'):
    R=max(p[1] for p in P);o=lisse(O(ceil(R)*2+4,P[-1][0]+4));ys=[p[0] for p in P];r=np.interp(o.y,ys,[p[1] for p in P]);n=np.clip(o.x/np.maximum(r,.4),-1,1)
    M_=(np.abs(o.x)<r)&(o.y<ys[-1]);o.pose(M_,.42-.16*n,'verre',bord=0,ombre=0,grain=0);I=(np.abs(o.x)<r-.75)&(o.y>ys[0]+.8)&(o.y<ys[-1]);o.a[I&(o.y>niv)]=False
    L=I&(o.y<=niv);o.pose(L,.44-.22*n**2+.16*np.exp(-((n-.5)/.22)**2)-.14*(1-o.y/niv)**2+.02*np.sin(o.x*1.3+o.y),liq,bord=0,ombre=0,grain=.02);o.pose(I&(o.y<=niv)&(o.y>niv-.9),.74,liq,bord=0,ombre=0,grain=0)
    y0=ys[0]+2;yy=np.arange(y0,ys[-3],.5);rr=np.interp(yy,ys,[p[1] for p in P]);o.trait([(-q*.62,y) for y,q in zip(yy,rr)][::3] or [(0,0)],.8,'verre',.95,bord=0,ombre=0)
    yb=P[1][0]+1.5;o.boule(np.interp(yb,ys,[p[1] for p in P])*.45,yb+1.2,.6,'verre',0,.8,bord=0,ombre=0)
    y=ys[-1];g=P[-2][1];o.tour(0,[(y-1.4,g+.9),(y-.2,g+.9)],'verre',.3,.6,bord=.6);o.tour(0,[(y-.2,g-.1),(y+2.4,g+.3)],bouche,0,.5,bord=.7);o.rect(-g-.8,P[-2][0]-2.4,g+.8,P[-2][0]-1.3,.56,col,bord=.4,ombre=0)
    if etiq:
        w=R*.72;o.rect(-w,3,w,3+R*.95,.74,'lin',bord=.8);[o.rect(-w+.8,q,w-.8-(q>4.5),q+.7,.34,'encre',bord=0,ombre=0) for q in np.arange(4,2.4+R*.95,1.5)]
    return o
FI=[lambda:fiole([(0,4.6),(1,5.8),(4,6.4),(7,5.6),(9.6,2.4),(11,1.8),(15,1.8),(16,1.8)],'lavande',7.4,'or_'),lambda:fiole([(0,4.2),(.8,4.6),(11,4.6),(12.4,2.4),(13.4,1.9),(16,1.9),(17,1.9)],'pambre',9.4,'rouge',1),lambda:fiole([(0,4.6),(1,5.2),(12,2.8),(15,1.9),(21,1.8),(22,1.8)],'pvert',9.6,'or_')]
def fioles():
    m=M();[croix(m,f(),x,0,z,a) for f,x,z,a in zip(FI,(-4,4.2,.6),(1.6,2.4,-3),(40,52,45))];return m
def fioles3():
    m=M()
    def f(x,z,P,liq,niv,bouche,etiq=0):
        R=max(p[1] for p in P);W=max(8,round(2*pi*R/2*2));L=np.cumsum([0]+[hypot((a[0]-b[0])/2,(a[1]-b[1])/2) for a,b in zip(P,P[1:])])*2;o=lisse(O(W,L[-1]));yy=np.interp(o.y,L,[p[0] for p in P]);w=(o.x+W/2)/W*6;k=np.floor(w);u=w-k
        o.pose(o.a|True,.5,'verre',bord=0,ombre=0,grain=0);T=.40+.10*np.sin(k*1.0+.6)+.10*(u<.22)-.08*(u>.8);H=yy<=niv;o.pose(H,T-.10*(1-yy/niv)+.02*np.sin(o.x+o.y),liq,bord=0,ombre=0,grain=.02);o.pose(H&(yy>niv-.9),.76,liq,bord=0,ombre=0);V=(~H)&(yy<P[-2][0]-1.2);o.a[V]=False;G=((u<.10)|((u>.24)&(u<.40)&(k%2==0)));o.pose(V&G,.62+.28*(u>.2),'verre',bord=0,ombre=0,grain=0);o.pose(H&(u>.24)&(u<.36)&(k%2==0)&(yy>1.5),.92,'verre',bord=0,ombre=0,grain=0)
        o.pose((yy>=P[-2][0]-1.2),.66+.12*np.sin(k),'verre',bord=0,ombre=0,grain=0)
        if etiq: E=(yy>2.2)&(yy<7.6)&(k<2);o.pose(E,.74-.04*k,'lin',bord=.4,ombre=0);o.pose(E&(np.abs(yy%1.8-.9)<.4)&(yy>3)&(yy<6.8)&(np.abs(w-1)<.75),.34,'encre',bord=0,ombre=0)
        n=len(m.f);m.ronde([(p[0]/2,p[1]/2) for p in P],o,6,(x,z));m.f[n:]=[(v,i,u_,5) for v,i,u_,_ in m.f[n:]];y=P[-1][0]/2;m.ronde([(y-.2,bouche),(y+1.1,bouche+.15)],mb.cuir(8,3,'ocre',.5),6,(x,z));c=mb.cuir(6,6,'ocre',.62);b=bouche*.9;m.quad((x-b,y+1.1,z+b),(x+b,y+1.1,z+b),(x+b,y+1.1,z-b),(x-b,y+1.1,z-b),c)
    f(-4,1.4,[(0,4.6),(1,5.8),(4.4,6.2),(8,4.6),(10.4,1.9),(15,1.8),(16,2.5)],'lavande',7,.75);f(4.2,2.4,[(0,4.6),(11,4.6),(13.4,2),(16,1.9),(17,2.6)],'pambre',9.4,.8,1);f(.6,-3.4,[(0,5),(1,5.2),(12,2.8),(15,1.8),(21,1.7),(22,2.4)],'pvert',9.6,.7);return m
def fougere():
    m=M();o=lisse(O(52,44));F=[]
    for i,a in enumerate(np.linspace(.12,pi-.12,13)):F.append((a,18+5*sin(i*2.1)+5*sin(a)))
    for j,(a,L) in enumerate(sorted(F,key=lambda f:-sin(f[0]*3+1))):
        p=lambda s:(L*1.12*s*cos(a),1+L*1.55*(s*sin(a)*.95+.22*s-.62*s*s*abs(cos(a))-.10*s*s));Q=[p(s) for s in np.linspace(0,1,14)];T=.30+.030*j/1.6;o.trait(Q,.8,'feuille',T-.05,bord=0,ombre=.1)
        for s in np.linspace(.12,.98,17):
            x,y=p(s);x2,y2=p(s+.02);d=atan2(y2-y,x2-x);l=1.0+6.2*(1-s)**.8*min(1,s*5)
            for e in(-1,1): o.feuille(x,y,l,d+e*1.15,'feuille',.17,T+(.10 if e*cos(a)>0 else 0)+.10*s)
    croix(m,o,0,7.4,0);q=O(84,20);v=q.y;w=(q.x+42)/84*2*pi;q.pose(q.a|True,.50+flou(q,3,.05)+flou(q,(.4,3),.04)-.10*(v<3),'terre',bord=0,ombre=0,grain=.02);q.t[(v>13.2)&(v<14)]-=.2;q.t[(v>18.8)]+=.12;K=(np.abs(v-8-1.6*np.sin(w*8))<.55);q.t[K]-=.13;q.t[np.roll(K,1,0)]+=.09;q.pose((flou(q,2,1)>1.4)&(v<8),.42,'feuille',bord=0,ombre=0)
    m.ronde([(0,3.6),(.6,4),(5.6,5.6),(5.8,6.3),(8.2,6.5),(8.2,5.6),(7.2,5.6)],q,8);t=O(22,22);t.pose(np.maximum(np.maximum(abs(t.x),abs(t.y-11)),(abs(t.x)+abs(t.y-11))*.707)<10.6,.26+flou(t,.8,.07),'bois',bord=0,ombre=0);sol(m,t,y=7.3);return m
def rose(o,cx,cy,R,m,k):
    for i in range(6): a=2*pi*i/6+k;o.boule(cx+R*.5*cos(a),cy+R*.5*sin(a),R*.58,m,0,.44,ombre=.14,bord=.6)
    o.boule(cx,cy,R*.62,m,0,.56,ombre=.16,bord=.5)
    for q,(ra,l) in enumerate(((.46,2.6),(.26,2.9))): o.trait([(cx+R*ra*cos(k+q*2.2+u),cy+R*ra*sin(k+q*2.2+u)) for u in np.linspace(0,l,12)],.7,m,.26,bord=0,ombre=0)
def bouquet():
    m=M();o=lisse(O(38,32));r=np.random.default_rng(5)
    for i in range(34):
        a=r.uniform(.15,pi-.15);d=r.uniform(3,13);x,y=d*1.05*cos(a),4+d*1.35*sin(a);o.feuille(x,y,r.uniform(4.5,7),a+r.uniform(-.5,.5),t=.28+.016*y)
    for a,L in((.5,17),(1.15,24),(1.75,25),(2.6,17),(2.2,22)): # brins de lavande
        o.trait([(0,2),(L*.8*cos(a),2+L*sin(a))],.7,'feuille',.44,bord=0,ombre=.1);[o.boule(L*(.62+.028*j)*cos(a)*1.05+.5*(-1)**j,2+L*(.78+.04*j)*sin(a),.95,'lavande',0,.55,ombre=.1,bord=.3) for j in range(7)]
    for f in((-8,13,4.3,'rose',0),(8,14.5,4.2,'lin',1),(-3.5,20.5,4.4,'lin',2),(4.6,22,3.8,'rose',.5),(.6,12.5,4.8,'rose',1.4),(12.4,8.6,3,'rose',2),(-12,7.4,3.1,'lin',1)): rose(o,*f)
    croix(m,o,0,9.4,0);q=O(84,28);v=q.y;w=(q.x+42)/84*2*pi;q.pose(q.a|True,.76+flou(q,4,.03)-.12*(v<5)+.05*np.sin(v*.25),'lin',bord=0,ombre=0,grain=.008)
    ph=(w*4/pi)%1-.5;d=np.hypot(ph*10.5,v-15);K=((v>25)&(v<26.4))|(v<2)|((v>7)&(v<8))|((d<4.6)&(d>3.6))|((d<2.6)&(np.cos(np.arctan2(v-15,ph*10.5)*5)>-.2))|((np.abs(v-21.6-np.sin(w*16))<.5));q.pose(K,.52+flou(q,2,.05),'bleu',bord=.2,ombre=0);q.pose(((v>8)&(v<8.8))|(v>27),.55,'or_',bord=0,ombre=0)
    m.ronde([(0,2.6),(.8,2.7),(1.8,1.9),(4.4,4),(7,4.5),(9,3.6),(10.6,2.2),(12.4,3)],q,8);return m
def sablier():
    m=M();o=lisse(O(18,24));P=[(0,5.4),(2,6.8),(5,6.6),(8.6,4),(11.2,1.1),(12.8,1.1),(15.4,4),(19,6.6),(22,6.8),(24,5.4)];r=np.interp(o.y,[p[0] for p in P],[p[1] for p in P]);A=np.abs(o.x)<r;n=np.clip(o.x/r,-1,1)
    o.pose(A,.5-.2*n,'verre',bord=0,ombre=0,grain=0);I=np.abs(o.x)<r-.75;o.a[I]=False;o.pose(I&(o.y<6.6-.5*np.abs(o.x)),.66-.030*o.x-.02*o.y,'sable',bord=.3,ombre=0,grain=.05);o.pose(I&(o.y>12)&(o.y<17.6+.10*np.abs(o.x)),.62-.035*o.x,'sable',bord=.3,ombre=0,grain=.05);o.trait([(0,12.4),(0,5.6)],.6,'sable',.74,bord=0,ombre=0)
    for a,b in((3.4,7),(17,21)): o.trait([(-4.4,a),(-4.6,(a+b)/2),(-4,b)],.9,'verre',.96,bord=0,ombre=0)
    croix(m,o,0,1.8,0)
    for y in(0,13.8):
        q=mb.bois(72,3.6,0,.46);q.pose((q.y>1.4)&(q.y<2.4),.56,'or_',bord=.3,ombre=0);m.ronde([(y,5),(y+.4,5.4),(y+1.4,5.4),(y+1.8,5)],q,8)
        for Y in(y+1.8,y): t=mb.bois(20,20,0,.52);t.a=np.maximum(np.maximum(abs(t.x),abs(t.y-10)),(abs(t.x)+abs(t.y-10))*.707)<9.4;d=np.hypot(t.x,t.y-10);t.pose(t.a&(np.abs(d-7)<.6),.34,'bois',bord=.2,ombre=0);t.pose(t.a&(np.abs(d-7.9)<.35),.56,'or_',bord=0,ombre=0);sol(m,t,y=Y)
    for a in range(4): x,z=4.3*sqrt(2)*cos(pi/4+a*pi/2)*.98,4.3*sqrt(2)*sin(pi/4+a*pi/2)*.98;m.ronde([(1.8,.55),(4.8,.35),(7.2,.35),(7.8,.7),(8.4,.35),(10.8,.35),(13.8,.55)],mb.cuir(8,24,'or_',.55),4,(x*.8,z*.8))
    return m
def herbes():
    m=M()
    for x,g in((-7,0),(0,1),(7,2)):
        o=lisse(O(17,34));r=np.random.default_rng(g+3);o.trait([(0,34),(0,27)],.8,'lin',.55,bord=0,ombre=0)
        for i in range(26):
            a=-pi/2+r.normal(0,.20);L=r.uniform(14,24);x2,y2=L*cos(a),25+L*sin(a);T=.34+.012*i/1.3;o.trait([(r.uniform(-.8,.8),27),(x2,y2)],.65,('feuille','ocre2','feuille')[g],T,bord=0,ombre=.1)
            if g==0: [o.boule(L*(.62+.055*j)*cos(a)+.5*(-1)**j,25+L*(.62+.055*j)*sin(a),.85,'lavande',0,.40+.007*i,ombre=.1,bord=.3) for j in range(7)]
            elif g==1: [o.feuille(L*s*cos(a),25+L*s*sin(a),3.6,a+e*.7,'feuille',.26,T+.1) for s in(.45,.65,.85) for e in(-1,1)]
            else: [o.boule(x2+u,y2+v,1.05,'rouge',0,.45+.006*i,ombre=.12,bord=.4) for u,v in((0,0),(1,1.3),(-1,1.4))]
        o.rect(-1.8,24,1.8,26,.6,'lin',bord=.8);o.trait([(-1.7,24.7),(1.7,25.2)],.5,'lin',.36,bord=0,ombre=0);croix(m,o,x,0,0)
    q=mb.bois(60,2,0,.40);m.boite(-13,16.6,-.5,13,17.6,.5,lambda w,h,**k:mb.bois(w,h,0,.44));return m
def livre(m,x0,x1,h,p,mat,titre=1,z=0,inc=0):
    def dos(w,hh,**k):
        o=lisse(O(w,hh));u=o.x/(w/2);o.pose(o.a|True,.50-.20*np.abs(u+.25)**2+flou(o,3,.03),mat,bord=0,ombre=0,grain=.018)
        for f in(.12,.30,.70,.88): o.rect(-w,hh*f-.6,w,hh*f+.6,o.t+.13,mat,bord=.6,ombre=.10)
        if titre: o.rect(-w,hh*.76,w,hh*.83,.60,'or_',bord=0,ombre=0) if titre==2 else o.rect(-w*.36,hh*.46,w*.36,hh*.60,.32,'rouge' if mat!='rouge' else 'encre',bord=.3,ombre=0);
        if titre==1 and w>4: o.rect(-w*.24,hh*.52-.4,w*.24,hh*.52+.5,.62,'or_',bord=0,ombre=0)
        for f in(.05,.95): o.rect(-w,hh*f-.4,w,hh*f+.4,.58,'or_',bord=0,ombre=0)
        o.t[0]+=.1;return o
    def pages(w,hh,**k):
        o=O(w,hh);v=o.x if w<hh or w<8 else o.y;o.pose(o.a|True,.66+.07*np.sin((o.x if hh>w else o.x)*3.1)+flou(o,1,.02),'lin',bord=0,ombre=0,grain=.01);E_=np.abs(o.x)>w/2-.8;o.pose(E_,.5,mat,bord=0,ombre=0);return o
    n=len(m.f);m.boite(x0,0,z-p,x1,h,z,lambda w,hh,**k:mb.cuir(w,hh,mat,.44),'flrub',sp=dict(f=dos,u=pages,b=pages))
    if inc:
        c,s=cos(radians(inc)),sin(radians(inc));px=x1 if inc>0 else x0
        for i in range(n,len(m.f)): v=m.f[i][0].copy();dx,dy=v[:,0]-px,v[:,1].copy();v[:,0]=px+dx*c-dy*s*-1*-1;v[:,1]=dy*c+dx*s;m.f[i]=(v,*m.f[i][1:])
def rangee():
    m=M();x=-8
    for w,h,p,c,t in((1.9,9.6,7,'cognac',1),(1.4,8.4,6.4,'vert',2),(2.4,10.4,7.4,'rouge',1),(1.5,9,6.6,'bleu',2),(1.5,9,6.6,'bleu',2),(1.8,7.8,6,'ocre2',1),(2.2,10,7,'vert',1)): livre(m,x,x+w,h,p,c,t);x+=w+.03
    livre(m,x+3.6,x+5.4,9.4,6.6,'cognac',2,inc=20);return m
def grimoire():
    m=M();m.boite(-9.4,0,-6.2,9.4,.5,6.2,lambda w,h,**k:mb.cuir(w,h,'cognac',.46),'fblru')
    def page(e):
        o=lisse(O(17,22.6));n=(o.x+8.5)/17 if e>0 else (8.5-o.x)/17;o.pose(o.a|True,.80-.36*np.exp(-(n/.13)**2)+flou(o,4,.035)-.06*(n>.94),'lin',bord=0,ombre=0,grain=.01);K=flou(o,2.5,1)>1.9;o.t[K]-=.07
        if e<0:
            o.rect(-6.6,16.6,-3,20.4,.40,'rouge',bord=.6,ombre=0);o.rect(-5.4,17.5,-4.2,19.5,.66,'or_',bord=0,ombre=0)
            for i in range(9): y=19.6-i*1.9;o.rect(-2.2 if i<2 else -6.6,y-.4,5.6-(i*7%4)*.8,y+.4,.34+.2*(gaussian_filter(o.bruit,.4)>.45),'encre',bord=0,ombre=0,grain=0)
        else:
            c=(.4,14)
            for r in(5.4,4.4): o.trait(pd.arc(*c,r,r,0,2*pi,40),.6,'encre',.40,bord=0,ombre=0)
            for k in range(8): a=k*pi/4;o.trait([(c[0]+1.6*cos(a),c[1]+1.6*sin(a)),(c[0]+(4 if k%2==0 else 3)*cos(a),c[1]+(4 if k%2==0 else 3)*sin(a))],.7,'or_' if k%2==0 else 'encre',.5,bord=0,ombre=0)
            o.boule(*c,1.5,'or_',.2,.55,ombre=0)
            for i in range(3): y=6.6-i*1.9;o.rect(-5,y-.4,6-i,y+.4,.38,'encre',bord=0,ombre=0,grain=0)
        return o
    for e in(-1,1):
        S=[(0,.7),(.10,1.7),(.30,2.2),(.62,1.9),(1,1.1)];im=page(e);tr=O(24,4);tr.pose(tr.a|True,.60+.10*(np.floor(tr.y*2)%2),'lin',bord=0,ombre=0)
        for (a,p),(b,q) in zip(S,S[1:]):
            L=[(a,p),(b,q)] if e>0 else [(b,q),(a,p)];X=lambda s:e*s*8.6;uu=lambda s:s if e>0 else 1-s;m.quad((X(L[0][0]),L[0][1],5.7),(X(L[1][0]),L[1][1],5.7),(X(L[1][0]),L[1][1],-5.7),(X(L[0][0]),L[0][1],-5.7),im,(uu(L[0][0]),0,uu(L[1][0]),1),3);m.quad((X(L[0][0]),.5,5.7),(X(L[1][0]),.5,5.7),(X(L[1][0]),L[1][1],5.7),(X(L[0][0]),L[0][1],5.7),tr,(0,0,.4,1),0)
        m.quad(*[(e*8.6,y,z) for y,z in(((.5,5.7),(.5,-5.7),(1.1,-5.7),(1.1,5.7)) if e>0 else ((.5,-5.7),(.5,5.7),(1.1,5.7),(1.1,-5.7)))],tr)
    r=O(3,18);r.pose(np.abs(r.x)<1,.5+.04*r.x+flou(r,2,.05),'rouge',bord=.6);r.a[(r.y<2)&(np.abs(r.x)<.5)]=False;m.quad((.6,2.05,7.6),(1.7,2.05,7.6),(1.7,2.1,-1),(.6,2.1,-1),r,dbl=5);m.f=[(v*.85,*q) for v,*q in m.f];return m
def pendule():
    m=M();m.boite(-7,0,-3.4,7,1.4,3.6,lambda w,h,**k:mb.bois(w,h,0,.44),'fblru');m.tronc((-6.6,-3.2,6.6,3.3),(-5.8,-2.9,5.8,2.7),1.4,2.2,t=.52,faces='fblru')
    P=[(-5,2.2),(-5,9.4)]+[(5*-cos(t),9.4+4.6*sin(t)) for t in np.linspace(.4,pi-.4,6)]+[(5,9.4),(5,2.2)]
    def f(w,h):
        o=mb.bois(w,h,1,.44);cy=h-10
        o.rect(-6.4,1.6,6.4,5.4,.26,'bois',bord=.6,ombre=.1)
        for e in(-1,1): mb.volute(o,e*3.3,3.5,1.6,'or_',.56,e)
        o.boule(0,3.4,1.1,'or_',.3);o.boule(0,cy,7.5,'or_',.2,.46);o.boule(0,cy,6.1,'lin',0,.74,ombre=.12)
        for k in range(12): a=k*pi/6;o.trait([(4.3*cos(a),cy+4.3*sin(a)),(5.3*cos(a),cy+5.3*sin(a))],.7 if k%3 else 1.1,'encre',.12,bord=0,ombre=0)
        o.trait([(0,cy),(-2.4,cy+2)],1,'noir',.1,bord=0,ombre=0);o.trait([(0,cy),(1.4,cy+3.8)],.7,'noir',.1,bord=0,ombre=0);o.boule(0,cy,.8,'or_',0,.55,ombre=0);return o
    m.extr(P,-2.6,2.4,'z',lambda i,w,l:mb.bois(w,l,1,.52 if 2<=i<=6 else .42),f,(0,7),saute=(len(P)-1,))
    for x in(-5.3,5.3): m.ronde([(2.2,.9),(2.8,.9),(3,.55),(8.8,.55),(9,.9),(9.8,.9),(10.6,.3),(11.8,.02)],mb.cuir(12,22,'or_',.52),6,(x,2.4))
    m.ronde([(13.9,1.5),(14.5,1.2),(14.8,.6),(15.4,1),(16.2,.9),(17.4,.02)],mb.cuir(16,10,'or_',.56),6);return m
def buches():
    m=M();r=np.random.default_rng(2);R=2.15
    def rondin(x,y,R,g):
        s=O(28,28);w=(s.x+14)/28*2*pi;s.pose(s.a|True,.34+.09*np.sin(w*7+1.6*np.sin(s.y*.5+g))+flou(s,(3,.6),.07),'chene',bord=0,ombre=0,grain=.03);K=np.hypot((s.x-3+g*3)%14-7,(s.y-12-g))<1.6;s.t[K]-=.14
        e=O(9,9);d=np.hypot(e.x,e.y-4.5);e.pose(d<4.6,.70-.06*(np.floor(d*1.4+.3*np.sin(np.arctan2(e.y-4.5,e.x)*3+g))%2),'chene',bord=0,ombre=0,grain=.02);e.pose((d>3.7)&(d<4.7),.28,'chene',bord=0,ombre=0);e.trait([(0,4.5),(2.6*cos(g*2),4.5+2.6*sin(g*2))],.5,'chene',.34,bord=0,ombre=0)
        z0,z1=-6.4+g*.25%1,6.8+g*.31%1;n=8;q=[(x+R*cos(2*pi*(i+.5)/n),y+R*sin(2*pi*(i+.5)/n)) for i in range(n)]
        for i in range(n): a,b=q[i],q[(i+1)%n];m.quad((*a,z1),(*a,z0),(*b,z0),(*b,z1),s,(i/n,0,(i+1)/n,1))
        E=np.asarray(e.im());uv=lambda p,f:(.5+f*(p[0]-x)/R/2*.98,.5-(p[1]-y)/R/2*.98)
        for i in range(0,n,2):
            Q=[(x,y),q[i],q[(i+1)%n],q[(i+2)%n]];m.f.append((np.array([(*p,z1) for p in Q]),E,np.array([uv(p,1) for p in Q]),0));Q=Q[:1]+Q[1:][::-1];m.f.append((np.array([(*p,z0) for p in Q]),E,np.array([uv(p,1) for p in Q]),0))
    for i,(x,y) in enumerate(((-4.4,3.4),(0,3.2),(4.4,3.4),(-2.2,7),(2.2,7.1),(0,10.8))): rondin(x,y,R+.15*sin(i*2),i)
    o=lisse(O(36,30));o.trait([(-15,28)]+pd.arc(0,16,13.4,13.6,pi*1.02,2*pi-.02*pi,30)+[(15,28)],1.5,'fer',.46)
    for e in(-1,1): mb.volute(o,e*14.8,27,2.2,'fer',.55,-e);o.trait([(e*7,5),(e*10,0)],1.6,'fer',.42)
    for z in(-4,4.4): m.plan(-9,0,9,15,z,o);v,i_,u,_=m.f[-1];m.f[-1]=(v,i_,u,5)
    for x,y in((-6.7,8),(6.7,8),(0,1.1)): m.boite(x-.35,y,-4,x+.35,y+.7,4.4,lambda w,h,**k:mb.cuir(w,h,'fer',.44),'lrud')
    return m
def assiettes():
    m=M();y=6.2;P=[(0,3),(.7,5.2),(6,5.6)];q=O(72,14);v=q.y;w=(q.x+36)/72*2*pi;q.pose(q.a|True,.56+flou(q,3,.03),'lin',bord=0,ombre=0,grain=.01);f=((v-2.4)/1.62);k=v>2.4;j=np.floor(f);u=(f+.10*np.sin(w*2+j*2.4))%1
    q.t[k&(u<.34)]=.24;q.t[k&(u>=.34)&(u<.6)]=.62;q.t[k&(u>=.6)]=.80;q.t[~k]=.36
    m.ronde(P,q,10);t=O(24,24);d=np.hypot(t.x,t.y-12);a=np.arctan2(t.y-12,t.x);t.pose(np.cos((a%(pi/5))-pi/10)*d<11*cos(pi/10)*1.02,.72+.05*(d<6.4)-.07*(np.abs(d-6.8)<.6)+flou(t,3,.02),'lin',bord=0,ombre=0,grain=.008);t.pose((d<10.4)&(d>9.6)&t.a,.55,'bleu',bord=0,ombre=0);t.pose((np.abs(d-8.4-.7*np.sin(a*10))<.4)&t.a,.5,'bleu',bord=0,ombre=0);rose(t,0,12,2.8,'rose',.4);sol(m,t,y=y);return m
def tapis():
    m=M();o=lisse(O(96,96));X,Y=o.x,o.y-48;r=np.hypot(X,Y);a=np.arctan2(Y,X)%(2*pi);J=o.a|True
    def P(k,t,mat): o.pose(k,t+flou(o,6,.045)*1.0,mat,bord=0,ombre=0,grain=.02)
    P(r<47,.30,'bleu');k=28;s=(a*k/(2*pi));f=(s%1-.5)*2;arc=f*pi*38.5/k;P((r<44.4)&(r>32.6),.42,'rouge')
    for R_,e in((44.4,.55),(32.6,.55)): P(np.abs(r-R_)<e,.62,'lin')
    P(np.abs(r-38.5-2.2*np.sin(a*k/2))<.55,.52,'ocre2');pair=np.floor(s)%2==0;d=np.hypot(arc,r-38.5);an=np.arctan2(r-38.5,arc)
    P(pair&(d<3.1+.7*np.cos(an*6)),.66,'lin');P(pair&(d<2.0+.5*np.cos(an*6)),.40,'bleu');P(pair&(d<.9),.58,'ocre2')
    for e in(-1,1): P(~pair&(((arc-e*1.5)*.8)**2+((r-38.5-e*1.2)*.55)**2<1),.50,'vert')
    P((r<31.4)&(r>29),.40,'ocre2');P((r<31.4)&(r>29)&(np.floor(a*72/(2*pi))%2==0),.28,'bleu')
    n=8;q=np.abs((a*n/(2*pi))%1-.5)*2 # 0 au milieu, 1 au bord
    P(r<29,.40,'bleu')
    for R0,A,w in((23.6,3.6,.55),(20.5,-3.2,.5)): P(np.abs(r-R0-A*np.cos(q*pi))<w,.52,'ocre2')
    for R0,Q,z in((26,1,2.0),(20.5,0,2.4)):
        dd=np.hypot((q-Q)*pi/n*r,r-R0);aa=np.arctan2(r-R0,(q-Q)*pi/n*r);P(dd<z+.6*np.cos(aa*5),.56,'rose' if Q else 'lin');P(dd<z*.45,.42,'rouge')
    dd=np.hypot((q-.5)*pi/n*r*.7,(r-22.6)*1.5);P(dd<1.7,.50,'vert')
    med=15.4+2.0*np.abs(np.cos(a*n/2));P(r<med,.62,'lin');P(r<med-.9,.40,'rouge');P((np.abs(r-10.6-1.6*np.cos(a*n))<.55),.55,'ocre2')
    dd=np.hypot((q)*pi/n*r,r-12.4);P(dd<1.5,.62,'lin');P(r<8+1.3*np.cos(a*n),.30,'bleu');P((r<6.6+1.2*np.cos(a*n))&(r>5),.56,'ocre2');P(r<4+.8*np.cos(a*n+pi),.62,'lin');P(r<1.9,.44,'rouge')
    iy,ix=np.indices(r.shape);o.t+=.022*((iy%2)*2-1)+.015*((ix%4==0)*1.);U=gaussian_filter(np.random.default_rng(8).normal(0,1,r.shape),9);U/=U.std();o.t+=.035*np.clip(U-.4,0,2)
    o.pose((r>=46.6)&(r<47.9)&(np.floor(a*150/pi)%2==0),.62,'lin',bord=0,ombre=0);sol(m,o);return m
def peau():
    m=M();o=O(60,46);r_=np.random.default_rng(6);X,Y=o.x,o.y-23;a=np.arctan2(Y*1.25,X);r=np.hypot(X,Y*1.25)
    g=lambda t,c,l,w:l*np.exp(-(((t-c+pi)%(2*pi)-pi)/w)**2)
    S=lambda t:17.5+g(t,.62,8.5,.20)+g(t,pi-.62,8.5,.20)+g(t,-.62,8.5,.20)+g(t,pi+.62,8.5,.20)+g(t,pi,7,.24)+g(t,0,5.5,.10)+.5*np.sin(t*11)+.4*np.sin(t*17+1)
    o.pose(r<S(a),.62+.10*np.exp(-(Y/6)**2)-.12*(r/S(a))**3,'lin',bord=0,ombre=0,grain=.02)
    H,W=o.t.shape
    for i in range(5200):
        t=r_.uniform(-pi,pi);d=sqrt(r_.uniform(0,1))*float(S(np.array(t)));x,y=d*cos(t),d*sin(t)/1.25;u=t+r_.normal(0,.35)+.4*sin(x*.3+y*.2);l=r_.uniform(1,2.6);v=.10*r_.normal()+.60+.12*exp(-(y/6)**2)-.14*(d/float(S(np.array(t))))**3+(-.03+.06*(sin(u)>0));k=int(l*2)
        for j in range(k): px,py=int((x+cos(u)*j/2+30)*2),int((23-y-sin(u)*j/2)*2)
        for j in range(k):
            px,py=int((x+cos(u)*j/2+30)*2),int((23-(y+sin(u)*j/2))*2)
            if 0<=px<W and 0<=py<H: o.t[py,px]=v+.05*j/k;o.m[py,px]=pd.NOMS.index('lin');o.a[py,px]=True
    K=gaussian_filter(r_.normal(0,1,o.t.shape),7);K=K/K.std()>1.0;o.m[K&o.a]=pd.NOMS.index('chene');o.t[K&o.a]+=.04;sol(m,o);return m
def papier(w,h,t=.72,dech=1):
    o=lisse(O(w,h));e=np.minimum(np.minimum(w/2-np.abs(o.x),o.y),h-o.y);b=gaussian_filter(np.random.default_rng(3).normal(0,1,o.t.shape),1.6);b/=b.std();o.pose(e>.35+.5*np.clip(b,-.6,1.6)*dech,t-.18*np.exp(-e/1.6)+flou(o,5,.04),'lin',bord=.3,ombre=0,grain=.01);return o
def affiche(p,w):
    m=M();mur(m,p,0,1.2,.25)
    for y in(.4,p.h/2+1): m.boite(-w/4-1,y,.1,w/4+1,y+1.1,1.1,lambda a,b,**k:mb.bois(a,b,0,.46),'fblrud')
    c=O(w/2,8);c.trait([(-w/4+1,.4),(0,7),(w/4-1,.4)],.7,'lin',.5,bord=0,ombre=0);m.plan(-w/8,p.h/2+2,w/8,p.h/2+6,.2,c);v,i,u,_=m.f[-1];m.f[-1]=(v,i,u,5);return m
def planche():
    o=papier(34,46,.74,0);o.trait([(-15,2),(15,2),(15,44),(-15,44),(-15,2)],.6,'encre',.5,bord=0,ombre=0)
    o.trait([(0,13),(-.6,20),(.5,27),(0,33)],1.1,'feuille',.46,bord=.3,ombre=0)
    for y,l in((17,8.5),(20.5,9.5),(24.5,8.5),(28,6.5),(31,4.5)):
        for e in(-1,1): o.feuille(0,y+e*.6,l,(.35 if e>0 else pi-.35)+e*.1,t=.46,w=.24)
    rose(o,0,36.4,4,'rouge',.3)
    for a in np.linspace(-2.75,-.4,8): o.trait([(0,13),(3*cos(a),13+2.6*sin(a)),(6.4*cos(a+.15),13+6*sin(a+.15))],.8,'chene',.40,bord=0,ombre=0)
    o.boule(0,13,1.5,'chene',0,.46,ombre=0)
    for x,y,n in((-11.5,37,0),(11,35,1)): # details : graine et coupe
        o.boule(x,y,2,'chene' if n else 'rouge',.1,.5,ombre=0);o.trait(pd.arc(x,y,3,3,0,2*pi),.5,'encre',.5,bord=0,ombre=0)
    for x0,x1,y in((-13,-8,32.4),(8,13,30.4),(-7,7,5),(-4.6,4.6,3.4)): o.rect(x0,y-.35,x1,y+.35,.36,'encre',bord=0,ombre=0)
    return affiche(o,34)
def carte():
    o=papier(56,38,.70,1);X,Y=o.x/9,o.y/9;f=np.sin(X*1.5+.6)+np.sin(Y*2+X*.7+1)+.6*np.sin(X*3.1-Y*2.4)+.35*np.sin(X*6+Y*5)+.2*np.sin(X*11-Y*9);A=o.a;d=np.hypot(*np.gradient(f))
    o.pose(A&(f>.35),.60,'ocre2',bord=.4,ombre=0);o.t[A&(f<=.35)]-=.03;C=A&(np.abs(f-.35)<d*.9);o.pose(C,.30,'encre',bord=0,ombre=0,grain=0);o.pose(A&(f<.35)&(f>-.15)&(np.floor(o.y*1.0)%2==0)&~C,.52,'bleu',bord=0,ombre=0,grain=0)
    r=np.random.default_rng(12);n=0
    while n<9:
        x,y=r.uniform(-24,24),r.uniform(4,34);i,j=int((38-y)*2),int((x+28)*2)
        if f[i,j]>.9: o.trait([(x-1.6,y),(x,y+2.2),(x+1.6,y)],.7,'encre',.36,bord=0,ombre=0);o.trait([(x+.5,y+.4),(x+.9,y+1)],.6,'encre',.55,bord=0,ombre=0);n+=1
    P=[(-19+i*2.4,11+5*sin(i*.45)+i*.5) for i in range(16)];[o.trait([a,((a[0]+b[0])/2,(a[1]+b[1])/2)],.7,'rouge',.5,bord=0,ombre=0) for a,b in zip(P,P[1:])];x,y=P[-1];[o.trait([(x-1.3,y-1.3*e),(x+1.3,y+1.3*e)],.8,'rouge',.45,bord=0,ombre=0) for e in(-1,1)]
    c=(20,8.6);o.trait(pd.arc(*c,4,4,0,2*pi),.5,'encre',.4,bord=0,ombre=0)
    for k in range(8): a=k*pi/4;l=5.4 if k%2==0 else 3;o.poly([(c[0]+l*cos(a),c[1]+l*sin(a)),(c[0]+1.1*cos(a+.8),c[1]+1.1*sin(a+.8)),(c[0]+1.1*cos(a-.8),c[1]+1.1*sin(a-.8))],.34 if k%2==0 else .56,'encre' if k%2==0 else 'or_',bord=0,ombre=0)
    for p in((-14,),(0,),(14,)): o.t[A&(np.abs(o.x-p[0])<.4)]-=.07;o.t[A&(np.abs(o.x-p[0]-.5)<.3)]+=.05
    return affiche(o,56)
def feuilles():
    m=M();o=lisse(O(34,34));r=np.random.default_rng(4)
    for x,y,a,g in((-7,22,.35,0),(7,24,-.25,1),(-5,9,-.5,1),(8,9,.2,2),(0,16,.06,3)):
        c,s=cos(a),sin(a);p=lambda u,v:(x+u*c-v*s,y+u*s+v*c);o.poly([p(-5,-6.6),p(5,-6.6),p(5,6.6),p(-5,6.6)],.74+.03*g+flou(o,4,.03),'lin',bord=.7,ombre=.22,grain=.01)
        if g==3: o.trait([p(3*cos(t),2.4+3*sin(t)) for t in np.linspace(0,2*pi,24)],.6,'encre',.4,bord=0,ombre=0);o.trait([p(-3,2.4),p(3,2.4)],.5,'encre',.4,bord=0,ombre=0);o.trait([p(0,-.6),p(0,5.4)],.5,'encre',.4,bord=0,ombre=0)
        for i in range(6 if g!=3 else 2): v=4.8-i*1.7 if g!=3 else -2.4-i*1.7;o.trait([p(-3.8,v),p(3.8-r.integers(0,4)*.8,v)],.6,'encre',.38,bord=0,ombre=0)
    sol(m,o);return m
CAT=[('Rangée de livres',rangee,1,'3D légère'),('Grimoire ouvert',grimoire,1.05,'3D légère'),('Pendule',pendule,1,'3D légère'),('Bûches',buches,1,'3D légère'),('Assiettes',assiettes,.95,'3D légère'),('Fioles, version A',fioles,.95,'2D croisée'),('Fioles, version B',fioles3,.95,'3D légère'),('Fougère en pot',fougere,1.1,'2D croisée + pot'),('Bouquet',bouquet,1.05,'2D croisée + vase'),('Sablier',sablier,.95,'2D croisée + socles'),('Herbes séchées',herbes,1.05,'2D croisée'),('Tapis rond',tapis,1.25,'2D à plat'),('Peau de bête',peau,1.25,'2D à plat'),('Planche botanique',planche,.95,'2D au mur'),('Carte',carte,1.05,'2D au mur'),('Feuilles éparses',feuilles,1.2,'2D à plat')]
def place(*q):
    t=M()
    for m,x,y,z,a in q:
        c,n=cos(radians(a)),sin(radians(a))
        for v,i,uv,d in m.f: t.f.append((np.stack([v[:,0]*c+v[:,2]*n+x,v[:,1]+y,-v[:,0]*n+v[:,2]*c+z],1),i,uv,d))
    return t
def paroi(m,x0,x1,h,z,haut='papier_feuillage_vert_or',bas='bois_brun_cire'):
    for n,y0,y1 in((bas,0,16),(haut,16,h)):
        a=bloc(n);im=np.dstack([a,np.full(a.shape[:2],255.)]).astype('uint8')
        for x in range(x0,x1,16):
            for y in range(y0,y1,16): m.f.append((np.array([(x,y,z),(x+16,y,z),(x+16,y+16,z),(x,y+16,z)],float),im,np.array([(0,1),(1,1),(1,0),(0,0)],float),4))
    return m
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',s)
def titre(I,t,s=20): d=ImageDraw.Draw(I);d.text((12,I.height-s*1.9),t,font=F(s),fill=(246,232,196),stroke_width=3,stroke_fill=(20,12,10));return I
if __name__=='__main__':
    q=sys.argv[1:];D='/home/claude/dessin/';W=480
    if not q or 'cat' in q:
        J=Image.new('RGB',(W*4,W*4))
        for i,(n,f,z,g) in enumerate(CAT):
            m=f();v=g=='2D au mur';I=rendu(m,W,W,zoom=z,tan_=(8 if v else 60 if 'plat' in g else 22),lac=(14 if v else 12 if 'plat' in g else 28));titre(I,f'{i+1}. {n}  ·  {g}  ·  {len(m.f)} f.',17);J.paste(I,(i%4*W,i//4*W))
        J.save(D+'decors-essai.png')
    if not q or 'peint' in q:
        V={k:rampe(s) for k,s in VELOURS.items() if s};K=[('D\'origine',{}),('Couleurs : velours bleu + noyer',dict(vert=V['velours_bleu'],bois=V['noyer'])),('Blocs du mod : papier rouge et or + noyer doré',dict(vert='papier_feuillage_rouge_or',bois='bois_noyer_dore_champ'))]
        C=[('D\'origine',{}),('Couleurs : velours bordeaux + acajou',dict(lin=V['velours_bordeaux'],bois=V['acajou'])),('Mélange : velours moutarde + bois peint bleu',dict(lin=V['velours_moutarde'],bois='menuiserie_bleue'))]
        J=Image.new('RGB',(720*3,480*2))
        for i,(t,k) in enumerate(K): J.paste(titre(rendu(canape_('canape_sculpte',**k),720,480,lac=24,zoom=1.55)  ,t,19),(i*720,0))
        for i,(t,k) in enumerate(C): J.paste(titre(rendu(charge('chaise_velours',**k),720,480,lac=28,zoom=1.0),t,19),(i*720,480))
        J.save(D+'peinture-essai.png')
    if not q or 'scene' in q:
        s=place((charge('bureau_simple'),0,0,-14,0),(grimoire(),0,16,-12,0),(fioles3(),10.5,16,-13,0),(rangee(),-9.5,16,-18,0),(charge('chaise_bois'),2,0,10,200),(feuilles(),-16,0,8,25),(planche(),-24,20,-23.6,0),(carte(),4,31,-23.6,0),(fougere(),29,0,-14,0),(herbes(),29,32,-19,0),(buches(),-30,0,-14,0));paroi(s,-64,64,64,-24)
        rendu(s,1500,900,lac=6,tan_=12,zoom=2.35,fov=24).save(D+'scene-bureau.png')
        s=place((canape_('canape_sculpte'),0,0,-15,0),(tapis(),4,0,20,0),(peau(),40,.05,12,30),(charge('gueridon'),33,0,-14,0),(bouquet(),33,16,-14,0),(charge('commode'),-40,0,-16,0),(pendule(),-40,16,-16,0),(sablier(),-28,16,-15,0),(charge('fauteuil_club'),-27,0,16,60),(charge('table_basse'),2,0,14,0),(grimoire(),-3,8.1,14,12),(assiettes(),9,8.1,14,0),(carte(),-40,38,-23.6,0));paroi(s,-80,80,80,-24,'papier_ovale_bleu_or')
        rendu(s,1500,900,lac=-6,tan_=24,zoom=2.45,fov=24).save(D+'scene-salon.png')
