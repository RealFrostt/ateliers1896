"""Quatrieme planche. Plantes : la main du bouquet (grandes feuilles a deux tons, fleurs en boules). Lampes : petits volumes simples. Papiers : flous et varies."""
from dd import *
import mj
for n,s in dict(celadon='17261f 28403a 3f5f55 5d8174 7ea292 a6c2b0 d3e2d2',corail='3a1512 5e241d 87392d ad5744 cc7b61 e2a285 f4d0b8',azur='1a2140 2b3764 435489 6478ab 8a9dc6 b1c0da dce4ee',cire='7a6440 a48b60 c7b286 dfd0a8 eee4c6 f7f1dc fdfbf0').items(): pd.NOMS.append(n);pd.R7=np.vstack([pd.R7,[pd.h(s)]])
mj.R13=np.array([tons(n) for n in pd.NOMS])
F_=lambda o,x,y,l,a,T,m='feuille',w=.2:o.feuille(x,y,l,a,m,w,T)
def touffe(o,r,n,rx,ry,y0,l=(4.5,7),T=(.26,.50),m='feuille',w=.2,bas=.05):
    L=[]
    for i in range(n): a=r.uniform(bas,pi-bas);d=r.uniform(.15,1)**.7;L.append((d*rx*cos(a),y0+d*ry*sin(a),a,r.uniform(*l)))
    for i,(x,y,a,q) in enumerate(sorted(L,key=lambda q:-q[1]*.6+r.uniform(-3,3))): F_(o,x,y,q,a+r.uniform(-.5,.5),T[0]+(T[1]-T[0])*(.55*i/n+.45*(y-y0)/ry),m,w)
def boulede(o,r,x,y,R,m,T=.5):
    """tete ronde faite de petites fleurs"""
    o.boule(x,y,R,m,0,T-.14,bord=.8,ombre=.18)
    for i in range(int(R*R*2.3)):
        a=r.uniform(0,2*pi);d=R*.93*sqrt(r.uniform(0,1));u,v=x+d*cos(a),y+d*sin(a);t=T+.10-.20*np.hypot((u-x)/R+.35,(v-y)/R-.4)+r.uniform(-.05,.05);o.boule(u,v,1.15,m,0,t,bord=.35,ombre=.09);o.boule(u,v,.35,'parch',0,.8,bord=0,ombre=0) if i%3==0 else None
def tige(o,*p,T=.34,e=.7): o.trait(list(p),e,'feuille',T,bord=0,ombre=.08)
def hortensia():
    o=lisse(O(42,34));r=np.random.default_rng(3);touffe(o,r,30,14,17,1,(6,9),(.24,.46),w=.27)
    for x,y,R,m in((-10,17,5.2,'azur'),(10.5,16,5.2,'rose'),(-3.4,24.5,5.4,'rose'),(6.6,24.6,4.6,'azur'),(.6,14.6,5.8,'azur')): boulede(o,r,x,y,R,m)
    [F_(o,x,y,6.5,a,.46,w=.27) for x,y,a in((-13,10,2.8),(13,9,.3),(-6,8,2.3),(6,7.6,.9))];return o
def rosier():
    o=lisse(O(38,44));r=np.random.default_rng(8)
    for x in(-9,0,8): tige(o,(0,0),(x*.5,12),(x,26),T=.30,e=1)
    touffe(o,r,38,13,31,4,(4.5,6.6),(.24,.48))
    for f in((-9.5,20,4,'corail',0),(9,18,4.2,'corail',1),(-3.6,30,4.3,'corail',2),(6.4,31,3.5,'corail',.5),(.6,21.5,4.6,'corail',1.4),(13,27,2.7,'corail',2),(-12.6,28,2.6,'corail',1),(0,37.6,2.8,'corail',.2)): rose(o,*f)
    return o
def geranium():
    o=lisse(O(42,34));r=np.random.default_rng(5)
    for i in range(26):
        a=r.uniform(.1,pi-.1);d=r.uniform(3,13);x,y=d*1.15*cos(a),3+d*.95*sin(a);R=r.uniform(3,4.2);T=.28+.012*y;o.boule(x,y,R,'feuille',0,T+.06,bord=.7,ombre=.15);o.t[np.abs(np.hypot(o.x-x,(o.y-y))-R*.58)<.36]-=.07
    for x,y,R in((-10,21,4),(1,26,4.6),(11,20,4),(-3,17,3.4),(7,14.6,3)): tige(o,(x*.3,6),(x*.8,y-4),(x,y),T=.44);boulede(o,r,x,y,R,'rouge',.54)
    return o
