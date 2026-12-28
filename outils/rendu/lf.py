"""Luminaires du mod, en 3D tres legere (planche 5 validee, df.py) : le metal est une silhouette dessinee sur deux plans croises, seuls la cire, le verre et les abat-jour ont un volume.
Un modele : 16 px par bloc, y=0 au sol, le mur en z=-8. pile : morceaux empilables (seul, droite=bas, milieu, gauche=haut) ; pend : pareil mais accroches au plafond (droite=le luminaire, au-dessus=la chaine)."""
import numpy as np
from math import *
from mb import M
import df
from df import q,rgba,metal,fer_plat,spirale,courbe,flamme,sprite,vitre,FER,LAI,CUI,ARG,VER,FEU,ABJ,CIR
RAMPES=dict(ferl=FER,laiton=LAI,cuivrel=CUI,etain=ARG,verrel=VER,abat=ABJ);NOMS=dict(ferl='Fer',laiton='Laiton',cuivrel='Cuivre',etain='Étain',verrel='Abat-jour',abat='Abat-jour')
def silh(L,mat,t=3.,H=None,W=None,graine=3):
    """silhouette tournee : L = [(y, rayon)] en px ; 4 pixels par unite, lumiere a gauche, moulures marquees"""
    y0,y1=L[0][0],L[-1][0];R=W/2 if W else max(r for _,r in L);h=int(round((y1-y0)*4));w=max(2,2*int(round(R*4)));ys=np.array([l[0] for l in L]);rs=np.array([l[1] for l in L]);yy=y1-(np.arange(h)+.5)/4;r=np.interp(yy,ys,rs);r=np.maximum(.25,np.round(r*4)/4)
    x=(np.arange(w)+.5)/4-w/8;u=x[None]/r[:,None];k=t+.9-1.7*(u+.25)**2-.9*u;d=np.r_[r[1:]-r[:-1],0][:,None];k=k+np.where(d>.01,1.1,0)+np.where(np.r_[0,r[:-1]-r[1:]][:,None]>.01,-1.0,0)*1.;g=np.random.default_rng(graine).random((h,w));k+=np.where(g>.9,.7,np.where(g<.1,-.7,0));im=rgba(mat[np.clip(np.round(k),0,6).astype(int)]);im[np.abs(u)>1]=0;return im
def croix(m,x,y,z,im,a0=pi/4,n=2):
    h,w=im.shape[0]/4,im.shape[1]/8
    for i in range(n): a=a0+pi*i/n;c,s=cos(a)*w,sin(a)*w;q(m,[(x-c,y,z-s),(x+c,y,z+s),(x+c,y+h,z+s),(x-c,y+h,z-s)],im,5)
def plan(m,x,y,z,im,a=0):
    h,w=im.shape[0]/4,im.shape[1]/8;c,s=cos(a)*w,sin(a)*w;q(m,[(x-c,y,z-s),(x+c,y,z+s),(x+c,y+h,z+s),(x-c,y+h,z-s)],im,5)
def disque(m,x,y,z,r,mat,t=3.6,creux=0):
    """plateau : une seule face, vue dessus et dessous"""
    n=max(4,int(round(r*8)));yy,xx=np.mgrid[:n,:n];u,v=(xx-(n-1)/2)/(n/2),(yy-(n-1)/2)/(n/2);o=np.maximum(np.maximum(np.abs(u),np.abs(v)),(np.abs(u)+np.abs(v))/1.36);k=t+np.where(o>1-2.6/n*1.3,1.,0)-.8*(u+v)*.6-np.where((o<.62)&(creux>0),.9,0);im=rgba(mat[np.clip(np.round(k),0,6).astype(int)]);im[o>1]=0;q(m,[(x-r,y,z+r),(x+r,y,z+r),(x+r,y,z-r),(x-r,y,z-r)],im,5)
