"""Lumieres soignees, cuites (cuire.py) : pied et bras sculptes puis ramenes en plans croises, abat-jour a pans."""
import numpy as np
from math import *
from mb import M
from cuire import *
RNG=np.random.default_rng(6)
def godrons(n,p,y0,y1): return lambda a,y:p*np.abs(np.cos(a*n/2))*np.clip((y-y0)/.12,0,1)*np.clip((y1-y)/.12,0,1)
def perles(s,y,r,n,b,mat,c=(0,0,0)):
    for i in range(n): a=2*pi*(i+.5)/n;s.boule((c[0]+r*sin(a),c[1]+y,c[2]+r*cos(a)),b,mat)
def bougie(s,c,h,r=.72,g=0):
    """cire coulee, meche, flamme"""
    q=np.random.default_rng(g);A=[(q.uniform(0,2*pi),q.uniform(.25,.75),q.uniform(.1,.2)) for _ in range(5)]
    def orn(a,y):
        e=0*a
        for b,l,w in A: d=np.abs((a-b+pi)%(2*pi)-pi);e=np.maximum(e,.24*np.exp(-(d/.32)**2)*(y>h*(1-l))*np.clip((y-h*(1-l))*4+.3,0,1))
        return e
    s.tour([(0,r),(h*.5,r*.96),(h-.25,r),(h,r*.86),(h-.12,r*.5),(h-.2,.05)],'cire',c,orn,lambda a,y:-4.2+6.4*(y/h)**1.3);s.tube([(c[0],c[1]+h-.2,c[2]),(c[0]+.05,c[1]+h+.35,c[2])],.09,'meche')
    F=[(0,.12),(.35,.52),(.8,.66),(1.4,.5),(2.1,.24),(2.75,.03)];s.tour(F,'flamme',(c[0]+.05,c[1]+h+.18,c[2]),None,lambda a,y:4.6-3.2*(y/2.75)**.9-3.4*np.exp(-((y-.12)/.2)**2))
def bobeche(s,c,r=1.55,mat='or'):
    s.tour([(-1.1,.3),(-.8,.62),(-.45,.5),(-.15,.75),(0,r*.8),(.25,r),(.42,r*1.02),(.36,r*.86),(.2,r*.5)],mat,c,lambda a,y:.1*np.cos(a*8)*(y>.05));s.tour([(.15,.8),(.5,.72),(.95,.88),(1.05,.94)],mat,c)
def pied_rond(s,r,mat='or',n=12,h=1.9):
    """tige basse, posee sur le socle"""
    s.tour([(h*.78,r*.42),(h,r*.24)],mat)
def socle(m,r,mat='or',n=12,h=1.9,c=(0,0,0)):
    """socle a huit pans : gradins, godrons et perles"""
    pans(m,[(0,r),(.42,r*1.01),(.62,r*.9),(.95,r*.86),(h*.72,r*.5),(h,r*.26)],mat,8,c,lambda a,y:godrons(n,.2,.9,h*.95)(a,y)+.12*np.abs(np.cos(a*n))*np.exp(-((y-.8)/.12)**2),bas=1)
def chandelle():
    m=M();pans(m,[(0,2.2),(.25,2.5),(.75,3.35)],'or',8,orn=lambda a,y:.09*np.cos(a*16)*(y>.35),bas=1);pans(m,[(.75,3.35),(.45,2.6),(.38,.2)],'or',8,t=.8,lisse=0);s=Scene();s.tour([(.3,1.25),(.6,1.1),(.95,.55),(1.4,.45),(1.75,.8),(2.0,.5),(2.6,.62),(3.2,.95),(3.6,.9)],'or',orn=godrons(8,.1,.35,.9));bobeche(s,(0,3.7,0),1.5);bougie(s,(0,4.3,0),3.6,.74,3)
    a=Scene();a.plus(s);t=np.linspace(-2.5,2.5,30);a.tube([(3.0+1.25+1.25*cos(q),1.25+1.1*sin(q),0) for q in t],lambda w:.2+.09*np.sin(w*pi),'or');a.feuille((3.4,2.1,0),(1,.55,0),1.3,.8,'or',arc=-.4);croise(m,a,6,0,12.5,pi/4,s);return m
