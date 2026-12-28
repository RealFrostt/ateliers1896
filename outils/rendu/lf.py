"""Luminaires du mod, en 3D legere (planche 5, df.py) : petits volumes fermes, peu de pans, modele par la lumiere peinte ; seules les volutes de fer plat et les flammes sont des plans.
Un modele : 16 px par bloc, y=0 au sol, le mur en z=-8. pile : morceaux empilables (seul, droite=bas, milieu, gauche=haut) ; pend : pareil mais accroches au plafond (droite=le luminaire, au-dessus=la chaine)."""
import numpy as np
from math import *
from mb import M
import df
from df import q,rgba,fer_plat,spirale,courbe,sprite,FER,LAI,CUI,ARG,VER,FEU,ABJ,CIR
RAMPES=dict(ferl=FER,laiton=LAI,cuivrel=CUI,etain=ARG,verrel=VER,abat=ABJ);NOMS=dict(ferl='Fer',laiton='Laiton',cuivrel='Cuivre',etain='Étain',verrel='Abat-jour',abat='Abat-jour')
T8=2*pi/8
def lisse(w,h,mat,k):
    """plaque de metal poli : k(u,v) donne le ton, u de gauche a droite, v de bas en haut ; aucun bruit"""
    w,h=max(1,int(round(w*4))),max(1,int(round(h*4)));y,x=np.mgrid[:h,:w];return rgba(mat[np.clip(np.round(np.broadcast_to(k((x+.5)/w,1-(y+.5)/h),(h,w))),0,6).astype(int)])