def bougie(m,x,y,z,h,r=1.,n=0): df.cire(m,x,y,z,h,r,n)
def pans(m,x,z,L,n,mat,im,d=0,ph=.5):
    """tronc a n pans, une image pour toute la hauteur d'un pan ; L : deux (y, rayon)"""
    P=lambda i,y,r:(x+r*sin(2*pi*(i+ph)/n),y,z+r*cos(2*pi*(i+ph)/n));(y0,r0),(y1,r1)=L
    for i in range(n): q(m,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],im(i) if callable(im) else im,d)
def bandes(w,h,mat,B,t=3.):
    """pan de metal mouluree : B = [(hauteur 0-1, ton)]"""
    im=metal(w*4,h*4,mat,t);H_=im.shape[0];y=1-(np.arange(H_)+.5)/H_;k=np.interp(y,[b[0] for b in B],[b[1] for b in B]);g=np.random.default_rng(5).random(im.shape[:2]);s=np.round(k[:,None]+np.where(g>.9,.7,np.where(g<.1,-.7,0))+np.where(np.arange(im.shape[1])==0,.7,0)[None]).astype(int);return rgba(mat[np.clip(s,0,6)])
def lanterne(m,x,y,z,mat=FER,r0=2.,r1=2.9,h=6.4,culot=1):
    C=2**.5
    if culot: croix(m,x,y-3.4,z,silh([(0,.25),(.5,.6),(1,.3),(1.7,.8),(2.3,.4),(2.5,.5),(3.4,2.)],mat));y0=y
    q(m,[(x-r0-.4,y,z-r0-.4),(x+r0+.4,y,z-r0-.4),(x+r0+.4,y,z+r0+.4),(x-r0-.4,y,z+r0+.4)],metal((r0+.4)*8,(r0+.4)*8,mat,2.2),1)
    v=vitre((r0+r1)*4,h*4,mat);v=np.vstack([v,np.repeat(metal(v.shape[1],3,mat,3.4),1,0)]);pans(m,x,z,[(y,r0*C),(y+h+.7,r1*C)],4,mat,v,3)
    T=y+h+.7;t=bandes(2*(r1+.9),3,mat,[(0,4.6),(.12,2.2),(.2,3.8),(.45,3.),(.5,4.),(.95,2.4),(1,4)]);pans(m,x,z,[(T,(r1+.9)*C),(T+1.9,1.4*C)],4,mat,t,1)
    s=silh([(0,1.5),(.35,1.6),(.4,1.3),(1.3,1.3),(1.35,1.7),(1.7,1.7),(1.75,1.),(2.4,.7),(2.8,.35),(3.2,.7),(3.6,.6),(3.9,.25)],mat,3.4,graine=4);croix(m,x,T+1.8,z,s,0);return T+5.6
def chaine(m,y0,y1,x=0,z=0):
    n=max(2,int(round((y1-y0)*4)));im=sprite([['.aa.','a..b','a..b','.bb.','.ab.','.ab.','.ab.'][i%7] for i in range(n)],{'a':'525a63','b':'2c3138'});croix(m,x,y0,z,im)
def potence():
    m=M();t=lanterne(m,0,2,1.6,r0=1.8,r1=2.6,h=5.6);w,h=12,13
    im=fer_plat(w,h,[([(0,11.7),(12,12)],3.6),(courbe((0,.8),(4.6,1.2),(6.2,6.2),(9,8),(9.6,11.8)),2.8),(spirale(3.5,7.4,3.1,-pi*.62,1.35),2.4),(spirale(7.2,9.4,1.4,pi*.9,1.1,-1),1.8)],points=[(5.9,4.8,.6),(9.6,11.9,.8)]);q(m,[(0,2.6,-8),(0,2.6,4),(0,15.6,4),(0,15.6,-8)],im,5)
    q(m,[(-.6,14.65,4),(.6,14.65,4),(.6,14.65,-8),(-.6,14.65,-8)],metal(5,48,FER,3.8),5)
    for y,g in((12.6,3.4),(2.4,2.4)): q(m,[(-1.2,y,-7.9),(1.2,y,-7.9),(1.2,y+g,-7.9),(-1.2,y+g,-7.9)],metal(10,g*4,FER,3),5)
    return m