def tulipes():
    o=lisse(O(36,42));r=np.random.default_rng(2)
    for i in range(15): u=(i-7)/7;l=r.uniform(17,24);limbe(o,lambda s:(u*13*s**1.3+u*2,l*s*(1-.22*abs(u)*s)),lambda s:1.9*sin(pi*min(1,s*.9+.1))**.6,'feuille',.28+.013*((i*4)%15),nerv=-.07,lum=.12)
    for x,y,m in((-11,27,'rose'),(-5,33,'lin'),(1,28.6,'rose'),(6.6,35,'rose'),(12,28,'lin'),(-1.6,38,'rose')):
        tige(o,(x*.25,2),(x*.7,y*.6),(x,y-3),T=.42,e=.9)
        for e,c in((-1,0),(1,0),(0,1)): o.poly([(x+e*1.5+q*(2.1 if c else 1.7),y-3.6+v) for q,v in((-.55,0),(-1,2.6),(-.7,5.2),(0,6.8 if c else 6),(.7,5.2),(1,2.6),(.55,0))],.50+.12*c-.05*e+.02*(o.y-y),m,bord=.8,ombre=.14)
    return o
def fougere3():
    o=lisse(O(54,42));L=[(u,i) for i,u in enumerate(np.linspace(-1,1,13))]
    for j,(u,i) in enumerate(sorted(L,key=lambda q:(q[1]*5)%13)):
        X=24*u;H_=(33-12*abs(u)**1.4)*(1+.10*sin(i*2.6));p=lambda s:(X*s**1.2,1+H_*sin(min(1,s*.92)*pi*.62)-abs(u)*8*s**2.6);T=.25+.018*j;tige(o,*[p(s) for s in np.linspace(0,1,12)],T=T)
        for s in np.linspace(.16,.97,10):
            (x,y),(x2,y2)=p(s),p(s+.02);d=atan2(y2-y,x2-x);l=2.4+5.2*(1-s)**.7*min(1,s*3)
            for e in(-1,1): F_(o,x,y,l,d+e*(1.0-.25*s),T+.05*s+(.03 if (e>0)==(u<0) else 0),w=.23)
    return o
def lierre3():
    o=lisse(O(56,56));Y=36;r=np.random.default_rng(4)
    def f(x,y,l,a,T): [F_(o,x,y,l*k,a+d,T,w=.30) for d,k in((1.05,.8),(-1.05,.8),(0,1.1))]
    for j in range(8):
        e=1 if j%2 else -1;X=r.uniform(12,24)*e;b=r.uniform(14,33);p=lambda s:(X*(1-(1-min(1,s*1.5))**2)+1.6*sin(s*6+j),Y+4*sin(min(1,s*2.4)*pi)-b*max(0,s-.3)/.7);tige(o,*[p(s) for s in np.linspace(0,1,16)],T=.30)
        for q,s in enumerate(np.linspace(.12,1,9)): x,y=p(s);f(x,y,4.6-1.1*s,-pi/2+(.7 if q%2 else -.7),.27+.022*j+.05*(1-s))
    for i in range(17): a=r.uniform(.1,pi-.1);d=r.uniform(1,10);f(d*1.1*cos(a),Y+d*.7*sin(a),r.uniform(4.4,5.6),a,.32+.010*i)
    return o
def feuillage():
    o=lisse(O(44,52));r=np.random.default_rng(7)
    for x in(-6,0,7): tige(o,(0,0),(x*.5,16),(x,34),T=.28,e=1.2)
    L=[(x*(y/34)+0,y,e) for x in(-6,0,7) for y in range(9,42,5) for e in(-1,1)]
    for i,k in enumerate(r.permutation(len(L))): x,y,e=L[k];F_(o,x,y,r.uniform(10,14),(.55+r.uniform(-.35,.35) if e>0 else pi-.55+r.uniform(-.35,.35)),.25+.22*i/len(L)+.03*(y/40),w=.25)
    for a in(1.1,1.6,2.1): F_(o,0,38,11,a,.48,w=.24)
    return o