def chandelier_cinq():
    m=M();pl=[]
    for k in range(2):
        s=Scene();pied_rond(s,3.3,'fer',10,2.1);s.tour([(2.,.75),(2.35,1.15),(2.7,.6),(3.4,.5),(4.1,.95),(4.7,1.25),(5.3,.8),(5.7,.45),(7.2,.42),(7.6,.95),(7.95,.55),(8.6,.6)],'fer',orn=godrons(8,.12,3.9,5.3));bobeche(s,(0,9.1,0),1.55,'fer');bougie(s,(0,9.7,0),3.3,.74,k)
        for g in(-1,1):
            A=[(0,4.6,0),(g*1.1,3.7,0),(g*2.6,3.1,0),(g*4.2,3.3,0),(g*5.2,4.4,0),(g*5.2,5.9,0)];s.tube(A,lambda w:.3-.08*w,'fer');v=[(g*(2.35+1.15*(1-q*.62)*cos(-1.9+q*7.2)),4.75+1.15*(1-q*.62)*sin(-1.9+q*7.2),0) for q in np.linspace(0,1,40)];s.tube([(g*1.75,3.45,0)]+v,lambda w:.2-.1*w,'fer');s.boule(v[-1],.24,'or')
            s.feuille((g*2.4,3.05,.2),(g*1.,-.15,0),1.9,1.1,'fer',arc=-.5,t=.8);s.feuille((g*4.6,3.75,.2),(g*.55,1,0),1.7,1.,'fer',arc=.6,t=.8);v=[(g*(4.15+.62*(1-q*.6)*cos(1.2-q*6.5)),5.+.62*(1-q*.6)*sin(1.2-q*6.5),0) for q in np.linspace(0,1,30)];s.tube([(g*5.0,4.3,0)]+v,.12,'fer');bobeche(s,(g*5.2,6.9,0),1.5,'fer');bougie(s,(g*5.2,7.5,0),[2.7,3.2,2.3,2.9][k*2+(g>0)],.7,5+k*2+g)
        perles(s,4.7,1.38,8,.13,'or');pl.append(s)
    socle(m,3.3,'fer',10,2.1);croise(m,pl[0],7.4,0,16.4,pi/4,pl[1]);return m
def pied_balustre(s,mat='or'):
    pied_rond(s,3.2,mat,14,2.);s.tour([(1.95,.8),(2.2,1.15),(2.5,.7),(3.,.62),(3.7,1.35),(4.6,1.85),(5.4,1.5),(6.,.8),(6.3,.55),(6.55,.95),(6.85,.55),(8.4,.36)],mat,orn=godrons(10,.16,3.5,5.6));perles(s,6.0,.86,10,.1,mat)
    for i in range(5): a=2*pi*i/5+.3;s.feuille((1.1*sin(a),3.1,1.1*cos(a)),(sin(a)*.32,1,cos(a)*.32),1.9,1.25,mat,face=(sin(a),0,cos(a)),arc=.35,t=.9)
def lampe_plissee():
    """pied de laiton a feuilles ; soie plissee, galons d'or, franges"""
    m=M();socle(m,3.2,'or',14,2.);s=Scene();pied_balustre(s);croise(m,s,4.2,0,8.6);L=[(6.9,5.3),(7.4,5.05),(9.4,3.85),(11.3,3.05),(12.7,2.75)];n=8;hx=lambda a:np.maximum(0,np.cos((a%(2*pi/n))*n-pi))
    def mat(a,y,s_): return np.where(y<7.28,ID['or'],np.where(y>12.42,ID['or'],ID['soie']))
    def t(a,y,s_):
        p=np.sin(a*36);j=(y-9.2)/3.6;f=np.exp(-((((a*2)%(2*pi)-pi)/1.5)**2+((y-9.3)/1.5)**2)*3.2);return np.where((y<7.28)|(y>12.42),-.5+1.8*np.cos(a*36),1.9*p+1.7*np.exp(-(j/.62)**2)-3.2*np.clip((y-10.8)/1.9,0,1)-1.6*np.clip((7.9-y)/.6,0,1)-1.4*f*(p>-.2))
    pans(m,L,mat,n,orn=lambda a,y:.05*np.sin(a*36),t=t,double=1,lum=1)
    pans(m,[(5.75,5.42),(6.95,5.32)],lambda a,y,s_:np.where(y>6.7,ID['or'],ID['soie']),n,t=lambda a,y,s_:-1.6+2.2*np.cos(a*48)-1.6*(6.7-y),double=1,lum=1,decoupe=lambda a,s_:(s_>.72)|((np.cos(a*48)>-.35)&(s_>.12+.34*np.abs(np.sin(a*4)))))
    pans(m,[(12.7,2.75),(12.75,.5),(13.2,.35),(13.5,.75),(13.9,.8),(14.3,.3),(14.7,.1)],'or',8,orn=godrons(8,.08,13.2,14.2));return m