def tourne(m,x,y,z,L,mat,n=6,t=3.,ph=.5,bas=1,haut=0,d=0):
    """piece tournee, fermee : L = [(hauteur, rayon)] ; lumiere en haut a gauche, arete claire en haut de chaque moulure"""
    P=lambda i,h,r:(x+r*sin(2*pi*(i+ph)/n),y+h,z+r*cos(2*pi*(i+ph)/n))
    for (y0,r0),(y1,r1) in zip(L,L[1:]):
        l=hypot(y1-y0,r1-r0);pente=(r0-r1)/l
        for i in range(n):
            a=2*pi*(i+ph+.5)/n;b=t+1.15*cos(a+.75)+1.1*pente;w=max(.3,2*max(r0,r1)*sin(pi/n));e=.8 if l>.9 else 0
            q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],lisse(w,max(.25,l),mat,lambda u,v,b=b,e=e,l=l:b+e*(v>1-.26/l)-e*.8*(v<.26/l)*(l>1.2)-.35*(u>.8)),d)
    for c,(h,r),s_ in((bas,L[0],-1),(haut,L[-1],1)):
        if not c or r<.2: continue
        im=lisse(2*r,r,mat,lambda u,v,s_=s_:np.full(np.shape(u+v),t+(1.2 if s_>0 else -1.6)))
        for i in range(0,n//2-1): f=[P(i,h,r),P(i+1,h,r),P(n-2-i,h,r),P(n-1-i,h,r)];q(m,f if s_>0 else f[::-1],im,d)
def bloc(m,x0,y0,z0,x1,y1,z1,mat,t=3.,d=0,sans=''):
    F=dict(f=([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],x1-x0,y1-y0,.6),b=([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],x1-x0,y1-y0,-.3),l=([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],z1-z0,y1-y0,.3),r=([(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],z1-z0,y1-y0,-.6),u=([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],x1-x0,z1-z0,1.2),d=([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],x1-x0,z1-z0,-1.6))
    for c,(p,w,h,b) in F.items():
        if c in sans: continue
        q(m,p,lisse(w,h,mat,lambda u,v,b=b,h=h:t+b+.8*(v>1-.26/max(h,.3))*(h>.8)-.3*(u>.8)),d)
def bougie(m,x,y,z,h,r=1.,n=0): df.cire(m,x,y,z,h,r,n)
def coupelle(m,x,y,z,mat,h=1.5,r=1.95,t=3.):
    """porte-bougie : une coupe carree fermee, cinq faces"""
    c=2**.5;P=lambda i,Y,R:(x+R*c*sin(2*pi*(i+.5)/4),y+Y,z+R*c*cos(2*pi*(i+.5)/4))
    for i in range(4):
        b=t+1.*cos(2*pi*(i+1)/4+.75);q(m,[P(i,0,.65),P(i+1,0,.65),P(i+1,h,r),P(i,h,r)],lisse(2*r,h*1.3,mat,lambda u,v,b=b:b-.9+2.4*(v>.68)-1.2*((v>.55)&(v<=.68))),0)
    q(m,[P(0,h,r),P(1,h,r),P(2,h,r),P(3,h,r)] if False else [(x-r,y+h,z+r),(x+r,y+h,z+r),(x+r,y+h,z-r),(x-r,y+h,z-r)],lisse(2*r,2*r,mat,lambda u,v:t+1.2-1.1*((np.abs(u-.5)<.36)&(np.abs(v-.5)<.36))),0)
def porte(m,x,y,z,h,n,mat=FER): coupelle(m,x,y,z,mat);bougie(m,x,y+1.5,z,h,1,n)
def plan(m,x,y,z,im,a=0):
    h,w=im.shape[0]/4,im.shape[1]/8;c,s=cos(a)*w,sin(a)*w;q(m,[(x-c,y,z-s),(x+c,y,z+s),(x+c,y+h,z+s),(x-c,y+h,z-s)],im,5)
def chaine(m,y0,y1,x=0,z=0):
    n=max(2,int(round((y1-y0)*4)));im=sprite([['.aa.','a..b','a..b','.bb.','.ab.','.ab.','.ab.'][i%7] for i in range(n)],{'a':'525a63','b':'2c3138'})
    for a in(pi/4,-pi/4): plan(m,x,y0,z,im,a)
def verre4(m,x,y,z,r0,r1,h,mat):
    """quatre carreaux lumineux dans leurs montants"""
    c=2**.5;P=lambda i,Y,R:(x+R*c*sin(2*pi*(i+.5)/4),y+Y,z+R*c*cos(2*pi*(i+.5)/4));w=int(round((r0+r1)*4));hh=int(round(h*4));yy,xx=np.mgrid[:hh,:w];u=(xx-(w-1)/2)/(w/2);v=(yy-(hh-1)*.55)/(hh/2);k=6.3-2.6*np.hypot(u,v)**1.6;im=rgba(FEU[np.clip(np.round(k),0,6).astype(int)]);d=np.abs(xx-(w-1)/2)
    f=(xx<2)|(xx>=w-2)|(yy<2)|(yy>=hh-2)|(yy<2+np.clip((d-w*.18)/(w*.32),0,1)**1.4*hh*.16);g=np.where((xx==0)|(yy==0),4,np.where((xx==1)|(yy>=hh-1),2,3));im[f,:3]=mat[g][f]
    for i in range(4): q(m,[P(i,0,r0),P(i+1,0,r0),P(i+1,h,r1),P(i,h,r1)],im,3)
def lanterne(m,x,y,z,mat=FER,r0=2.,r1=2.9,h=6.4,culot=1):
    c=2**.5
    if culot: tourne(m,x,y-3,z,[(0,.15),(.9,.75),(1.7,.35),(3,(r0+.5)*c)],mat,4,bas=0)
    else: tourne(m,x,y-.8,z,[(0,(r0+.6)*c),(.8,(r0+.6)*c)],mat,4,haut=1)
    verre4(m,x,y,z,r0,r1,h,mat);T=y+h
    tourne(m,x,T,z,[(0,r1*c),(0,(r1+.9)*c),(.6,(r1+.9)*c),(1.9,(r1-.7)*c),(2.5,1.35*c),(3.4,1.35*c),(3.4,1.6*c),(3.9,1.6*c),(4.6,.6*c),(5.2,.35),(5.8,.62),(6.4,.1)],mat,4,bas=0);return T+6.2
def potence():
    m=M();t=lanterne(m,0,2.6,1.4,r0=1.7,r1=2.5,h=5.2);w,h=11,12;y=14.2
    im=fer_plat(w,h,[(courbe((0,.8),(4.6,1.2),(6.,6.2),(8.4,8),(8.8,11.6)),2.8),(spirale(3.4,7.2,3.,-pi*.62,1.35),2.4),(spirale(6.6,9.2,1.4,pi*.9,1.1,-1),1.8)],points=[(5.7,4.8,.6)]);q(m,[(0,y-11.4,-8),(0,y-11.4,3),(0,y+.6,3),(0,y+.6,-8)],im,5)
    bloc(m,-.45,y,-7.4,.45,y+.9,2.6,FER,3.4,sans='b');bloc(m,-1.2,y-1.4,-8,1.2,y+1.6,-7.4,FER,3,sans='b');bloc(m,-1.1,2.4,-8,1.1,4.6,-7.4,FER,3,sans='b');return m
def suspendue(p):
    m=M()
    if p in('milieu','gauche'): chaine(m,0,16);return m
    t=lanterne(m,0,3,0,r0=2,r1=2.9,h=5.2);chaine(m,t-.4,16);return m
def posee():
    m=M();lanterne(m,0,.8,0,culot=0,r0=2.2,r1=3.1,h=6.4);plan(m,0,9.4,0,fer_plat(6.4,5.4,[(courbe((.5,0),(.1,6.6),(6.3,6.6),(5.9,0)),2.6)]),0);return m
def au_mur(L):
    m=M()
    for i,(x,y,z,h) in enumerate(L): bloc(m,x-.5,y+.1,-7.4,x+.5,y+1.1,z-.5,FER,3,sans='bf');tourne(m,x,y-1.2,z,[(0,.1),(.7,.6),(1.2,.9)],FER,4,bas=0);porte(m,x,y,z,h,i);bloc(m,x-1.2,y-1.3,-8,x+1.2,y+2.3,-7.4,FER,3,sans='b')
    return m
def bougeoir():
    m=M();tourne(m,0,0,0,[(0,2.7),(.6,2.7),(1.4,1.),(2.2,.8),(3,2.9),(3.6,3.9),(4,3.9),(3.6,2.9),(3.6,1.5),(4.6,1.4)],ARG,8,3.3,haut=1);bougie(m,0,4.4,0,6,1.,1)
    im=fer_plat(4.6,4.6,[(spirale(2.3,2.3,1.75,0,1.05,1,.9),2.6)],ARG);plan(m,-5.9,1.2,0,im);return m
def fut_(m,y0,y1,r=.75,nœuds=(),n=4):
    L=[(y0,r)]
    for k in nœuds: L+=[(k-.6,r),(k-.25,r*1.75),(k+.25,r*1.75),(k+.6,r)]
    tourne(m,0,0,0,L+[(y1,r)],FER,n,bas=0)
def bras(m,y,dy=0,a=0,w=14):
    im=fer_plat(w,6.4,[(courbe((1.4,6.4),(1,.6),(w*.4,.4),(w/2,2.6)),3.2),(courbe((w-1.4,6.4),(w-1,.6),(w*.6,.4),(w/2,2.6)),3.2),(spirale(w*.33,3.6,1.3,-pi*.7,1.2),2),(spirale(w*.67,3.6,1.3,-pi*.3,1.2,-1),2)]);plan(m,0,y+dy,0,im,a)
def chandelier():
    m=M();tourne(m,0,0,0,[(0,4.1),(.7,4.1),(1.3,2.6),(1.9,1.1)],FER,4);fut_(m,1.9,7.6,.75,(4.6,));bras(m,2.2,w=13);porte(m,0,7.6,0,4.8,0);porte(m,-5.1,7.6,0,3.4,1);porte(m,5.1,7.6,0,3.4,2);return m
def lampe():
    m=M();tourne(m,0,0,0,[(0,2.9),(.7,2.9),(1.3,1.7),(2.1,.7),(3.4,.6),(4.5,1.8),(5.4,1.6),(6.6,.6),(8.8,.5)],LAI,8,2.8)
    w=5.9*2*sin(pi/8);H_=int(6.6*4);W_=int(round(w*4));y,x=np.mgrid[:H_,:W_];k=5.6-2.4*np.abs(y/H_-.6)**1.2*1.7-np.where(x%3==0,.9,0);im=rgba(ABJ[np.clip(np.round(k),0,6).astype(int)]);im[:2,:,:3]=LAI[4];im[2,:,:3]=LAI[2];im[-3,:,:3]=LAI[4];im[-2:,:,:3]=np.where((x[-2:]%2==0)[...,None],LAI[5],LAI[3])
    P=lambda i,h,r:(r*sin(2*pi*(i+.5)/8),h,r*cos(2*pi*(i+.5)/8))
    for i in range(8): q(m,[P(i,8.2,5.9),P(i+1,8.2,5.9),P(i+1,14,3.1),P(i,14,3.1)],im,5)
    for i in range(3): q(m,[P(i,13.4,3.1),P(i+1,13.4,3.1),P(6-i,13.4,3.1),P(7-i,13.4,3.1)],lisse(6,2,FEU,lambda u,v:np.full(np.shape(u+v),5.)),5)
    tourne(m,0,13.4,0,[(0,.5),(.8,.5),(1.2,.9),(1.8,.8),(2.4,.1)],LAI,4,3.4,bas=0);return m
def banquier():
    """pied de laiton a gradins, col, bras en etrier et abat-jour de verre vert en demi-cylindre"""
    m=M();Z=-.3;tourne(m,0,0,Z,[(0,3.3),(.6,3.3),(1.,2.7),(1.5,2.5),(2.1,1.),(3,.6)],LAI,8,2.9);tourne(m,0,3,Z,[(0,.6),(1.8,.5),(2.2,1.),(2.8,1.),(3.2,.5),(7.6,.45)],LAI,6,3.,bas=0)
    L=5.8;n=7;R=3.5;y0=8.2;P=[(R*cos(pi*i/n),y0+3.1*sin(pi*i/n)) for i in range(n+1)]
    for i,((z0,a),(z1,b)) in enumerate(zip(P,P[1:])):
        l=hypot(z1-z0,b-a);s=(i+.5)/n;t=1.5+3.*exp(-((s-.36)/.2)**2)
        def k(u,v,t=t,i=i): c=t+1.3*np.exp(-((u-.2)/.05)**2)*(i<4)+.5*np.exp(-((u-.27)/.02)**2)*(i<4);return np.where((u<.022)|(u>.978),0,c)
        im=lisse(2*L,l,VER,k);w=im.shape[1];im[:,[0,1,-2,-1],:3]=LAI[[4,3,3,4]]
        if i in(0,n-1): im[-1 if i==0 else 0,:,:3]=LAI[5];im[-2 if i==0 else 1,:,:3]=LAI[3]
        q(m,[(-L,a,z0),(L,a,z0),(L,b,z1),(-L,b,z1)],im,5 if i in(0,n-1) else 1)
    for s in(-1,1):                                            # joues pleines, cerclees de laiton
        w,h=28,13;y,x=np.mgrid[:h,:w];zz=(x+.5)/4-3.5;yy=(h-y-.5)/4;d=(zz/3.5)**2+(yy/3.1)**2;im=rgba(VER[np.clip(np.round(2.6-.9*d+(s<0)*.5),0,6).astype(int)]);r=(d>.74)|(yy<.5);im[r,:3]=LAI[np.where(d>.9,4,3)[r]]
        T=[(s*L,y0+3.1*sin(pi*i/n),R*cos(pi*i/n)) for i in range(n+1)];U=lambda p:((p[2]+3.5)/7,1-(p[1]-y0)/3.25)
        for i in range(3):
            f=[T[i],T[i+1],T[n-1-i],T[n-i]];f=f if s<0 else f[::-1];m.f.append((np.array(f,float),im,np.array([U(p) for p in f]),1))
        tourne(m,s*(L+.25),y0+.5,0,[(0,.55),(1.1,.55)],LAI,4,3.2,haut=1)
    k=lambda u,v:6.2-np.hypot((u-.5)*2,(v-.5)*2)*2.;q(m,[(-L+.1,y0+.35,3.4),(L-.1,y0+.35,3.4),(L-.1,y0+.35,-3.4),(-L+.1,y0+.35,-3.4)],lisse(2*L,6.8,FEU,k),5)
    im=sprite(['b','a','b','a','b','a','b','a','b','a','c','c'],{'a':'c99d4e','b':'7d5727','c':'ecca80'});q(m,[(2.2,y0-2.6,2.2),(2.45,y0-2.6,2.2),(2.45,y0+.4,2.2),(2.2,y0+.4,2.2)],im,5);return m
def reverbere(p):
    m=M();n=6;fr=1.1
    if p=='milieu': tourne(m,0,0,0,[(0,fr),(16,fr)],CUI,n,2.8,bas=0);return m
    if p=='droite': tourne(m,0,0,0,[(0,4.5),(1.8,4.5),(2.5,3.3),(3.2,3.1),(8.6,2.),(9,2.7),(9.9,2.7),(10.8,fr),(16,fr)],CUI,n,2.7);return m
    Y=0
    if p=='seul': tourne(m,0,0,0,[(0,3.6),(1,3.6),(1.8,2.)],CUI,n,2.7,haut=1);Y=.6
    tourne(m,0,Y,0,[(0,fr),(.8,fr),(1.3,1.9),(1.9,1.9),(2.6,2.5)],CUI,n,3.,bas=0,haut=1);Y+=2.6;h=7.4;r0,r1=2.35,3.7;P=lambda i,H,r:(r*sin(2*pi*(i+.5)/n),H,r*cos(2*pi*(i+.5)/n))
    w,hh=int(round((r0+r1)*4*sin(pi/n)*1.)),int(h*4);yy,xx=np.mgrid[:hh,:w];k=6.3-2.4*np.hypot((xx-(w-1)/2)/(w/2),(yy-hh*.55)/(hh/2))**1.6;im=rgba(FEU[np.clip(np.round(k),0,6).astype(int)]);f=(xx<1)|(xx>=w-1)|(yy<2)|(yy>=hh-2);im[f,:3]=CUI[np.where((xx==0)|(yy==0),5,3)][f]
    for i in range(n): q(m,[P(i,Y,r0),P(i+1,Y,r0),P(i+1,Y+h,r1),P(i,Y+h,r1)],im,3)
    tourne(m,0,Y+h,0,[(0,r1),(0,4.8),(.7,4.8),(1.8,3.3),(2.3,3.3),(3.4,1.5),(4,1.5),(4.8,.5),(5.4,.85),(6,.1)],CUI,n,3.1,bas=0);return m
def lustre(p):
    m=M()
    if p in('milieu','gauche'): chaine(m,0,16);return m
    R,n,y=10.6,8,1.;P=lambda t,r,Y:(r*sin(t),Y,r*cos(t));w=2*R*sin(pi/n)
    for i in range(n):
        a,b=[2*pi*(i+j)/n for j in(0,1)]
        def ext(t):
            im=lisse(w,1.8,FER,lambda u,v:t+1.*(v>.86)-.8*(v<.14));im[3,3::8,:3]=FER[6];im[4,3::8,:3]=FER[1];return im
        q(m,[P(a,R+.5,y),P(b,R+.5,y),P(b,R+.5,y+1.8),P(a,R+.5,y+1.8)],ext(3.2),0);q(m,[P(b,R-.5,y),P(a,R-.5,y),P(a,R-.5,y+1.8),P(b,R-.5,y+1.8)],ext(2.3),0)
        for s,Y in((1,y+1.8),(-1,y)): f=[P(a,R+.5,Y),P(b,R+.5,Y),P(b,R-.5,Y),P(a,R-.5,Y)];q(m,f if s>0 else f[::-1],lisse(w,1,FER,lambda u,v:np.full(np.shape(u+v),4.2 if s>0 else 1.4)),0)
        x,_,z=P(a,R,0);porte(m,x,y+1.8,z,[4.4,3.6,5.][i%3],i)
    for k in range(2):
        a=pi/4+pi/2*k;im=fer_plat(R*2,6,[([(0,.9),(R*2,.9)],3.4),(spirale(5,3.1,1.9,-pi/2,1.2),2.2),(spirale(R*2-5,3.1,1.9,-pi/2,1.2,-1),2.2)]);plan(m,0,y,0,im,a)
        for s in(-1,1):                                        # quatre chaines, de l'anneau au moyeu
            c,d=s*sin(a+pi/2)*R*.97,s*cos(a+pi/2)*R*.97;l=int(hypot(R,12)*4);ch=sprite([['.a.','a.b','a.b','.b.','.a.','.b.'][i%6] for i in range(l)],{'a':'6d747c','b':'2c3138'});ex,ez=cos(a+pi/2)*.4,-sin(a+pi/2)*.4;q(m,[(c-ex,y+1.6,d-ez),(c+ex,y+1.6,d+ez),(ex,14.2,ez),(-ex,14.2,-ez)],ch,5)
    tourne(m,0,0,0,[(-1,.1),(-.2,.9),(.6,1.5),(2.2,1.2),(3,.5),(13.6,.5),(13.8,1.2),(14.8,1.2),(15.2,.4)],FER,6,3.,bas=0);chaine(m,14.8,16);return m
def candelabre(p):
    m=M()
    def pieds():
        im=fer_plat(12,6,[(courbe((1,.6),(1.2,4.6),(5,2.2),(6,5.6)),3.8),(courbe((11,.6),(10.8,4.6),(7,2.2),(6,5.6)),3.8)],points=[(1.1,.8,.8),(10.9,.8,.8)])
        for a in(pi/4,-pi/4): plan(m,0,0,0,im,a)
        tourne(m,0,3.6,0,[(0,.2),(.7,1.1),(1.4,.8)],FER,6,bas=0)
    if p=='droite': pieds();fut_(m,5,16,.8,(10,),6);return m
    if p=='milieu': fut_(m,0,16,.8,(8,),6);return m
    if p=='seul': pieds();fut_(m,5,9.4,.8,(),6);B=9.4
    else: fut_(m,0,9.4,.8,(3.4,),6);B=9.4
    porte(m,0,B,0,4.4,0);bras(m,B-7.2);bras(m,B-8.8,a=pi/2)
    for j,(a,dy) in enumerate(((0,-.9),(pi/2,-2.5))):
        for i,k in enumerate((-1,1)): porte(m,k*cos(a)*5.6,B+dy,k*sin(a)*5.6,3.2+.6*i,i+2*j+1)
    return m
# id, nom, sorte, fonction, lumiere, volumes (en pixels, avant au nord), pose, lumiere seulement en haut (pile) ou en bas (pend)
_=lambda *b:[list(b)]
CAT=[('lanterne_potence','Lanterne à potence','mur',potence,15,_(4,0,2,12,16,16)),('lanterne_suspendue','Lanterne suspendue','pend',suspendue,15,dict(bas=_(4.5,0,4.5,11.5,16,11.5),haut=_(7,0,7,9,16,9))),('lanterne_posee','Lanterne à poser','objet',posee,15,_(4.5,0,4.5,11.5,14,11.5)),
 ('bougies_trois','Trois bougies au mur','mur',lambda:au_mur([(-4.4,3.4,-4.6,4),(0,5.4,-3.4,4.8),(4.4,2.2,-4.6,4.6)]),14,_(1,1,2,15,16,16)),('bougies_deux','Deux bougies au mur','mur',lambda:au_mur([(-2.6,2.6,-4.6,4),(2.6,4.6,-4.2,5)]),13,_(3,1,2,13,16,16)),('bougeoir','Bougeoir à anse','objet',bougeoir,12,_(4,0,4,12,13,12)),('chandelier','Chandelier de fer','objet',chandelier,14,_(1,0,4,15,16,12)),
 ('lampe_abatjour','Lampe à abat-jour','objet',lampe,14,_(3,0,3,13,16,13)),('lampe_banquier','Lampe de banquier','objet',banquier,14,_(2,0,4,14,12,12)),('reverbere','Réverbère','pile',reverbere,15,dict(bas=_(4,0,4,12,16,12),milieu=_(6,0,6,10,16,10),haut=_(4,0,4,12,16,12))),('lustre_fer','Lustre de fer','pend',lustre,15,dict(bas=_(0,0,0,16,12,16),haut=_(7,0,7,9,16,9))),('candelabre','Candélabre sur pied','pile',candelabre,14,dict(bas=_(5,0,5,11,16,11),milieu=_(6.5,0,6.5,9.5,16,9.5),haut=_(2,0,2,14,16,14)))]
PILE=('seul','droite','milieu','gauche')
def modeles(c): return [(c[0]+'_'+p,c[3](p)) for p in PILE] if c[2] in('pile','pend') else [(c[0],c[3]())]
if __name__=='__main__':
    import oeil,sys
    L=[];U=lambda m,dy=0:[(v/16+np.array([0,dy,0]),im,uv,1 if d in(1,5) else 0,d in(0,1)) for v,im,uv,d in m.f]
    for c in CAT:
        D=dict(modeles(c));nb=len(U(next(iter(D.values()))));Q=U(D[c[0]+'_seul'] if len(D)>1 else D[c[0]]);o=oeil.Oeil(Q);k=o.R;L.append((f'{c[1]} {nb} f.',o,o.c+np.array([.9,.55,1.9])*k,o.c,58));print(c[0],{n:len(m.f) for n,m in D.items()})
    for c,h in((CAT[9],4),(CAT[11],3),(CAT[10],3),(CAT[1],3)):
        D=dict(modeles(c));Q=[]
        for y in range(h): Q+=U(D[c[0]+'_'+('droite' if y==0 else 'gauche' if y==h-1 else 'milieu')],y)
        o=oeil.Oeil(Q);k=o.R;L.append((f'{c[1]} x{h}',o,o.c+np.array([.9,.25,2.])*k,o.c,52))
    o=oeil.Oeil(U(CAT[10][3]('seul')));L.append(('lustre dessous',o,o.c+np.array([.5,-1.6,1.2]),o.c,65));L.append(('lustre dessus',o,o.c+np.array([.5,1.3,1.2]),o.c,65));o=oeil.Oeil(U(CAT[9][3]('gauche')));L.append(('tete dessous',o,o.c+np.array([.3,-1.,.6]),o.c,60));o=oeil.Oeil(U(CAT[7][3]()));L.append(('lampe dessus',o,o.c+np.array([.3,1.1,.6]),o.c,55))
    oeil.planche(L,440,5).save('/tmp/lf.png')