def suspendue(p):
    m=M()
    if p in('milieu','gauche'): chaine(m,0,16);return m
    t=lanterne(m,0,3.2,0,r0=2,r1=2.9,h=5.6);chaine(m,t-1,16);return m
def posee():
    m=M();lanterne(m,0,.75,0,culot=0,r0=2.2,r1=3.1,h=6.6);r=2.6
    for i in range(4): a=pi/2*i;c,s=cos(a),sin(a);q(m,[(-r*c+r*s,0,r*s+r*c),(r*c+r*s,0,-r*s+r*c),(r*c+r*s,.78,-r*s+r*c),(-r*c+r*s,.78,r*s+r*c)],metal(r*8,3,FER,3.2),0)
    plan(m,0,9.6,0,fer_plat(6.4,5.6,[(courbe((.6,0),(.2,6.8),(6.2,6.8),(5.8,0)),2.2)]),0);return m
def porte(m,x,y,z,h,n,mat=FER,pied=2.2,mur=0):
    """bougie, sa coupelle et son pied"""
    if pied: croix(m,x,y,z,silh([(0,.5),(pied*.4,.8),(pied*.5,1.3),(pied*.7,1.3),(pied*.75,.7),(pied,.9)],mat,graine=n))
    disque(m,x,y+pied,z,1.95,mat,3.8,1);bougie(m,x,y+pied+.02,z,h,1,n)
def au_mur(L):
    m=M()
    for i,(x,y,z,h) in enumerate(L):
        porte(m,x,y,z,h,i);b=z+8;q(m,[(x,y-.6,-8),(x,y-.6,z),(x,y+1.4,z),(x,y+1.4,-8)],fer_plat(b,2,[(courbe((0,1.5),(b*.5,.2),(b,1.)),2.8)]),5);q(m,[(x-1.1,y-1,-7.9),(x+1.1,y-1,-7.9),(x+1.1,y+2.2,-7.9),(x-1.1,y+2.2,-7.9)],metal(9,13,FER,3),5)
    return m
def bougeoir():
    m=M();croix(m,0,0,0,silh([(0,2.8),(.45,2.8),(.6,1.7),(1.4,.9),(2.2,.8),(2.7,1.6),(2.8,2.4),(3.2,3.8)],ARG,3.4));disque(m,0,.3,0,2.7,ARG,3);disque(m,0,3.2,0,3.9,ARG,3.8,1);bougie(m,0,3.22,0,6.2,1.05,1);plan(m,-5.6,.4,0,fer_plat(5,5,[(spirale(1.9,2.4,1.9,.2,1.15,1,.45),2.3),([(3.6,3.4),(5,3.6)],2.3)],ARG));return m
def chandelier():
    m=M();r=2.9
    for i in range(4): a=pi/2*i;c,s=cos(a),sin(a);q(m,[(-r*c+r*s,0,r*s+r*c),(r*c+r*s,0,-r*s+r*c),(r*c+r*s,.8,-r*s+r*c),(-r*c+r*s,.8,r*s+r*c)],metal(r*8,3,FER,3.2),0)
    q(m,[(-r,.8,r),(r,.8,r),(r,.8,-r),(-r,.8,-r)],metal(r*8,r*8,FER,3.8),0)
    croix(m,0,.8,0,silh([(0,2.),(.6,1.9),(.7,.9),(2.4,.7),(2.6,1.3),(3.4,1.3),(3.6,.7),(6.4,.7),(6.9,1.3),(7.4,1.3),(7.6,.9)],FER))
    plan(m,0,2.4,0,fer_plat(13,6,[(courbe((1.5,5.8),(1.3,.4),(5.4,1.2),(6.5,3.2)),2.8),(courbe((11.5,5.8),(11.7,.4),(7.6,1.2),(6.5,3.2)),2.8),(spirale(4.4,3.6,1.1,-pi*.8,1.1),1.6),(spirale(8.6,3.6,1.1,-pi*.2,1.1,-1),1.6)]))
    porte(m,0,8.4,0,5,0,pied=0);porte(m,-5,8.2,0,3.6,1,pied=0);porte(m,5,8.2,0,3.6,2,pied=0);return m