def lavande3():
    o=lisse(O(38,42));r=np.random.default_rng(6);touffe(o,r,34,12,13,0,(5,8),(.30,.48),'sauge',.13)
    for i,j in enumerate(r.permutation(17)):
        u=(j-8)/8;l=r.uniform(28,38)-6*abs(u);a=pi/2-u*.58;p=lambda s:(l*s*cos(a),l*s*sin(a));o.trait([p(.2),p(.9)],.6,'sauge',.44,bord=0,ombre=.06)
        for q,s in enumerate(np.linspace(.60,1,8)): x,y=p(s);k=1.55*(1.1-.55*abs(s-.74)/.26);[o.boule(x+e*k*.6,y+.4*e,k*.72,'lavande',0,.46+.008*i+.015*q-.06*(e>0),ombre=.10,bord=.4) for e in(-1,1)]
    return o
# ------------------------------------------------ pots : la main du vase
def pot_(prof,mat,orne=None,lustre=.22,t=.62):
    h=prof[-1][0];r=max(p[1] for p in prof);o=lisse(O(ceil(r)*2+4,ceil(h)+2));M_,n=o.tour(0,prof,mat,lustre,t,grain=.008);w=np.arcsin(np.clip(n,-.98,.98))
    if orne: orne(o,M_,w,o.y,o.t.copy())
    q=prof[-1][1];o.pose((np.abs(o.x)<q-.8)&(o.y>h-.8)&(o.y<h+.3),.28,'bois',bord=0,ombre=0,grain=.03);return o
def L_(o,K,t,m,dt=-.1): o.pose(K,t+dt,m,bord=0,ombre=0,grain=0)
def pot_bleu():
    def f(o,M_,w,v,t):
        s=(w/1.05+.5)%1-.5;q=np.hypot(s*9.4,v-9.4);L_(o,M_&(((v>.6)&(v<1.5))|((v>16.4)&(v<17.2))|((v>18.8))|((q<4.4)&(q>3.6))|((q<2.5)&(q>.7)&(np.cos(np.arctan2(v-9.4,s*9.4)*5)>-.1))|((np.abs(np.abs(s)-.5)<.06)&(v>4)&(v<15))),t,'bleu',-.16)
    return pot_([(0,6),(1.4,6.4),(2.4,5.6),(6,8.6),(10,9.6),(14,8.8),(17.4,7),(18.6,8),(20,8.4)],'lin',f,t=.66)
def pot_terre():
    def f(o,M_,w,v,t): o.t[M_&(np.abs(v-13)<.5)]-=.18;o.t[M_&(np.abs(v-6)<.3)]-=.09;o.t[M_&(np.abs(v-7)<.3)]-=.09
    return pot_([(0,6),(1,6.4),(13,8.4),(13.4,9.8),(17.4,10.2),(18,9.8)],'terre',f,.08,.52)
def pot_celadon():
    def f(o,M_,w,v,t): L_(o,M_&((np.abs(v-13.6)<.4)|(v>16.8)|(v<1)),t,'or_',-.02);o.t[M_&(v>2)&(v<12.6)]+=(.06*np.cos(w*10))[M_&(v>2)&(v<12.6)]
    return pot_([(0,6),(1.6,6),(3,7.8),(7,9.8),(11,9.8),(14,8.4),(16,9),(17.6,9.6)],'celadon',f,.30,.56)
def pot_noir():
    def f(o,M_,w,v,t):
        s=(w/.8+.5)%1-.5;q=np.abs(s*7.4)+np.abs(v-9.6)*.8;L_(o,M_&((np.abs(v-4)<.4)|(np.abs(v-15.2)<.4)|((q<3.2)&(q>2.3))|(q<.9)|(v>18)),t,'or_',.16)
    return pot_([(0,5.4),(1.4,5.6),(2.6,4.4),(4.4,6.6),(8,8.8),(12,9.2),(15.6,8),(17.4,8.8),(19,9.4)],'noir',f,.30,.42)
def assemble(pl,pt,dy=0):
    def f():
        p=pt();m=croix(M(),p,a=42);q=pl();h=max(0,(p.h-2)/2-dy/2);m.f+=croix(M(),q,0,h-.3,0,a=44).f;return m
    return f
# ------------------------------------------------ lampes : petits volumes
def met(mat,t=.46): return lambda w,h,**k:biseau(lisse_(w,h,mat,t),1.)
def lisse_(w,h,mat,t):
    o=O(w,h);o.pose(o.a|True,t+.07*(o.y/o.h-.5)+flou(o,3,.03),mat,bord=0,ombre=0,grain=0);return o