def lampe_vitrail():
    """pied de bronze en tronc noueux ; coupole au plomb : coquelicots sur fond ambre, bord irregulier"""
    m=M();rac=lambda a,y:.3*np.maximum(0,np.cos(a*5+y*.55))*np.clip(1.5-y*.28,.12,1);pans(m,[(0,3.2),(.3,3.15),(.75,2.3),(1.6,1.2),(2.6,.72)],'fonte',8,orn=rac,t=lambda a,y,s_:1.1*np.cos(a*10+y*2),bas=1);s=Scene();s.tour([(2.2,.8),(3.2,.62),(5.,.52),(6.8,.62),(8.6,.5)],'fonte',orn=lambda a,y:.28*np.maximum(0,np.cos(a*5+y*.55))*np.clip(1.5-y*.28,.12,1),t=lambda a,y:1.1*np.cos(a*10+y*2))
    for i in range(3): a=2.1*i;s.feuille((.55*sin(a),2.6+1.4*i,.55*cos(a)),(sin(a),.7,cos(a)),1.7,1.1,'fonte',face=(sin(a),.3,cos(a)),t=1.6)
    croise(m,s,4,0,8.7);n=10;L=[(6.3,5.75),(7.1,5.8),(8.6,5.35),(10.1,4.3),(11.4,2.75),(12.2,1.25)];rf=profil(L);q=np.random.default_rng(11)
    # plan de la coupole deroulee : x = arc au rayon moyen, y = longueur du profil
    tot=2*pi*4.6;lg=8.2;C=[]
    for y,nb,ma in((.5,24,'vr_vert'),(1.5,22,None),(2.6,20,None),(3.7,18,'vr_or'),(4.7,16,'vr_or'),(5.7,14,'vr_lait'),(6.6,12,'vr_or'),(7.5,10,'vr_lait')):
        for i in range(nb): C.append((((i+.5*(int(y*2)%2)+q.uniform(-.18,.18))/nb*tot)%tot,y+q.uniform(-.16,.16),ma or q.choice(['vr_vert','vr_or','vr_vert']),q.uniform(-1.6,1.6)))
    F=[((i+.5)/6*tot,2.35+(.9 if i%2 else 0)) for i in range(6)];C=[c for c in C if all(hypot(min(abs(c[0]-x),tot-abs(c[0]-x)),c[1]-y)>1.75 for x,y in F)]
    for x,y in F:
        C.append((x,y,'plomb',2.))
        for j in range(5): an=2*pi*j/5+.4*x;C.append(((x+1.12*cos(an))%tot,y+1.05*sin(an),'vr_rouge',q.uniform(-.8,1.8)))
    CX,CY=np.array([c[0] for c in C]),np.array([c[1] for c in C]);CM=np.array([ID[c[2]] for c in C]);CT=np.array([c[3] for c in C])
    def carte(a,s_):
        x=(a%(2*pi))/(2*pi)*tot;y=s_*lg;ech=np.interp(s_,rf.d,[l[1]/4.6 for l in L]);d=np.stack([np.hypot(np.minimum(np.abs(x-cx),tot-np.abs(x-cx))*np.maximum(ech,.45),y-cy) for cx,cy in zip(CX,CY)]);o=np.argsort(d,0);d1=np.take_along_axis(d,o[:1],0)[0];d2=np.take_along_axis(d,o[1:2],0)[0];return o[0],d2-d1,d1
    def mat(a,y,s_): g,b,_=carte(a,s_);return np.where((b<.2)|(s_>.965),ID['plomb'],CM[g])
    def t(a,y,s_): g,b,d=carte(a,s_);return np.where(b<.2,1.,CT[g]+1.4*np.exp(-(d/.5)**2)-1.1*(b<.42)+.9*np.sin(a*31+s_*47)+1.6*np.exp(-((y-8.6)/1.6)**2)-2.4*np.clip((y-10.4)/1.8,0,1))
    fe=lambda a:.018+.055*np.abs(np.sin(a*4.5+.6))+.03*np.abs(np.sin(a*11));pans(m,L,mat,n,t=t,double=1,lum=1,decoupe=lambda a,s_:s_>fe(a));pans(m,[(12.1,1.35),(12.45,1.3),(12.7,.7),(13.,.45),(13.35,.7),(13.7,.35),(14.1,.08)],'fonte',8,t=1.);return m