def lampe():
    m=M();disque(m,0,.45,0,2.9,LAI,3);croix(m,0,0,0,silh([(0,2.9),(.6,2.9),(.7,2.1),(1.4,1.7),(2,.6),(3.4,.6),(3.8,1.3),(4.6,1.8),(5.4,1.7),(6.4,.8),(6.6,1.),(7,.5),(13.6,.4),(14.4,.4),(14.5,.8),(15.1,.7),(15.8,.25)],LAI,3.2))
    f=df.pan(ABJ,LAI);im=f(0,5.9*2*sin(pi/8)*4,25);pans(m,0,0,[(8.2,5.9),(14,3.1)],8,LAI,im,5)
    k=np.full((22,22),5.6);q(m,[(-2.7,11,2.7),(2.7,11,2.7),(2.7,11,-2.7),(-2.7,11,-2.7)],rgba(FEU[k.astype(int)]),5);return m
def banquier():
    m=M();disque(m,0,.4,-.4,3.2,LAI,3);croix(m,0,0,-.4,silh([(0,3.2),(.6,3.2),(.7,2.2),(1.2,1.6),(1.7,.7),(4,.55),(4.1,1.),(5,1.),(5.1,.55),(10.6,.5)],LAI,3.2));P=[(3.7,8.4),(3,10.7),(0,11.9),(-3,10.7),(-3.7,8.4)];L=6;R0=np.random.default_rng(8)
    for i,((z0,y0),(z1,y1)) in enumerate(zip(P,P[1:])):
        w=L*8;h=int(round(hypot(z1-z0,y1-y0)*4));y,x=np.mgrid[:h,:w];k=np.array([3.2,4.2,3.4,2.2])[i]+np.where((np.abs(x-w*.24)<3)&(i<2),1.4,0)+np.where(R0.random((h,w))>.94,.7,0)
        if i in(0,3): k=np.where(y>=h-3,5.4,k)
        im=rgba(VER[np.clip(np.round(k),0,6).astype(int)]);im[:,[0,-1],:3]=LAI[4]
        if i in(0,3): im[-1,:,:3]=LAI[5]
        q(m,[(-L,y0,z0),(L,y0,z0),(L,y1,z1),(-L,y1,z1)],im,5 if i in(0,3) else 1)
    pt=np.array(P)
    for s in(-1,1):
        w,h=30,14;y,x=np.mgrid[:h,:w];zz=(x+.5)/4-3.75;yy=8.4+(h-y-.5)/4;top=np.interp(zz,pt[::-1,0],pt[::-1,1]);im=rgba(VER[np.clip(np.round(3.2-(yy-8.4)*.3-(s<0)*.6),0,6).astype(int)]);im[(yy>top-.35)|(yy<8.7),:3]=LAI[4];im[yy>top]=0;im[np.abs(zz)>3.72]=0;q(m,[(s*L,8.4,-3.75),(s*L,8.4,3.75),(s*L,11.9,3.75),(s*L,11.9,-3.75)],im,5)
    y,x=np.mgrid[:28,:48];k=6.2-np.hypot((x-23.5)/24,(y-13.5)/14)*2.4;q(m,[(-L,9.1,3.3),(L,9.1,3.3),(L,9.1,-3.3),(-L,9.1,-3.3)],rgba(FEU[np.clip(np.round(k),0,6).astype(int)]),5);return m