def flam(m,x,y,z,k=1.):
    o=O(6,11);P_=[(-1.7,1.6),(-1.8,3.4),(-.7,6.6),(.2,10),(1,6.4),(1.9,3.4),(1.6,1.6),(0,.4)];o.poly(P_,.60,'flamme',bord=0,ombre=0);o.pose((o.x/1.15)**2+((o.y-3.4)/2.4)**2<1,.96,'flamme',bord=0,ombre=0);n=len(m.f);croix(m,o,0,0,0);m.f[n:]=[(v*k*.62+[x,y,z],*q) for v,*q in m.f[n:]]
def bougie(m,x,y,z,h,r=.62,k=1.):
    def c(w,hh,**q):
        o=lisse_(w,hh,'cire',.66);o.t+=.20*(o.y/hh)**2;rr=np.random.default_rng(int(x*7+z*13+90)%97)
        for u in(-.3,.35): l=rr.uniform(1,min(4,hh*.5));K=(np.abs(o.x-u*w)<.5)&(o.y>hh-l);o.t[K]+=.10
        return o
    m.boite(x-r,y,z-r,x+r,y+h,z+r,c,'flrbu',sp=dict(u=lambda w,hh,**q:lisse_(w,hh,'cire',.86)));flam(m,x,y+h+.05,z,k)
def coupelle(m,x,y,z,r,mat='laiton'): m.tronc((x-r*.6,z-r*.6,x+r*.6,z+r*.6),(x-r,z-r,x+r,z+r),y,y+.7,met(mat,.50),'flrbd',sp=dict());m.quad((x-r,y+.55,z+r),(x+r,y+.55,z+r),(x+r,y+.55,z-r),(x-r,y+.55,z-r),met(mat,.40)(r*4,r*4))
def cage(m,x,y,z,mat='fer',h=8.4,r=2.7):
    """lanterne carree, montants fins, bougie dedans"""
    m.tronc((x-r-.3,z-r-.3,x+r+.3,z+r+.3),(x-r-.7,z-r-.7,x+r+.7,z+r+.7),y,y+.8,met(mat,.44));Y=y+.8
    for a in(-1,1):
        for b in(-1,1): X_,Z_=x+a*r,z+b*r;m.boite(X_-.32,Y,Z_-.32,X_+.32,Y+h,Z_+.32,met(mat,.46),'flrb')
    g=O(r*4,h*2);R_=r*2;g.pose((np.abs(np.abs(g.x)-0)<.32)|(np.abs(g.y-h*1.42)<.32),.50,mat,bord=0,ombre=0,grain=0);g.trait([(-R_,h*1.42),(0,h*2-.6),(R_,h*1.42)],.65,mat,.50,bord=0,ombre=0)
    for i,(a,b) in enumerate(((0,1),(1,0),(0,-1),(-1,0))): (m.plan(x-r,Y,x+r,Y+h,z+b*r,g) if b else m.quad((x+a*r,Y,z-r),(x+a*r,Y,z+r),(x+a*r,Y+h,z+r),(x+a*r,Y+h,z-r),g,dbl=1))
    bougie(m,x,Y,z,3.6,.75,1.05);T=Y+h;m.boite(x-r-.7,T,z-r-.7,x+r+.7,T+.6,z+r+.7,met(mat,.50));m.tronc((x-r-.4,z-r-.4,x+r+.4,z+r+.4),(x-.9,z-.9,x+.9,z+.9),T+.6,T+3,met(mat,.44),'flrb');m.boite(x-.9,T+3,z-.9,x+.9,T+3.7,z+.9,met(mat,.52),'flrbu');return T+3.7
def chaine(m,x,y0,y1,z,mat='fer'):
    o=O(3,(y1-y0)*2);n=max(1,int((y1-y0)*2/2.6))
    for i in range(n): y=(i+.5)*o.h/n;(o.trait(pd.arc(0,y,.8,1.35,0,2*pi,14),.55,mat,.54,bord=0,ombre=0) if i%2==0 else o.trait([(0,y-1.5),(0,y+1.5)],.7,mat,.46,bord=0,ombre=0))
    croix(m,o,x,y0,z)
def lanterne_pend(): m=M();t=cage(m,0,0,0);chaine(m,0,t,t+7,0);return m
def lanterne_mur():
    m=M();m.boite(-1.4,4,-8,1.4,15,-7.4,met('fer',.44),'flrud');m.boite(-.45,16.2,-7.6,.45,17.1,.9,met('fer',.50),'flrud');o=O(14,10);o.trait([(-7,0),(-4,5),(1,7.6),(6.4,8.6)],1.1,'fer',.48,bord=.3);mb.volute(o,-1.8,4,1.9,'fer',.54,1);m.quad((0,12,-7.4),(0,12,-.4),(0,17,-.4),(0,17,-7.4),o,dbl=1);t=cage(m,0,1.4,0,h=7.6,r=2.4);chaine(m,0,t,16.3,0);return m