def lampe_bureau():
    """lampe de notaire : socle a gradins, tige a vis, reflecteur de verre vert double de blanc"""
    m=M();Z=-1.4;pans(m,[(0,3.35),(.35,3.4),(.6,3.),(.95,2.9),(1.15,2.2),(1.7,1.),(2.2,.6)],'or',8,(0,0,Z),godrons(12,.12,1.1,1.8),bas=1);pans(m,[(2.2,.55),(2.5,.95),(2.85,.5),(5.6,.4),(5.9,.8),(6.3,.85),(6.6,.42),(8.,.36)],'or',6,(0,0,Z),lambda a,y:.05*np.cos(a*3+y*14)*(y>2.9)*(y<5.5));s=Scene()
    for g in(-1,1): s.tube([(0,6.4,0),(g*2.2,6.5,0),(g*4.6,7.2,0),(g*5.6,8.9,0)],lambda w:.26-.06*w,'or');s.feuille((g*1.5,6.5,.1),(g,.12,0),1.7,.9,'or',arc=.4);s.boule((g*5.55,9.1,0),.42,'or')
    im,x,y,w,h=rogner(s.vue(-7,7,5,11.5),-7,5);plaque(m,im,(x,y,Z+.1),(w,0,0),(0,h,0));N=6;Lg=5.3;Rz=3.5;hy=2.9;y0=8.5;zc=.1;P=[(zc+Rz*cos(pi*i/N),y0+hy*sin(pi*i/N)**.85) for i in range(N+1)]
    for i,((z0,ya),(z1,yb)) in enumerate(zip(P,P[1:])):
        l=hypot(z1-z0,yb-ya);W,H=int(2*Lg*K),max(2,int(round(l*K)));yy,xx=np.mgrid[:H,:W];v=(i+1-(yy+.5)/H)/N;u=(xx+.5)/W;an=pi*v;nrm=np.stack([0*u,np.sin(an),np.cos(an)],-1);V=np.array([0,.35,.94]) if i<4 else np.array([0,.6,-.8]);k=ton(nrm,V,np.full((H,W),ID['absinthe']),-1.6-1.6*(np.abs(u-.5)>.44)+1.3*np.exp(-((u-.22)/.05)**2)*(v<.6)+.7*np.exp(-((u-.31)/.02)**2)*(v<.6));mm=np.full((H,W),ID['absinthe']);b=(xx<2)|(xx>=W-2);
        if i==0: b|=yy>=H-2
        if i==N-1: b|=yy<2
        mm[b]=ID['or'];k[b]=6.6-1.6*((xx==1)|(xx==W-1))[b];im=finir(k,mm,np.ones((H,W),bool));plaque(m,im,(-Lg,ya,z0),(2*Lg,0,0),(0,yb-ya,z1-z0),0);kk=9.4+1.6*np.sin(an)-3.2*np.abs(u-.5)**1.5;im2=finir(kk,np.full((H,W),ID['vr_lait']),np.ones((H,W),bool));f=m.f[-1][0];m.f.append((f[[1,0,3,2]]+np.array([0,-.05,0]),im2,np.array([(0,1),(1,1),(1,0),(0,0)],float),3))
    for g in(-1,1):
        w,h=int(2*Rz*K),int(hy*K)+1;yy,xx=np.mgrid[:h,:w];zz=(xx+.5)/K-Rz;yv=(h-yy-.5)/K;q=(np.abs(zz)/Rz)**2+(yv/hy)**2.35;k=4.2-1.8*q+.8*g;mm=np.where(q>.72,ID['or'],ID['absinthe']);k=np.where(q>.72,7.4-2.4*(q>.9),k);im=finir(k,mm,q<1.04);im=im if g<0 else im[:,::-1];plaque(m,im,(g*Lg,y0,zc-Rz) if g<0 else (g*Lg,y0,zc+Rz),(0,0,2*Rz) if g<0 else (0,0,-2*Rz),(0,h/K,0),1)
    return m
if __name__=='__main__':
    import oeil,sys,time;U=lambda m:[(v/16,im,uv,1 if d in(1,5) else 0,d in(0,1)) for v,im,uv,d in m.f];L=[]
    for f in(chandelle,chandelier_cinq,lampe_plissee,lampe_vitrail,lampe_bureau):
        t=time.time();Q=U(f());o=oeil.Oeil(Q);print(f.__name__,len(Q),round(time.time()-t,1))
        for e in((.6,.35,1.8),(-.9,1.1,1.3),(1.1,-.5,1.4)): L.append((f'{f.__name__} {len(Q)}',o,o.c+np.array(e)*o.R,o.c,56))
    oeil.planche(L,520,6 if len(L)%6==0 else 5).save('/tmp/lu.png')