FR=1.15
def fut(m,y0,y1):
    n=6;w=2*FR*sin(pi/n)*4
    pans(m,0,0,[(y0,FR),(y1,FR)],n,CUI,lambda i:rgba(CUI[np.clip(np.round(metal_ton(w,(y1-y0)*4,2.8+1.*cos(2*pi*(i+1)/n+.7),i)),0,6).astype(int)]))
def metal_ton(w,h,t,g):
    w,h=max(1,int(round(w))),max(1,int(round(h)));k=np.full((h,w),float(t));k[:,0]+=.8;k[:,-1]-=.7;r=np.random.default_rng(g).random((h,w));return k+np.where(r>.9,.8,np.where(r<.1,-.8,0))
def reverbere(p):
    m=M();n=6
    if p in('seul','droite'):
        b=0 if p=='droite' else 0;H_=11 if p=='droite' else 2.6
        if p=='droite':
            pans(m,0,0,[(0,4.7),(3.4,4.3)],n,CUI,bandes(4.6,3.4,CUI,[(0,2),(.08,4),(.5,3),(.55,4.4),(.62,2),(.7,3.4),(1,4.6)]));pans(m,0,0,[(3.4,3.5),(9.4,2.2)],n,CUI,bandes(3,6,CUI,[(0,2),(.12,3.2),(.8,3),(.86,4.8),(.92,2),(1,4.4)]));disque(m,0,3.4,0,3.9,CUI,3.6);croix(m,0,9.4,0,silh([(0,2.4),(.3,2.8),(1,2.8),(1.2,1.9),(1.6,1.9),(1.8,1.2)],CUI,3.4));fut(m,9.4,16)
        else: pans(m,0,0,[(0,3.4),(2,2.)],n,CUI,bandes(3.2,2.2,CUI,[(0,2),(.1,4.4),(.5,3),(.6,4.4),(1,3)]))
    if p=='milieu': fut(m,0,16);return m
    if p in('seul','gauche'):
        croix(m,0,0,0,silh([(0,1.15),(.4,1.15),(.5,1.8),(1.1,1.9),(1.2,1.2),(1.9,1.3),(2.1,2.1),(2.8,2.4)],CUI,3.2));disque(m,0,2.75,0,2.5,CUI,2.6);Y=2.75;g=vitre(3.1*4,8*4,CUI,0);g=np.vstack([metal(g.shape[1],2,CUI,3),g]);pans(m,0,0,[(Y,2.4),(Y+8,3.8)],n,CUI,g,3);T=Y+7.9
        pans(m,0,0,[(T,4.9),(T+1.6,3.5)],n,CUI,bandes(4.6,2.2,CUI,[(0,4.8),(.14,2),(.25,4),(.8,3),(1,4.4)]),1);pans(m,0,0,[(T+1.6,3.),(T+3.4,1.3)],n,CUI,bandes(3,2.4,CUI,[(0,2),(.15,3.8),(.8,3),(1,4.6)]),1);disque(m,0,T+1.55,0,3.2,CUI,3.);croix(m,0,T+3.3,0,silh([(0,1.4),(.3,1.4),(.9,.6),(1.2,.5),(1.7,1.),(2.2,.8),(2.8,.25)],CUI,3.6))
    return m