def abat_jour(m,y,r0,r1,h,mat,n=8):
    o=lisse(O(80,h*2));u=(o.x/80*n)%1;o.pose(o.a|True,.62+.16*(1-np.abs(o.y/o.h-.35)*1.2)+.045*np.cos(o.x/80*2*pi*n*5),mat,bord=0,ombre=0,grain=0);o.pose((o.y<1.1)|(o.y>o.h-1),.52,'laiton',bord=.3,ombre=0);K=(o.y>=1.1)&(o.y<2.6)&(np.floor(o.x*2)%2==0);o.t[K]-=.14
    n0=len(m.f);m.ronde([(y,r0),(y+h,r1)],o,n);m.ronde([(y+h-.02,r1),(y,r0)][::-1],o,n);k=len(m.f)-n;m.f[k:]=[(v[::-1].copy()*[.985,1,.985],i,q[::-1].copy(),d) for v,i,q,d in m.f[k:]]
def lampe_salon():
    m=M();m.ronde([(0,3.4),(.7,3.5),(1.2,2.4),(1.8,1),(3,.7),(4.2,1.7),(6,2.1),(7.4,1.3),(8.4,.6),(11,.55)],met('laiton',.50)(44,30),8);abat_jour(m,8.6,5.6,2.9,6.2,'opale');m.ronde([(14.8,.5),(15.6,.8),(16.4,.02)],met('laiton',.56)(12,6),6);return m
def lampe_verte():
    m=M();m.ronde([(0,3.6),(.8,3.6),(1.3,1.4),(2.2,.6),(9,.55)],met('laiton',.50)(44,28),8);m.boite(-.35,8.6,-.35,.35,9.4,3,met('laiton',.52),'flrud')
    o=lisse_(26,9,'vert',.60);o.t+=.16*np.exp(-((o.y-6)/1.6)**2);o.pose(o.y<1,.56,'laiton',bord=0,ombre=0);i=lisse_(26,9,'opale',.84);A=[(5.6,4.4,8.4),(5,2.6,10.6),(3.4,1.2,11.6)]
    for (z,y_,Y) in(): pass
    P_=[(5.2,8.6),(4.6,10.6),(2.8,11.8),(1.2,11.8),(-.6,10.6),(-1.2,8.6)]
    def seg(k,w,l): q=lisse_(w,l,'vert',(.50,.62,.68,.56,.44)[k]);q.t+=.10*np.exp(-((q.x+w*.28)/2.4)**2);return biseau(q,.5)
    m.extr(P_,-5.4,5.4,'x',seg,lambda w,h:lisse_(w,h,'vert',.46),(2,8.7),ferme=0);m.quad((-5.3,8.65,-1.1),(5.3,8.65,-1.1),(5.3,8.65,5.1),(-5.3,8.65,5.1),lisse_(21,12,'opale',.92));return m
def lampe_petrole():
    m=M();m.ronde([(0,3),(.6,3.1),(1.2,1.6),(2,.9),(2.8,1.3)],met('laiton',.50)(36,16),8);o=lisse_(44,9,'rouge',.52);o.t+=.12*np.cos(o.x/44*2*pi*8);o.pose(np.abs(o.y-4.4)<.5,.56,'laiton',bord=0,ombre=0);m.ronde([(2.8,1.4),(3.8,2.9),(5.2,3.1),(6.4,2.2),(6.9,1.3)],o,8);m.ronde([(6.9,1.5),(7.6,1.7),(8,2),(8.4,1.4)],met('laiton',.54)(20,6),8)
    v=O(32,17);u=(v.x/32*8+.5)%1-.5;v.pose((np.abs(u)>.42)|(v.y>16)|((np.abs(u+.2)<.10)&(np.floor(v.x/4)%2==0)&(v.y>1)&(v.y<14)),.74,'verre',bord=0,ombre=0,grain=0);n=len(m.f);m.ronde([(8.3,1.5),(9.8,2.2),(11.4,2),(13,1.2),(16.4,1.1)],v,8);m.f[n:]=[(*q[:3],5) for q in m.f[n:]];flam(m,0,8.4,0,1.15);return m
