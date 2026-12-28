"""Bibliotheque : lampes a petrole, appliques, lanternes et mobilier de lecture. Meme repere que lf.py : 16 px par bloc, avant en z+, mur en z=-8, y=0 au sol.
Volumes tournes fermes ; fer plat, livres et grille sont des plans peints. Un module : f(p), p = seul, gauche (bout fini en x=-8), milieu, droite."""
import json,pathlib
import numpy as np
from math import *
from mb import M
import cv2,df,lf
from df import q,rgba,fer_plat,spirale,courbe,FER,LAI,ARG,FEU
from lf import tourne,bloc,plan,chaine,lisse
H=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],float)
OPV=H('4f8a6c 6aa684 86c09c a3d6b2 bee8c8 d8f5dc eefcee');OPB=H('b08a52 cfae76 e6cc9a f3e2b8 fbf0d2 fef8e6 fffdf6')   # verre opale allume, vert et blanc
lf.RAMPES.update(opalev=OPV,opaleb=OPB);lf.NOMS.update(opalev='Globe',opaleb='Globe')
TE={k:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in v],float) for k,v in json.load(open(pathlib.Path(__file__).resolve().parents[2]/'meubles/modeles/teintes.json')).items()}
def T(mat,k): return rgba(TE[mat][np.clip(np.round(k),0,12).astype(int)])
def bois(w,h,t=6.,g=0,mat='bois'):
    """planche : veines dans la longueur, arete claire en haut, ombre en bas"""
    W,Hh=max(1,int(round(w*4))),max(1,int(round(h*4)));r=np.random.default_rng(int(g*131+W*7+Hh));lg=W>=Hh;a,b=(Hh,W) if lg else (W,Hh)
    k=np.repeat(r.normal(0,.55,(a,1)),b,1)+np.repeat(r.normal(0,.35,(a,b//10+1)),10,1)[:,:b]+np.where(r.random((a,b//6+1)).repeat(6,1)[:,:b]>.93,-1.3,0);k=(k if lg else k.T)+t
    if min(W,Hh)>4: k[0]+=1.5;k[-1]-=1.4;k[:,0]+=.5;k[:,-1]-=.7
    return T(mat,k)
def pave(m,x0,y0,z0,x1,y1,z1,t=6.,sans='',g=0,mat='bois'):
    F=dict(f=([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],x1-x0,y1-y0,.3),b=([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],x1-x0,y1-y0,-.6),l=([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],z1-z0,y1-y0,0),r=([(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],z1-z0,y1-y0,-.6),u=([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],x1-x0,z1-z0,1.),d=([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],x1-x0,z1-z0,-2.4))
    for i,(c,(p,w,h,b)) in enumerate(F.items()):
        if c not in sans: q(m,p,bois(w,h,t+b,g*6+i,mat),0)
def dome(m,x,y,z,L,mat,n=8,t=4.4):
    """abat-jour de verre allume, vu des deux cotes ; plus clair pres du feu"""
    P=lambda i,h,r:(x+r*sin(2*pi*(i+.5)/n),y+h,z+r*cos(2*pi*(i+.5)/n))
    for j,((y0,r0),(y1,r1)) in enumerate(zip(L,L[1:])):
        for i in range(n):
            a=2*pi*(i+1)/n;q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],lisse(2*max(r0,r1)*sin(pi/n),hypot(y1-y0,r1-r0),mat,lambda u,v,j=j,a=a:t+.7*cos(a+.75)-.9*j+.8*(1-v)-1.6*((v<.16)&(j==0))-.35*(u>.86)),5)
def cheminee_verre(m,x,y,z,h,r=.8): tourne(m,x,y,z,[(0,r),(h*.35,r*1.12),(h,r*.72)],FEU,4,5.6,bas=0,haut=1,d=3)
def bec(m,x,y,z,haut,L,mat,t=4.4):
    """galerie, verre de lampe et globe, poses sur le reservoir"""
    tourne(m,x,y,z,[(0,.6),(.5,1.25),(1.1,1.25),(1.4,.8)],LAI,6,3.4,bas=0,haut=1);cheminee_verre(m,x,y+1.4,z,haut);dome(m,x,y+1.2,z,L,mat,8,t)
def lampe_opaline():
    m=M();tourne(m,0,0,0,[(0,2.9),(.7,2.9),(1.3,1.9),(1.9,.9),(3.4,.55),(4.2,.95)],LAI,8,3.);tourne(m,0,4.2,0,[(0,.95),(1.,2.3),(2.2,2.5),(3.1,1.9),(3.6,.7)],LAI,8,3.2,bas=0);bloc(m,2.1,6.6,-.3,3.3,7.1,.3,LAI,3.6,sans='l')
    bec(m,0,7.8,0,6.2,[(0,4.7),(1.3,4.45),(2.7,3.3),(3.5,1.7)],OPV);return m
def bras_courbe(m,y,L,h,x=0,mat=LAI,z0=-8,ep=2.2):
    im=fer_plat(L,h,[(courbe((.3,h*.75),(L*.25,.3),(L*.8,.2),(L-.5,h-.6)),ep),(spirale(L*.36,h*.62,h*.2,-pi*.5,1.1),1.7)],mat);q(m,[(x,y,z0),(x,y,z0+L),(x,y+h,z0+L),(x,y+h,z0)],im,5)
def applique_bras():
    """lampe de lecture d'une travee : bras courbe, reservoir, abat-jour conique de metal"""
    m=M();Z=1.6;pave(m,-1.1,1.4,-8,1.1,8.2,-7.3,4.6,sans='b');bras_courbe(m,1.2,9.6,4.4,ep=2.6);tourne(m,0,4.6,Z,[(0,.35),(.7,1.5),(2.,1.6),(2.7,.8)],LAI,6,3.);cheminee_verre(m,0,7.2,Z,4.4,.95)
    tourne(m,0,8.9,Z,[(0,4.3),(.45,4.35),(2.9,1.7),(3.5,1.15),(4.4,1.15),(4.8,.7)],ARG,8,2.9,bas=0,haut=1);tourne(m,0,8.9,Z,[(2.9,1.65),(0,4.25)],FEU,8,3.4,bas=0,d=3);return m
def applique_tulipe():
    m=M();Z=-1.4;tourne(m,0,7.4,-7.2,[(0,.3),(.8,1.4),(3.4,1.4),(4.2,.3)],LAI,4,3.,bas=0);im=fer_plat(7.4,6,[(courbe((.4,2.4),(1.4,7.4),(6.4,6.8),(6.5,1.2)),2.4),(spirale(2.5,2.5,1.3,pi*.5,1.1),1.7)],LAI);q(m,[(0,7,-8),(0,7,-.6),(0,13,-.6),(0,13,-8)],im,5)
    tourne(m,0,7.4,Z,[(0,1.5),(.8,1.35),(1.5,.5)],LAI,6,3.3,bas=0);dome(m,0,3.2,Z,[(0,2.9),(.9,2.55),(2.8,2.05),(4.3,1.3)],OPB,8,5.6);tourne(m,0,3.6,Z,[(0,.3),(.9,1.),(2.4,.9),(3.4,.4)],FEU,4,6,d=3);return m
def lampadaire():
    """lampe a petrole reglable sur sa tige, deux blocs de haut"""
    m=M();tourne(m,0,0,0,[(0,3.4),(.8,3.4),(1.4,2.5),(2.1,2.2),(2.9,1.),(4.4,.8),(5,.45)],LAI,8,3.);tourne(m,0,5,0,[(0,.42),(24,.36)],LAI,4,3.3,bas=0);tourne(m,0,29,0,[(0,.36),(.5,1.),(1.1,.9),(1.7,.1)],LAI,6,3.4)
    tourne(m,0,17,0,[(0,.5),(.9,1.45),(2.,1.45),(2.9,.5)],LAI,6,3.2);im=fer_plat(5.4,3.,[(courbe((.6,2),(2.6,-.6),(4.8,.4),(4.9,2.6)),2.4)],LAI);q(m,[(0,16.4,0),(5.4,16.4,0),(5.4,19.4,0),(0,19.4,0)],im,5)
    X=4.9;tourne(m,X,18,0,[(0,.4),(.9,1.6),(2.1,1.6),(2.7,.7)],LAI,6,3.2);bec(m,X,20.6,0,5.4,[(0,3.9),(1.2,3.6),(2.4,2.6),(3.1,1.4)],OPB,5.2);return m
def rosace(m,y,mat=LAI): tourne(m,0,y,0,[(0,.5),(.7,1.6),(1.3,3.),(2,3.)],mat,8,3.,bas=0)
def lanterne_hexa(p):
    m=M()
    if p in('milieu','gauche'):
        chaine(m,0,16 if p=='milieu' else 14.4)
        if p=='gauche': rosace(m,14)
        return m
    n=6;r0,r1,h,y=2.1,3.2,7.2,2.6;P=lambda i,Y,r:(r*sin(2*pi*(i+.5)/n),Y,r*cos(2*pi*(i+.5)/n));w,hh=int(round(2*r1*4*sin(pi/n))),int(h*4);yy,xx=np.mgrid[:hh,:w];k=5.9-1.9*np.hypot((xx-(w-1)/2)/(w/2),(yy-hh*.5)/(hh/2))**2;im=rgba(OPB[np.clip(np.round(k),0,6).astype(int)]);f=(xx<1)|(xx>=w-1)|(yy<2)|(yy>=hh-1);im[f,:3]=LAI[np.where((xx==0)|(yy==0),5,3)][f]
    for i in range(n): q(m,[P(i,y,r0),P(i+1,y,r0),P(i+1,y+h,r1),P(i,y+h,r1)],im,3)
    tourne(m,0,y-2.6,0,[(0,.1),(.7,.55),(1.3,.35),(2.,1.6),(2.6,2.4)],LAI,n,3.,bas=0,haut=0);tourne(m,0,y+h,0,[(0,r1),(0,3.8),(.6,3.8),(1.5,2.3),(2.1,1.5),(2.6,1.7),(3.1,.5),(3.7,.3)],LAI,n,3.2,bas=0);chaine(m,y+h+3.4,16 if p=='droite' else 14.4)
    if p=='seul': rosace(m,14)
    return m
def anneau(m,R,y,h,n,mat,ph=0,t=3.):
    P=lambda i,r,Y:(r*sin(2*pi*(i+ph)/n),Y,r*cos(2*pi*(i+ph)/n));w=2*R*sin(pi/n)
    for i in range(n):
        im=lisse(w,h,mat,lambda u,v:t+1.2*(v>.8)-.9*(v<.2));im2=lisse(w,h,mat,lambda u,v:np.full(np.shape(u+v),t-1.2));q(m,[P(i,R+.4,y),P(i+1,R+.4,y),P(i+1,R+.4,y+h),P(i,R+.4,y+h)],im,0);q(m,[P(i+1,R-.4,y),P(i,R-.4,y),P(i,R-.4,y+h),P(i+1,R-.4,y+h)],im2,0)
        for s,Y in((1,y+h),(-1,y)): f=[P(i,R+.4,Y),P(i+1,R+.4,Y),P(i+1,R-.4,Y),P(i,R-.4,Y)];q(m,f if s>0 else f[::-1],lisse(w,.8,mat,lambda u,v:np.full(np.shape(u+v),4.4 if s>0 else 1.4)),0)
def lustre_cage(p):
    """grand lustre de fer : deux cercles, huit cotes galbees, bougies, coeur de lumiere"""
    m=M()
    if p in('milieu','gauche'):
        chaine(m,0,16)
        if p=='gauche': rosace(m,14,FER)
        return m
    import lf as L;R,r,y=11.,7.2,-6.;anneau(m,R,y+6,1.8,8,LAI,.5);anneau(m,r,y+15.4,1.4,8,LAI,.5)
    C=[(courbe((12,.6),(4.5,1.),(1.6,3.4),(1.1,6.8)),2.6),(courbe((1.1,6.8),(2.6,12),(8,12.4),(4.9,15.8)),2.6),(courbe((4.9,15.8),(6,19),(10.6,18),(11.4,21.4)),2.2),(spirale(2.,10.2,1.4,-pi*.5,1.1),1.8)]
    C+=[([(24-a,b) for a,b in c],e) for c,e in C];im=fer_plat(24,22,C,LAI)
    for k in range(4): plan(m,0,y,0,im,pi/8+pi/4*k)
    for k in range(8): a=pi/4*k+pi/8;L.porte(m,(R-.1)*sin(a),y+7.8,(R-.1)*cos(a),[4.4,3.8,4.8][k%3],k,LAI)
    tourne(m,0,y-1.8,0,[(0,.1),(.8,1.1),(1.7,.6),(2.6,1.5)],LAI,6,3.,bas=0);tourne(m,0,y+8,0,[(0,.4),(1.2,2.1),(3.6,2.5),(6,1.5),(7,.4)],OPB,8,5.6,d=3);tourne(m,0,y+15,0,[(0,.45),(5,.45),(5.6,1.3),(6.6,1.),(7,.4)],LAI,6,3.);chaine(m,y+21.4,16 if p=='droite' else 14.4)
    if p=='seul': rosace(m,14,FER)
    return m
# ---------------------------------------------------------------- mobilier
DOS='cuir rouge vert bois bleu cuir ocre rouge cuir'.split()
def livres(w,h,g=0,bas=0):
    """dos de livres serres, fond noir au-dessus ; 4 px par unite"""
    W,Hh=int(round(w*4)),int(round(h*4));r=np.random.default_rng(g);a=T('bois',np.full((Hh,W),.0));x=0
    while x<W:
        l=int(r.integers(4,8));l=min(l,W-x);mat=DOS[int(r.integers(len(DOS)))];hh=int(Hh*r.uniform(.72,.94));k=np.full((hh,l),4.+r.uniform(-.8,.9));k[:,0]+=1.2;k[:,-1]-=1.8;k[0]+=1.
        px=T(mat,k)
        for yy in(int(hh*.16),int(hh*.8)):
            if l>3: px[yy,1:-1]=T('or',np.full((1,l-2),6.))[0]
        if l>4 and r.random()<.6: px[int(hh*.3):int(hh*.3)+3,1:-1]=T(['rouge','bois'][int(r.integers(2))],np.full((3,l-2),2.))
        a[Hh-hh:,x:x+l]=px;x+=l
    return a
def couverture(g):
    r=np.random.default_rng(g);mat=['cuir','rouge','vert','bois','bleu'][g%5];h,w=30,22;y,x=np.mgrid[:h,:w];k=4.6+r.normal(0,.4,(h//3,w//3)).repeat(3,0).repeat(3,1)[:h,:w] if 0 else 4.6+.5*(r.random((h,w))>.8);k=k+1.3*(y==0)-1.3*(y==h-1)+.8*(x==0);im=T(mat,k)
    c=((x==3)|(x==w-4)|(y==3)|(y==h-4))&(x>2)&(x<w-3)&(y>2)&(y<h-3);c|=(np.abs(np.abs(x-(w-1)/2)+np.abs(y-(h-1)/2)-3.5)<.6);im[c]=T('or',np.full((1,1),6.5))[0,0];return im
def pupitre_livres(p):
    """meuble a livres : un rayon devant, un pupitre incline dessus. Deux dos a dos font le grand meuble du milieu"""
    m=M();g,d=p in('seul','gauche'),p in('seul','droite');E=1.4;x0=-8+E*g;x1=8-E*d;w=x1-x0
    pave(m,x0,0,-8,x1,2,5.6,5.,sans='lr',g=1);q(m,[(x0,2,2.6),(x1,2,2.6),(x1,11,2.6),(x0,11,2.6)],livres(w,9,3 if p=='milieu' else 5+g),3);q(m,[(x0,2,5.6),(x1,2,5.6),(x1,2,2.6),(x0,2,2.6)],bois(w,3,4),0) if 0 else None
    pave(m,x0,11,2.6,x1,12.4,7.4,6.2,sans='lrb',g=2);A,B=np.array([12.4,7.]),np.array([19.4,-6.4])                     # pente : (y, z) du bas vers le haut
    q(m,[(x0,A[0],A[1]),(x1,A[0],A[1]),(x1,B[0],B[1]),(x0,B[0],B[1])],bois(w,hypot(*(B-A)),6.6,7),0);pave(m,x0,12.4,6.9,x1,13.6,7.7,7.,sans='lr',g=3);pave(m,x0,18.6,-8,x1,20.6,-6,6.6,sans='lrd',g=4)
    q(m,[(x1,0,-8),(x0,0,-8),(x0,18.6,-8),(x1,18.6,-8)],bois(w,18.6,4.6,9),0)
    u=(B-A)/hypot(*(B-A));nn=np.array([u[1]*-1,u[0]]);R=lambda s,e:A+u*s+nn*e                                     # n : vers le haut et l'avant
    for i,(cx,s0,c) in enumerate([(-3.9,1.2,1),(3.6,3.6,3)] if p!='milieu' else [(-3.6,2.4,0),(3.8,1.2,2)]):
        a,b=cx-2.7,cx+2.7;s1=s0+7.4;e=1.05;pt=lambda X,s,E_:(X,*R(s,E_));q(m,[pt(a,s0,e),pt(b,s0,e),pt(b,s1,e),pt(a,s1,e)],couverture(c+i),0);tr=T('lin',np.tile([[7.],[5.],[7.5],[5.5]],(1,20)));cu=T(['cuir','rouge','vert','bois','bleu'][(c+i)%5],np.full((2,2),3.))
        q(m,[pt(a,s0,0),pt(b,s0,0),pt(b,s0,e),pt(a,s0,e)],tr,0);q(m,[pt(b,s1,0),pt(a,s1,0),pt(a,s1,e),pt(b,s1,e)],tr,0);q(m,[pt(b,s0,0),pt(b,s1,0),pt(b,s1,e),pt(b,s0,e)],tr,0);q(m,[pt(a,s1,0),pt(a,s0,0),pt(a,s0,e),pt(a,s1,e)],cu,0)
    for on,s in((g,-1),(d,1)):
        if not on: continue
        X=s*8;Y=X-s*E;pts=[(0,-8),(0,7.4),(13.9,7.4),(21,-6),(21,-8)]
        for xx,ss in((X,s),(Y,-s)):                             # joue : deux trapezes
            for a,b in(((0,-8),(0,7.4)),):
                f=[(xx,0,7.4),(xx,0,-8),(xx,13.9,-8),(xx,13.9,7.4)];h=[(xx,13.9,7.4),(xx,13.9,-8),(xx,21,-8),(xx,21,-6)]
                for z,(o,hh) in enumerate(((f,13.9),(h,7.1))): im=bois(15.4,hh,5.6+(ss<0)*.2-.5*z,11+z);im=im if ss>0 else im[:,::-1];q(m,o if ss>0 else [o[1],o[0],o[3],o[2]],im,0)
        l,r=min(X,Y),max(X,Y);q(m,[(l,0,7.4),(r,0,7.4),(r,13.9,7.4),(l,13.9,7.4)],bois(E,13.9,6.4,13),0);q(m,[(l,13.9,7.4),(r,13.9,7.4),(r,21,-6),(l,21,-6)],bois(E,15,7.4,14),0);q(m,[(l,21,-6),(r,21,-6),(r,21,-8),(l,21,-8)],bois(E,2,7.4,15),0);q(m,[(r,0,-8),(l,0,-8),(l,21,-8),(r,21,-8)],bois(E,21,4.6,16),0)
        tourne_b(m,(l+r)/2,21,-7,[(0,.8),(.6,1.),(1.,.5),(2.,1.3),(3.6,1.25),(4.6,.45),(5.4,.7),(6.2,.1)])
    return m
def tourne_b(m,x,y,z,L,n=6,mat='bois',t=6.):
    """piece tournee en bois"""
    P=lambda i,h,r:(x+r*sin(2*pi*(i+.5)/n),y+h,z+r*cos(2*pi*(i+.5)/n))
    for (y0,r0),(y1,r1) in zip(L,L[1:]):
        l=hypot(y1-y0,r1-r0);pt=(r0-r1)/l
        for i in range(n):
            a=2*pi*(i+1)/n;W,Hh=max(1,int(round(8*max(r0,r1)*sin(pi/n)))),max(1,int(round(l*4)));k=np.full((Hh,W),t+1.9*cos(a+.75)+1.5*pt);k[0]+=.9;k+=.35*(np.arange(W)%3==0);q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],T(mat,k),0)
    if L[-1][1]>.2:
        for i in range(n//2-1): h,r=L[-1];q(m,[P(i,h,r),P(i+1,h,r),P(n-2-i,h,r),P(n-1-i,h,r)],T(mat,np.full((4,4),t+1.6)),0)
def tablette_lecture(p):
    """longue table de lecture contre un rayonnage, portee par des consoles aux bouts"""
    m=M();g,d=p in('seul','gauche'),p in('seul','droite');s=('l' if not g else '')+('r' if not d else '')
    pave(m,-8,14.4,-8,8,16,6.6,6.6,sans=s,g=21);pave(m,-8+1.6*g,11.4,-8,8-1.6*d,14.4,-6.6,4.8,sans=s+'u',g=22);pave(m,-8+1.6*g,13.2,3.6,8-1.6*d,14.4,4.8,5.4,sans=s+'u',g=23)
    for on,x in((g,-7.4),(d,5.8)):
        if not on: continue
        Pr=[(0,-5.8),(4.4,-4.4),(8.4,-.2),(11.6,4.),(14.4,4.4)];X=x+1.6
        for k,((y0,a),(y1,b)) in enumerate(zip(Pr,Pr[1:])):
            q(m,[(x,y0,a),(X,y0,a),(X,y1,b),(x,y1,b)],bois(1.6,hypot(y1-y0,b-a),6.6-.4*k,30+k),0);q(m,[(X,y0,a),(X,y0,-8),(X,y1,-8),(X,y1,b)],bois(8+(a+b)/2,y1-y0,5.,34+k),0);q(m,[(x,y0,-8),(x,y0,a),(x,y1,b),(x,y1,-8)],bois(8+(a+b)/2,y1-y0,5.6,38+k),0)
        q(m,[(x,0,-8),(X,0,-8),(X,0,-5.8),(x,0,-5.8)],bois(1.6,2,2.6,42),0);q(m,[(X,0,-8),(x,0,-8),(x,14.4,-8),(X,14.4,-8)],bois(1.6,14,4,43),0)
    return m
def gaine():
    """piedestal a tables, pour un vase, un buste ou un globe"""
    m=M();pave(m,-5,0,-5,5,1.6,5,5.6,g=41);pave(m,-4.3,1.6,-4.3,4.3,2.6,4.3,6.6,sans='d',g=42);W,Hh=28,42;y,x=np.mgrid[:Hh,:W];k=5.+.5*(((x*7+y//11)%5)==0);b=np.minimum(np.minimum(x,W-1-x),np.minimum(y,Hh-1-y));k=k+np.where(b==5,np.where((x==5)|(y==5),-2.4,2.),0)+np.where(b==6,np.where((x==6)|(y==6),-1.2,1.),0)+np.where(b>8,.7,0)
    for a in range(4): c,s=cos(pi/2*a),sin(pi/2*a);rt=lambda X,Y,Z:(X*c+Z*s,Y,-X*s+Z*c);q(m,[rt(-3.5,2.6,3.5),rt(3.5,2.6,3.5),rt(3.5,13.2,3.5),rt(-3.5,13.2,3.5)],T('bois',k-.4*a),0)
    pave(m,-4.2,13.2,-4.2,4.2,14.4,4.2,6.4,g=43);pave(m,-5,14.4,-5,5,16,5,6.8,g=44);return m
def urne():
    """grand vase de Chine sombre, a dragons d'or effaces"""
    m=M();L=[(0,2.6),(.8,2.6),(1.6,2.1),(8.6,4.5),(11.8,4.7),(13.4,3.3),(14.4,1.9),(17.6,1.7),(19.2,3.1)];n=8;P=lambda i,h,r:(r*sin(2*pi*(i+.5)/n),h,r*cos(2*pi*(i+.5)/n))
    for j,((y0,r0),(y1,r1)) in enumerate(zip(L,L[1:])):
        l=hypot(y1-y0,r1-r0)
        for i in range(n):
            W,Hh=max(2,int(round(8*max(r0,r1)*sin(pi/n)))),max(1,int(round(l*4)));yy,xx=np.mgrid[:Hh,:W];k=np.full((Hh,W),2.6+1.6*cos(2*pi*(i+1)/n+.75)+1.1*(r0-r1)/l);k+=1.1*(xx==W//3)*(j in(2,3));im=T('vert',k)
            if j==2: v=(yy/Hh);u=(xx+i*W)/(W*n);f=(np.abs(v-.5-.2*np.sin(u*8*pi)-.06*np.sin(u*40*pi))<.045)|(np.abs(v-.5-.2*np.sin(u*8*pi+1.)-.1*np.sin(u*26*pi))<.022)|(yy<2)|(v>.9)&(xx%4<2);im[f]=T('or',k*.7+3.4)[f]
            elif j in(0,7): im=T('or',k+2)
            elif Hh>3: im[0]=T('or',np.full((1,W),6.))[0]
            q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],im,0)
    h,r=L[-1]
    for i in range(3): q(m,[P(i,h-.3,r),P(i+1,h-.3,r),P(6-i,h-.3,r),P(7-i,h-.3,r)],T('vert',np.full((3,8),.0)),0)
    return m
def fleche():
    """pinacle gothique : socle, quatre gables, fleche a crochets (plans croises) ; se pose sur un poteau de balustrade"""
    m=M();pave(m,-3.6,0,-3.6,3.6,1.4,3.6,6.6,g=51);pave(m,-2.8,1.4,-2.8,2.8,8.4,2.8,5.6,sans='du',g=52)
    for a in range(4):
        c,s=cos(pi/2*a),sin(pi/2*a);rt=lambda X,Y,Z:(X*c+Z*s,Y,-X*s+Z*c);q(m,[rt(-3.6,7.6,3.6),rt(3.6,7.6,3.6),rt(0,14.4,3.6),rt(0,14.4,3.6)],bois(7.2,6.8,6.4-.3*a,50),0);q(m,[rt(3.6,7.6,3.6),rt(-3.6,7.6,3.6),rt(-3.6,7.6,-3.6),rt(3.6,7.6,-3.6)],bois(7.2,6.6,2.6,49),0) if a==0 else None
        for sg in(-1,1): f=[rt(sg*3.6,7.6,3.6),rt(0,14.4,3.6),rt(0,14.4,0),rt(sg*3.6,7.6,3.6)];q(m,f if sg<0 else f[::-1],bois(3,6,6.8,53),0)
    y0,y1=9.,29.;P=lambda i,h,r:(r*sin(pi/2*(i+.5))*2**.5,h,r*cos(pi/2*(i+.5))*2**.5)
    for i in range(4): q(m,[P(i,y0,1.9),P(i+1,y0,1.9),P(i+1,y1,.3),P(i,y1,.3)],bois(3.4,20,6.2-.5*i,54+i),0)
    W,Hh=48,88;a=np.zeros((Hh*8,W*8),'uint8')
    for t in np.linspace(.12,.86,5):
        for s in(-1,1): r=1.9*(1-t)+.3*t;x=6+s*(r+1.05);yy=(y0+20*t);cv2.ellipse(a,(int(x*32),int((31-yy)*32)),(38,26),-35*s,0,360,255,-1);cv2.line(a,(int((6+s*r*.6)*32),int((31-yy+.9)*32)),(int(x*32),int((31-yy)*32)),255,26)
    cv2.circle(a,(6*32,int(1.2*32)),34,255,-1);cv2.line(a,(6*32,30),(6*32,4*32),255,16);b=cv2.resize(a,(W,Hh),interpolation=cv2.INTER_AREA)>118;p=np.pad(b,1);k=6.+1.6*(b&~p[:-2,1:-1])-1.5*(b&~p[2:,1:-1]);im=T('bois',k);im[~b]=0
    for a_ in(pi/4,-pi/4): c,s=cos(a_)*6,sin(a_)*6;q(m,[(-c,9,-s),(c,9,s),(c,31,s),(-c,31,-s)],im,1)
    return m
def grille(p):
    """grille de fer forge plate, deux blocs et demi : volutes en bas, barreaux et pointes en haut"""
    m=M();w,h=16,40;g,d=p in('seul','gauche'),p in('seul','droite');T_=[([(0,1),(16,1)],3.4),([(0,14.2),(16,14.2)],3.),([(0,17.2),(16,17.2)],3.),([(0,31),(16,31)],3.)]
    T_+=[([(8+4.6*cos(t),7.6+4.6*sin(t)) for t in np.linspace(0,2*pi,49)],2.2)]
    for k in range(4): a=pi/2*k;T_+=[([(8+.9*cos(a+pi/4),7.6+.9*sin(a+pi/4)),(8+4.2*cos(a),7.6+4.2*sin(a)),(8+.9*cos(a-pi/4),7.6+.9*sin(a-pi/4))],1.6)]
    for sx in(-1,1):
        for sy in(-1,1): T_+=[(spirale(8+sx*5.7,7.6+sy*4.4,1.7,-sx*pi/4*sy,1.2,sx*sy),1.7)]
    pts=[];P_=[(x,34.6 if i%2 else 36.4) for i,x in enumerate((1.6,4.8,8,11.2,14.4))] if p!='x' else []
    for x,y in P_: T_+=[([(x,14.2),(x,y)],2.6)]
    im=fer_plat(w,h,T_,FER,t=3.4,points=[(x,y,.75) for x,y in P_]+[((P_[i][0]+P_[i+1][0])/2,15.7,.85) for i in range(4)]);k=im[...,3]>0
    for x,y in P_:                                             # fers de lance
        for j in range(12): r=1.6*(1-abs(j-3)/ (9 if j>3 else 3.5));X0,X1=int(round((x*4)-r*2)),int(round((x*4)+r*2));Y=int((h-y)*4-j);im[Y,X0:X1+1]=(*FER[4 if j%4 else 6],255)
    q(m,[(-8,0,0),(8,0,0),(8,40,0),(-8,40,0)],im,1)
    for on,x in((g,-7.1),(d,7.1)):
        if on: tourne(m,x,0,0,[(0,1.5),(1.4,1.5),(1.8,.9),(32,.9),(32.6,1.5),(33.6,1.5),(34.4,.6),(35.6,1.2),(37.2,.1)],FER,4,3.)
    return m
MODS=('seul','gauche','milieu','droite')
# id, nom, onglet, sorte, fonction, module, options de ajouter
CAT=[('lampe_opaline',"Lampe à pétrole, globe d'opaline",4,'objet',lampe_opaline,0,dict(lumiere=15)),('applique_bras','Lampe de lecture à bras',4,'mur',applique_bras,0,dict(lumiere=14,mou=1)),('applique_tulipe','Applique tulipe',4,'mur',applique_tulipe,0,dict(lumiere=14,mou=1)),('lampadaire','Lampadaire à pétrole',4,'',lampadaire,0,dict(lumiere=15)),
 ('pupitre_livres','Pupitre à livres',2,'',pupitre_livres,1,{}),('tablette_lecture','Table de lecture à consoles',1,'',tablette_lecture,1,{}),('gaine','Piédestal',3,'',gaine,0,{}),('urne','Grand vase de Chine',3,'',urne,0,{}),('fleche','Flèche gothique',3,'',fleche,0,{}),('grille','Grille de fer forgé',3,'',grille,1,{})]
_=lambda *b:[list(b)]
PEND=[('lanterne_hexa','Lanterne hexagonale','pend',lanterne_hexa,15,dict(bas=_(4.5,0,4.5,11.5,16,11.5),haut=_(7,0,7,9,16,9))),('lustre_cage','Grand lustre de bibliothèque','pend',lustre_cage,15,dict(bas=_(2,0,2,14,16,14),haut=_(7,0,7,9,16,9)))]
if __name__=='__main__':
    import oeil,sys
    U=lambda m,dx=0,dy=0:[(v/16+np.array([dx,dy,0]),im,uv,1 if d in(1,5) else 0,d in(0,1)) for v,im,uv,d in m.f];L=[]
    def vue(n,Q,e,f=58,c=None): o=oeil.Oeil(Q);C=o.c if c is None else np.array(c);L.append((f'{n} {len(Q)} f.',o,o.c+np.array(e)*o.R,C,f))
    for i,nom,_o,_s,f,mod,_k in CAT:
        if not mod: Q=U(f());vue(i,Q,(.9,.5,1.9));vue(i+' dessous',Q,(-.7,-.7,1.6)) if 'l' in i[:2] or 'app' in i else None
        else: vue(i+' seul',U(f('seul')),(.9,.7,1.8));vue(i+' x3',U(f('gauche'))+U(f('milieu'),1)+U(f('droite'),2),(-.6,.5,1.6));vue(i+' dos',U(f('seul')),(-.9,.3,-1.8))
    for i,nom,_s,f,*_k in PEND: vue(i,U(f('seul')),(.7,.2,1.9));vue(i+' dessous',U(f('droite')),(.4,-1.5,1.))
    oeil.planche(L,440,5).save('/tmp/bl.png')