def lustre(p):
    m=M()
    if p in('milieu','gauche'): chaine(m,0,16);return m
    R,n,y=11.,8,.6
    for i in range(n):
        a,b=[2*pi*(i+j)/n for j in(0,1)];p_=lambda t,r,Y:(r*sin(t),Y,r*cos(t));im=metal(2*R*sin(pi/n)*4,8,FER,3.2);im[3,3::8,:3]=FER[6];im[4,3::8,:3]=FER[1];q(m,[p_(a,R,y),p_(b,R,y),p_(b,R,y+2),p_(a,R,y+2)],im,1);x,_,z=p_(a,R,0);disque(m,x,y+2,z,1.95,FER,3.8,1);bougie(m,x,y+2.02,z,[4.6,3.8,5.2][i%3],1,i)
    A=13.4;W,H_=int(R*8),int((A+.6+1.6)*4)
    for k in range(2):
        l=[([(0,2),(R*2,2)],3),(spirale(5.2,4.2,1.9,-pi/2,1.2),2),(spirale(R*2-5.2,4.2,1.9,-pi/2,1.2,-1),2)];im=fer_plat(R*2,H_/4,l);c=silh([(0,.25),(.5,.9),(1.2,1.4),(2.4,1.2),(3,.6),(H_/4-1.6,.5),(H_/4-1.5,1.2),(H_/4-.6,1.2),(H_/4,.4)],FER,graine=k);x0=W//2-c.shape[1]//2;s=im[-c.shape[0]:,x0:x0+c.shape[1]];s[c[...,3]>0]=c[c[...,3]>0]
        for i in range(H_):                                    # deux chainettes tendues de l'anneau au moyeu
            f=(i-5)/(H_-14)
            if not 0<=f<=1: continue
            for s_ in(-1,1):
                xx=int(W/2+s_*(1.5+f*(W/2-4)));e=FER[4] if i%4<3 else FER[2]
                for d in(0,1):
                    if (i%4!=3 or d==0) and 0<=xx+d<W and im[i,xx+d,3]==0: im[i,xx+d]=(*e,255)
        plan(m,0,y-1.6,0,im,pi/4+pi/2*k)
    chaine(m,y-1.6+H_/4-.3,16);return m
def candelabre(p):
    m=M();pied=lambda h:(lambda im:im)(None)
    def fus(H_,bas,nœud=1):
        """pieds et fut sur une meme image"""
        W=12;L=[(courbe((1,.6),(1.2,4.6),(5,2.2),(6,5.6)),3.2),(courbe((11,.6),(10.8,4.6),(7,2.2),(6,5.6)),3.2)] if bas else [];im=fer_plat(W,H_,L,points=[(1.1,.8,.75),(10.9,.8,.75)] if bas else []);y0=4.4 if bas else 0;prof=[(y0,.8),(H_/2-.6,.75),(H_/2-.5,1.3),(H_/2+.5,1.3),(H_/2+.6,.75),(H_,.8)] if H_>9 else [(y0,.8),(H_,.8)];c=silh(prof,FER);x0=im.shape[1]//2-c.shape[1]//2;s=im[:c.shape[0],x0:x0+c.shape[1]];s[c[...,3]>0]=c[c[...,3]>0]
        for a in(pi/4,-pi/4): plan(m,0,0,0,im,a)
    if p in('droite','milieu'): fus(16,p=='droite');return m
    if p=='seul': fus(6,1)
    croix(m,0,0 if p=='gauche' else 5,0,silh([(0,.8),(3,.75),(3.1,1.4),(4.2,1.4),(4.3,.75),(9,.8),(9.4,1.4),(9.9,1.4),(10,.9)] if p=='gauche' else [(0,.8),(3.6,.8),(4,1.4),(4.9,1.4),(5,.9)],FER));B=10 if p=='gauche' else 10
    im=fer_plat(14,7,[(courbe((1.4,6.8),(1,.6),(5.6,.4),(7,3)),2.8),(courbe((12.6,6.8),(13,.6),(8.4,.4),(7,3)),2.8),(spirale(4.6,3.9,1.3,-pi*.7,1.2),1.8),(spirale(9.4,3.9,1.3,-pi*.3,1.2,-1),1.8)]);porte(m,0,B,0,4.6,0,pied=0)
    for j,(a,dy) in enumerate(((0,0),(pi/2,-1.6))):
        plan(m,0,B-7.6+dy,0,im,a)
        for i,k in enumerate((-1,1)): porte(m,k*cos(a)*5.6,B-.8+dy,k*sin(a)*5.6,3.4+.6*i,n=i+2*j+1,pied=0)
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