def chandelier3():
    m=M();m.ronde([(0,3.2),(.7,3.3),(1.2,1.8),(2,.8),(3,1.3),(4,.6),(8.4,.55),(9.2,1.1),(9.8,.8)],met('laiton',.50)(36,28),8);coupelle(m,0,9.6,0,1.5);bougie(m,0,10,0,5)
    for e in(-1,1): m.tronc((e*.5-.4,-.4,e*.5+.4,.4),(e*4-.4,-.4,e*4+.4,.4),5.4,6.6,met('laiton',.50));m.boite(min(e*3.6,e*4.6),6.4,-.42,max(e*3.6,e*4.6),8,.42,met('laiton',.52),'flrbd');coupelle(m,e*4.1,8,0,1.5);bougie(m,e*4.1,8.4,0,4.4)
    return m
def bougies():
    m=M();m.ronde([(0,5.4),(.35,5.8),(.9,5.9)],met('laiton',.50)(70,5),8);q=O(23,23);d=np.maximum(np.maximum(abs(q.x),abs(q.y-11.5)),(abs(q.x)+abs(q.y-11.5))*.707);q.pose(d<11.4,.46+.10*(d>9.8)+flou(q,2,.03),'laiton',bord=0,ombre=0);sol(m,q,y=.6)
    for x,z,h,r in((-1.8,-1.2,7.4,1.15),(1.9,-.4,5.2,1.3),(-.2,2.2,3.2,1.2)): bougie(m,x,.6,z,h,r,1.25)
    return m
def applique3():
    m=M();P_=[(-2,3),(-2.4,7),(-1.4,11),(0,12.4),(1.4,11),(2.4,7),(2,3),(0,1.4)];m.extr(P_[::1],-8,-7.3,'z',lambda i,w,l:met('laiton',.46)(w,l),lambda w,h:(lambda o:[o.boule(0,h*.5,2,'laiton',.4,.5),o][1])(met('laiton',.48)(w,h)),(0,7))
    for e in(-1,1): m.tronc((e*.3-.4,-7.4,e*.3+.4,-6.6),(e*3-.4,-4.4,e*3+.4,-3.6),5.2,6.4,met('laiton',.50));coupelle(m,e*3,6.2,-4,1.4);bougie(m,e*3,6.6,-4,4.6)
    return m
def lustre():
    """roue de fer a huit bougies, deux blocs de large"""
    m=M();R=12;n=8;y=2
    for i in range(n):
        a,b=[2*pi*(i+j)/n for j in(0,1)];p=lambda t,r,Y:(r*sin(t),Y,r*cos(t));F2=met('fer',.46)(38,3.4);T2=met('fer',.56)(38,3)
        m.quad(p(a,R+.7,y),p(b,R+.7,y),p(b,R+.7,y+1.7),p(a,R+.7,y+1.7),F2);m.quad(p(b,R-.7,y),p(a,R-.7,y),p(a,R-.7,y+1.7),p(b,R-.7,y+1.7),F2);m.quad(p(a,R+.7,y+1.7),p(b,R+.7,y+1.7),p(b,R-.7,y+1.7),p(a,R-.7,y+1.7),T2);m.quad(p(a,R-.7,y),p(b,R-.7,y),p(b,R+.7,y),p(a,R+.7,y),met('fer',.30)(38,3))
        x,_,z=p(a,R,0);coupelle(m,x,y+1.7,z,1.5,'fer');bougie(m,x,y+2.1,z,4.2)
    for k in range(4): # rayons et chaines
        a=pi*k/2+pi/4;x,z=R*sin(a),R*cos(a)
        if k<2: s,c=sin(a),cos(a);w=.5;m.quad((-x-c*w,y+1.1,-z+s*w),(-x+c*w,y+1.1,-z-s*w),(x+c*w,y+1.1,z-s*w),(x-c*w,y+1.1,z+s*w),met('fer',.52)(2,48),dbl=1);m.quad((-x,y+.2,-z),(x,y+.2,z),(x,y+1.2,z),(-x,y+1.2,-z),met('fer',.44)(48,2),dbl=1)
        o=O(3,42);[o.trait(pd.arc(0,1.4+q*2.6,.8,1.3,0,2*pi,12),.55,'fer',.54-.06*(q%2),bord=0,ombre=0) for q in range(16)];c,s=cos(a)*.75,sin(a)*.75;m.quad((x-c,y+1.7,z+s),(x+c,y+1.7,z-s),(c*.6,17.5,-s*.6),(-c*.6,17.5,s*.6),o,dbl=1)
    m.ronde([(0,.02),(1,1.2),(2.2,1.6),(3.4,1),(4.4,.4)],met('fer',.46)(16,12),6);m.boite(-1,17,-1,1,18.4,1,met('fer',.50));chaine(m,0,18.4,24,0);return m
# ------------------------------------------------ papiers : l'ecriture n'est qu'une trace
def pap(w,h,g,t=.70,mat='parch',tache=1):
    r=np.random.default_rng(g);o=lisse(O(w,h));e=np.minimum(np.minimum(w/2-np.abs(o.x),o.y),h-o.y);b=flou(o,2.2,1);o.pose(e>.02+.5*(b>1.9),t+flou(o,6,.035)-.09*np.exp(-e/1.5),mat,bord=0,ombre=0,grain=0)
    if tache: q=flou(o,3.4,1);o.t[(q>1.5)&o.a]-=.07
    o.t[(np.roll(o.a,-1,0)==0)&o.a]-=.09;o.t[(np.roll(o.a,1,0)==0)&o.a]+=.04;return o,r
def trace(o,r,x0,x1,y0,y1,pas=2.4,t=-.17):
    y=y0
    while y>y1:
        a=x0+r.uniform(0,1.2);b=x1-r.uniform(0,(x1-x0)*.28);K=(np.abs(o.y-y-.18*np.sin(o.x*.9+y))<.42)&(o.x>a)&(o.x<b)&o.a;o.t[K]+=t+.05*(flou(o,.9,1)[K]>.7);y-=pas
def pli(o,x=None,y=None): K=np.abs((o.x-x) if x is not None else (o.y-y))<.26;L__=np.abs((o.x-x-.5) if x is not None else (o.y-y+.5))<.26;o.t[K&o.a]-=.07;o.t[L__&o.a]+=.05
def corne(o,s=4): 
    w,h=o.w/2,o.h;K=(o.x+o.y>w+h-s);o.a[K]=False;Q=(o.x+o.y<=w+h-s)&(o.x>w-s)&(o.y>h-s);o.t[Q]=.84;o.t[Q&(o.x+o.y>w+h-s-.6)]=.92;o.t[(np.abs(o.x-(w-s))<.4)&(o.y>h-s)&o.a]-=.10
def q_lettre(): o,r=pap(18,24,1,.80);trace(o,r,-6.6,6.6,19,8);trace(o,r,0,6.6,4.8,4);pli(o,y=8);pli(o,y=16);return o
def q_affiche(): o,r=pap(24,34,2,.66);o.t[(np.abs(o.y-28.4)<1.5)&(np.abs(o.x)<8.4)&(flou(o,.8,1)<1.2)]-=.26;K=((o.x/5.4)**2+((o.y-18)/5.6)**2<1);o.t[K]-=.15;o.t[((o.x+1)/2.4)**2+((o.y-19)/2.8)**2<1]+=.08;trace(o,r,-8,8,9.4,3);return o
def q_kraft(): o,r=pap(16,20,3,.60,'lin');trace(o,r,-5.4,5.4,14.6,6,2.8,-.2);corne(o,4);return o
def q_grande(): o,r=pap(30,22,4,.74);trace(o,r,-12.6,-1.6,18.6,3);trace(o,r,1.6,12.6,18.6,8);pli(o,x=0);return o
def q_env():
    o,r=pap(20,13,5,.76,'lin',0);o.trait([(-10,13),(0,5.6),(10,13)],.6,'lin',.54,bord=0,ombre=0);o.trait([(-10,0),(-2.6,6.6)],.5,'lin',.62,bord=0,ombre=0);o.trait([(10,0),(2.6,6.6)],.5,'lin',.62,bord=0,ombre=0);o.boule(0,5.8,1.8,'rouge',.2,.46);return o
def q_ticket(): o,r=pap(8,16,6,.68);trace(o,r,-2.6,2.8,13,3,2.6);return o
def q_blanc(): o,r=pap(15,18,7,.86,'lin');trace(o,r,-5,5.4,14,3,2.2,-.24);return o
def q_dessin(): o,r=pap(19,17,8,.72);[o.t.__setitem__(K,o.t[K]-.15) for K in((np.abs(np.hypot(o.x,(o.y-9)*1.1)-4.8)<.45),(np.abs(o.y-9)<.35)&(np.abs(o.x)<6.4),(np.abs(o.x)<.35)&(np.abs(o.y-9)<6))];return o
def pose_(*L,p=1):
    def f():
        m=M()
        for i,(q,x,y,g) in enumerate(L): o=q();(punaise(o,0,o.h-1.5) if p else None);m.quad(*tourne_(o,x,y,.15+.06*i,g)[:4],o,dbl=5)
        return m
    return f
def ruban():
    m=M();o,r=pap(16,26,9,.72);trace(o,r,-5.6,5.6,20,7);mur(m,o,0,0,.2);b=O(6,14);b.poly([(-1,14),(1,14),(2.6,0),(1.2,1.4),(.2,0),(-1.6,.8),(-2.4,0)],.46+.03*b.x,'rouge',bord=.7);b.boule(0,11,2,'rouge',.2,.5);m.quad((-1.5,-1.4,.3),(1.5,-1.4,.3),(1.5,5.6,.3),(-1.5,5.6,.3),b,dbl=5);return m
CAT4=[('Hortensia, pot bleu',assemble(hortensia,pot_bleu)),('Rosier, terre cuite',assemble(rosier,pot_terre)),('Géranium, terre cuite',assemble(geranium,pot_terre)),('Tulipes, pot céladon',assemble(tulipes,pot_celadon)),('Fougère, pot noir et or',assemble(fougere3,pot_noir)),('Lierre, pot bleu',assemble(lierre3,pot_bleu,36)),('Feuillage, pot céladon',assemble(feuillage,pot_celadon)),('Lavande, terre cuite',assemble(lavande3,pot_terre)),
('Lanterne suspendue',lanterne_pend),('Lanterne murale',lanterne_mur),('Lampe de salon',lampe_salon),('Lampe de bureau',lampe_verte),('Lampe à pétrole',lampe_petrole),('Chandelier',chandelier3),('Bougies',bougies),('Applique',applique3),('Lustre',lustre),
('Lettre et ticket',pose_((q_lettre,-3,1,-3),(q_ticket,4.6,3,5))),('Affiche',pose_((q_affiche,0,0,1))),('Papiers mêlés',pose_((q_blanc,-4.6,5,-6),(q_kraft,3.6,6.4,5),(q_dessin,-3,-2,3),(q_ticket,5,-1.6,-4))),('Double page',pose_((q_grande,0,0,-1))),('Enveloppes',pose_((q_env,-1.4,4.6,-5),(q_env,1.6,-1.2,4),p=0)),('Feuille au ruban',ruban),('Note cornée',pose_((q_kraft,0,0,-3)))]
if __name__=='__main__':
    D='/home/claude/dessin/';W=400;J=Image.new('RGB',(W*6,W*4+900))
    for i,(n,f) in enumerate(CAT4):
        m=f();v=i>=17;I=rendu(m,W,W,zoom=.95 if v else 1.0,tan_=5 if v else 16 if n!='Lustre' else 8,lac=8 if v else 205-180 if 'mural' not in n and n!='Applique' else 35);titre(I,f'{i+1}. {n}  ·  {len(m.f)} f.',16);J.paste(I,(i%6*W,i//6*W))
    F4=dict(CAT4);P=lambda k:F4[k]()
    s=place((canape_('canape_sculpte'),0,0,-13,0),(charge('table_basse'),0,0,12,0),(P('Bougies'),-4,8.1,12,0),(P('Hortensia, pot bleu'),-36,0,-13,0),(P('Feuillage, pot céladon'),35,0,-13,0),(charge('commode'),64,0,-15,0),(P('Lampe de salon'),56,16,-15,0),(P('Rosier, terre cuite'),71,16,-14,0),(charge('bureau_ministre'),-74,0,-14,0),(P('Lampe de bureau'),-82,16,-15,0),(P('Lampe à pétrole'),-64,16,-15,0),(P('Papiers mêlés'),-74,34,-23.7,0),(P('Affiche'),-52,32,-23.7,0),(P('Applique'),-24,32,-16,0),(P('Applique'),24,32,-16,0),(P('Lustre'),0,44,2,0),(P('Double page'),64,38,-23.7,0),(P('Fougère, pot noir et or'),96,0,-12,0),(P('Lanterne murale'),-100,30,-16,0));paroi(s,-128,128,80,-24,'papier_ovale_bleu_or')
    I=rendu(s,W*6,900,lac=-3,tan_=9,zoom=3.55,fov=22);J.paste(titre(I,'En situation',22),(0,W*4));J.save(D+'decors-essai-4.png')
