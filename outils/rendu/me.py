"""pieces modelees avec rel.py : cheminee, encadrement, bibliotheque, plafonds, rideaux"""
from co import *
import cv2
from rel import R,lisse,S
M_=lambda n:TX[n]
def moul_h(r,y0,P,q=None):      # moulure horizontale : P en distance depuis y0
    r.profil(r.y-y0,P)
# ---- cheminee : tout a plat sur des faces simples
def ch_jamb(h=3):
    r=R(1,h);r.pose(r.x>-1,6,'P');H=h*32;d=r.dcadre(5,13,27,H-34);r.profil(d,[(0,6,'P'),(1.5,3.5,'P','d'),(3,3.2,'P'),(3.01,4.6,'F'),(4.2,3.2,'F'),(4.21,2.6,'D'),(99,2.6)])
    # chute de feuilles et de fruits
    c=16;y1=H-42
    n=max(1,int((y1-18)/8.5))
    for i in range(n):
        y=y1-i*(y1-22)/n;l=10.5*(1-.30*i/n)
        for e in(-1,1): r.feuille(c,y,l,-pi/2+e*.60,.27,3.0,'F',e*.3)
        r.boule(c,y,1.7,1.7,4.0,'F')
    # pied
    r.profil(r.y,[(0,10,'P'),(7,10,'P'),(9,8,'P','c'),(9.8,8.8,'F','b'),(11.2,6,'P')])
    # tete : rosace dans un carre
    r.profil(r.dcadre(1,H-33,31,H-3),[(0,9,'P'),(1.5,9.5,'P'),(3,7,'P','c'),(3.6,7.6,'F'),(4.8,6.6,'D'),(99,6.6)]);r.fleur(16,H-18,10.5,8,6.6,'F');r.fleur(16,H-18,6,8,9,'F',None,pi/8);return r
def ch_lint(w=3,cle=True):
    r=R(w,1);W=w*32;r.pose(r.x>-1,6,'P');r.profil(r.y,[(0,7.5,'P'),(2,8.5,'P','d'),(3.4,7,'F','b'),(5,5.5,'P','c'),(6.5,3.2,'D'),(24.5,3.2,'P'),(25.5,5.5,'F','b'),(27.5,6,'P'),(32,8.5)])
    r.oves(0,W,27,31.6,6.4,6.5,'P')
    c=W/2
    if cle: r.rinceau(3,7.2,c-13,24,3.2,'F',1.15);r.rinceau(c+13,7.2,W-3,24,3.2,'F',1.15,-1)
    else: r.rinceau(2,7.2,W-2,24,3.2,'F',1.15)
    if cle:      # cartouche
        e=np.hypot((r.x-c)/9.5,(r.y-16)/11.5);r.pose(e<1.16,5,'P');r.haut(e<1.16,5+3.2*np.sqrt(np.clip(1-((e-.96)/.2)**2,0,1)),'F');r.haut(e<.76,5.2+3.4*np.sqrt(np.clip(1-(e/.76)**2,0,1)),'D')
        for a in(-1,1): r.jonc([(c+a*10.5+a*(3-2.6*t)*cos(t*7),16-9+(3-2.6*t)*sin(t*7)) for t in np.linspace(0,1,24)],1.3,5,'F');r.jonc([(c+a*10.5+a*(3-2.6*t)*cos(t*7),16+9-(3-2.6*t)*sin(t*7)) for t in np.linspace(0,1,24)],1.3,5,'F')
        r.fleur(c,28,4,5,6,'F')
    return r
def foyer(w=3,h=2):
    r=R(w,h);B=(96,66,52);j=np.floor(r.y/5.3).astype(int);u=(r.x+(j%2)*5.3)%10.66;v=r.y%5.3;rr=np.random.default_rng(1).uniform(.72,1.12,(64,64));i=np.floor((r.x+(j%2)*5.3)/10.66).astype(int);b=np.minimum(np.minimum(u,10.66-u),np.minimum(v,5.3-v));r.pose(r.x>-1,1.2*np.clip(b/.9,0,1),B);r.k0=np.where(b<.5,.42,rr[j%64,i%64]);W,H=w*32,h*32
    e=np.hypot((r.x-W/2)/(W*.42),(r.y+4)/(H*.95));r.k0=(r.k0*(.30+.52*np.clip(e,0,1.25))).astype(np.float32);d=np.minimum(np.minimum(r.x,W-r.x),H-r.y);r.k0*=np.clip(.45+d/11,0,1).astype(np.float32);return r
def plaque():      # chenets et buches
    r=R(2,1);r.t[:]=True
    def ob(f): z=r.z.copy();r.z[:]=-50;f();M=r.z>-49;r.z=np.where(M,r.z,z);r.t&=~M
    ob(lambda:[r.jonc([(8,9),(56,10)],4.6,0,(92,66,46)),r.jonc([(14,16),(50,15.5)],4.2,2,(80,56,40)),r.jonc([(22,22.5),(46,20.5)],3.4,3,(98,72,50))])
    ob(lambda:[r.jonc([(x,0),(x,20)],1.7,8,(58,52,46)) or r.boule(x,22,3.4,3.4,8,(150,116,62)) or r.jonc([(x-4,1),(x+4,1)],1.6,8,(58,52,46)) for x in(9,55)]);return r
def tablette(w):
    r=R(w,.5);W=w*32;r.profil(r.y,[(0,2,'P'),(3,4,'P','c'),(4,5,'F','b'),(5.5,5,'P'),(9,9,'P','d'),(10,9.5,'P'),(16,10)]);return r
# ---- miroir de cheminee
def trum(w,h):
    r=R(w,h);W,H=w*32,h*32;d=r.dcadre(0,0,W,H);r.profil(d,[(0,4,'P'),(1.5,6.5,'F','d'),(3.5,5.2,'P','c'),(5,3.6,'D'),(14,3.6,'F'),(15,5.4,'F','b'),(17,4.8,'P','c'),(19,1,(118,132,132)),(999,1)])
    G=np.minimum(r.x,W-r.x);r.k0=np.where(d>19,.80+.22*np.clip(np.sin((r.x+r.y)/W*2.6*pi+.6),0,1)**3+.10*(r.y/H),1).astype(np.float32)
    for y in(9.5,H-9.5): r.rinceau(20,y-4.4,W/2-7,y+4.4,3.6,'F',.8);r.rinceau(W/2+7,y-4.4,W-20,y+4.4,3.6,'F',.8,-1);r.fleur(W/2,y,6.5,8,3.8,'F')
    for x in(9.5,W-9.5):
        n=max(1,int((H-52)/10))
        for i in range(n):
            y=26+(i+.5)*(H-52)/n
            for e in(-1,1): r.feuille(x,y-3,6,pi/2+e*.8,.30,3.8,'F',e*-.3)
            r.boule(x,y-3,1.4,1.4,4,'F')
        for y in(9.5,H-9.5): r.fleur(x,y,7.2,6,3.8,'F')
    return r
# ---- encadrement
def enc_mont(h):
    r=R(1,h);r.pose(r.x>-1,4,'P');r.profil(r.x,[(0,3,'P'),(1,4.5,'P'),(4,5,'P'),(5.5,7.5,'P','d'),(8,6,'P','c'),(9.5,3,'D'),(10,2.6,'D'),(22,2.6,'P'),(22.6,4,'F','b'),(24,4,'P'),(28,8.5,'P','d'),(30.5,8,'P'),(32,7)]);H=h*32
    for y in np.arange(5.33,H,10.667):     # rang de feuilles dans la gorge, une perle entre deux
        for e in(-1,1): r.feuille(16,y-5,9.4,pi/2+e*.58,.26,2.6,'P',e*-.3)
        r.boule(16,y+3.6,1.4,1.4,3.4,'F')
    return r
def enc_ang():
    r=R(1,1);r.pose(r.x>-1,4,'P');r.profil(r.dcadre(0,0,32,32),[(0,5,'P'),(2,7,'P','d'),(4,4,'P','c'),(5,5,'F','b'),(6.6,3,'D'),(99,3)]);r.fleur(16,16,9.8,8,3,'P','F');return r
def enc_lint(w):
    q=enc_mont(w);r=R(w,1);
    r.z=np.rot90(q.z,1)[:,:].copy();r.m=np.rot90(q.m,1).copy();return r   # la moulure tourne avec le cadre
# ---- bibliotheque
LV=[(104,42,38),(62,72,48),(48,62,84),(120,84,46),(74,48,36),(130,108,72),(88,38,48),(54,52,50),(112,66,40),(150,132,100)];ORL=(176,140,76)
def livres_r(w,h,g=1):
    """etagere : fond sombre, livres arrondis au dos, nerfs, titres, livres penches, trous"""
    r=R(w,h);W=w*32;q=np.random.default_rng(g);r.pose(r.x>-1,0,'D',.42)
    for j in range(h):
        y0=j*32;u=2.
        r.pose((r.y>y0)&(r.y<y0+32),0,'D',.50);b=y0+4.
        while u<W-3:
            p=q.random()
            if p<.07 and u<W-10: u+=q.uniform(2.5,5);continue
            if p<.13 and u<W-16:             # deux ou trois livres couches, un bibelot dessus
                y=b;l=q.uniform(11,14)
                for _ in range(q.integers(2,5)): c=LV[q.integers(10)];e=q.uniform(2.4,3.6);a=q.uniform(-.7,.7);r.pose((r.x>u+a)&(r.x<u+a+l)&(r.y>y)&(r.y<y+e),9+1.2*np.sqrt(np.clip(1-((r.y-y-e/2)/(e/2))**2,0,1)),c,q.uniform(.85,1.1));r.pose((np.abs(r.x-u-a-2.2)<.45)&(r.y>y)&(r.y<y+e),10.4,ORL);r.pose((np.abs(r.x-u-a-l+2.2)<.45)&(r.y>y)&(r.y<y+e),10.4,ORL);y+=e
                u+=l+1.2;continue
            e=q.choice([2.8,3.4,4.,4.6,5.4],p=[.2,.28,.26,.16,.10]);H=q.uniform(16.5,24.5);c=LV[q.integers(10)];z0=8+q.uniform(-1.6,1.6);k=q.uniform(.80,1.15);dy=0
            if e>W-1-u: break
            penche=q.random()<.05 and u<W-12;sh=.22 if penche else 0;X=r.x-(r.y-b)*sh;M=(X>u)&(X<u+e)&(r.y>b)&(r.y<b+H);v=(X-u-e/2)/(e/2);r.pose(M,z0+1.7*np.sqrt(np.clip(1-v*v*.96,0,1)),c,k)
            t=r.y-b
            for a in((.16,.82) if e<4 else (.14,.34,.66,.84)): r.pose(M&(np.abs(t-a*H)<.42),z0+2.4,ORL if q.random()<.6 else c,1.05)
            if e>3.8 and q.random()<.6: o=LV[q.integers(10)];r.pose(M&(t>.50*H)&(t<.62*H)&(np.abs(v)<.8),z0+2.0,o,.9);r.pose(M&(np.abs(t-.56*H)<.5)&(np.abs(v)<.5),z0+2.2,ORL)
            u+=e+.12+(H*sh)
        r.k0=np.where((r.y>y0+4)&(r.y<y0+32),r.k0*np.clip(.42+(y0+32-r.y)/13,0,1),r.k0).astype(np.float32)   # l'etagere du dessus fait de l'ombre
        r.profil(np.where(r.y-y0<4,r.y-y0,-1),[(0,11,'P'),(.8,13,'P'),(2.2,12,'F'),(3,13,'P'),(3.99,12)])
    return r
def placard_r(w):
    r=R(w,1);r.pose(r.x>-1,5,'P');r.profil(r.y,[(0,9,'P'),(4,9,'P'),(6,5,'P','c')])
    for i in range(w):
        d=r.dcadre(i*32+3,8,i*32+29,29.5);r.profil(d,[(0,5,'P'),(1,3,'P','c'),(2,4.4,'F'),(2.8,3,'D'),(4,2.6,'D'),(6.5,5,'D','d'),(99,5)]);c=i*32+16;r.fleur(c,18.7,5.4,6,5,'D');r.boule(i*32+27.6 if i%2==0 else i*32+4.4,19,1.2,1.2,5,'F')
    return r
def pilastre_r(h):
    r=R(.5,h);H=h*32;r.pose(r.x>-1,6,'P');d=r.dcadre(2.5,10,13.5,H-14);r.profil(d,[(0,6,'P'),(1,4,'P','c'),(99,4)])
    for c in(5.6,8,10.4): r.haut((np.abs(r.x-c)<1.05)&(d>1.4),4+1.1*np.sqrt(np.clip(1-((r.x-c)/1.05)**2,0,1)),'P')
    r.profil(r.y,[(0,10,'P'),(6,10,'P'),(8,7,'F','b'),(9.4,6)]);e=r.y-(H-13);r.profil(np.where(e>0,e,-1),[(0,7,'F','b'),(1.6,6,'P'),(9.5,8,'P'),(10,9,'F'),(11.2,10,'P'),(13.1,10)]);r.fleur(8,H-7.4,4.2,6,6.5,'F');return r
# ---- corniche
def corn_r(w):
    r=R(w,1);W=w*32;r.profil(r.y,[(0,2,'P'),(2,3.6,'F','b'),(3.6,3,'P'),(10,3,'P'),(11,5,'P'),(18,5,'F'),(19.6,7,'P'),(26,12,'P','c'),(28,13,'F'),(29,13.5,'P'),(32,14)]);r.denticules(0,W,11.5,17.4,5.333,8.5,'P');r.oves(0,W,3.6,10,8,3,'P');return r
# ---- rideaux
TIS={'bordeaux':(124,34,40),'vert':(46,82,58),'bleu':(42,58,98),'ocre':(168,126,62)};GL=(196,152,78)
def plis_(u,n,ph=0,seed=3):
    q=np.random.default_rng(seed);p=q.uniform(-.09,.09,40);v=u*n+ph;v=v+.35*np.sin(v*.9+1.3)*.5;return v
def rideau_r(w,h,c,retenu=False,g=3):
    """etoffe : plis profonds et irreguliers, satin, galon et franges"""
    r=R(w,h);W,H=w*32,h*32;c=TIS[c];f=r.y/H
    if retenu:
        ye=.36;b=np.where(f>ye,1-.62*np.clip(1-(f-ye)/(1-ye),0,1)**2.3,.38+.30*np.clip(1-f/ye,0,1)**.75)
    else: b=np.ones(f.shape)
    u=r.x/(W*b);M=u<1;n=W/7.6;v=plis_(u,n,.2,g)+.10*np.sin(f*5+u*9);s_=np.sin(v*2*pi)
    z=6+3.0*np.sign(s_)*np.abs(s_)**.75*np.minimum(1,b*1.3)+1.0*np.sin(v*4*pi+1+f*3);r.pose(M,z,c);sat=1+.10*np.sin(f*11+np.sin(v*2)*1.6);r.k0=np.where(M,sat*(.96+.05*((r.y*2).astype(int)%2)),1).astype(np.float32)
    # damasse ton sur ton
    a,b2=((u*W+4)%16-8),((r.y+(np.floor((u*W+4)/16)%2)*10)%20-10);q=np.abs(a)/5+np.abs(b2)/8;D=M&(((q<1)&(q>.72))|(q<.34));r.k0=np.where(D,r.k0*1.20,r.k0).astype(np.float32)
    if retenu:
        d=(1-u)*W*b;G=M&(d<2.6);r.pose(G,z+1.4,GL);E=M&(np.abs(f-ye)*H<2.1);r.pose(E,13+1.6*np.sqrt(np.clip(1-((f-ye)*H/2.1)**2,0,1)),GL)
        xg=W*.30;r.jonc([(xg,ye*H-1),(xg+.6,ye*H-7)],.8,13,GL);r.boule(xg+.6,ye*H-7.5,1.8,1.8,13,GL);r.jonc([(xg+.6,ye*H-9),(xg+.6,ye*H-14)],1.5,12.4,GL,2.2)
    G=M&(r.y<4.6);r.pose(G,z+1.2,GL);r.k0=np.where(M&(r.y<3.2)&((r.x*1.0%2)<.8),.55,r.k0).astype(np.float32);r.t=~M;return r
def lambr_r(w,c):
    r=R(w,1.25);H=40;c=TIS[c];bas=np.full(r.x.shape,40.,np.float32);r.t[:]=True
    for i in range(w):
        x0,x1=i*32,i*32+32;t=(r.x-x0)/32;M=(t>=0)&(t<1)
        fl=30-17*np.sqrt(np.clip(1-(2*t-1)**2,0,1))**.9;K=M&(r.y>fl)&(r.y<36);q=(36-r.y)/(36-fl+.01);z=8+2.4*np.sin(q*4.4*2*pi**.98)+3*np.sin(t*pi);r.pose(K,z,c);r.t&=~K;G=K&(r.y<fl+2.6);r.pose(G,z+1.6,GL);fr=M&(r.y<=fl)&(r.y>fl-2.6)&((r.x%2)<1.25);r.pose(fr,8,GL);r.t&=~fr
    for i in range(w+1):     # chutes en plis entre deux festons
        x=i*32;l=6.5;u=(r.x-x)/l;b=16-5*np.abs(u);K=(np.abs(u)<1)&(r.y>b)&(r.y<36);z=13+1.9*np.cos(u*2.5*2*pi);r.pose(K,z,c);r.t&=~K;G=K&(r.y<b+2.4);r.pose(G,z+1,GL)
    T=(r.y>=34.5);r.pose(T,0,'F');r.profil(np.where(T,r.y-34.5,-1),[(0,15,'F'),(1.4,17,'P'),(4,18,'P'),(5.5,17)]);r.t&=~T;return r
# ---- vitraux
PB=(38,36,38);V_CL=[(196,210,210),(176,198,206),(208,214,200),(186,204,192)];V_AM=[(214,164,84),(196,136,66)];V_VE=[(104,146,110),(78,122,98)];V_BL=[(86,124,158),(66,98,138)];V_RO=[(158,64,62),(132,48,58)]
def ogv(X,Y,cx,y0,l,ys,f=1.15):
    """lancette : pied y0, naissance ys, largeur l, arc brise"""
    q=l*f;d=np.abs(X-cx);return (d<l/2)&(Y>y0)&((Y<ys)|((d+q-l/2)**2+(Y-ys)**2<q*q))
REM=[(0,1.4,'P'),(1.0,3.8,'P','d'),(2.2,3.2,'P','c'),(3.2,5.2,'P','d'),(5,6,'P'),(99,6)]
def verre(r,M,pal,seed=1,cel=None):
    seed=abs(int(seed));q=np.random.default_rng(seed).uniform(.86,1.14,4096);n=cv2.resize(np.random.default_rng(seed+1).random((r.H//5+2,r.W//5+2)).astype(np.float32),r.x.shape[::-1],interpolation=cv2.INTER_CUBIC);cel=np.zeros(r.x.shape,int) if cel is None else cel;c=np.array([r.mat(p) for p in pal]);r.m=np.where(M,c[cel%len(pal)],r.m);r.z=np.where(M,0,r.z);r.k0=np.where(M,q[(cel*7+3)%4096]*(1.10+.20*(n-.5)),r.k0).astype(np.float32);r.gl=getattr(r,'gl',np.zeros(M.shape,bool))|M
def plomb(r,M): r.pose(M,.9,PB,1.0)
def losanges(r,M,p=9.4,pal=V_CL,seed=1):
    u=r.x/p+r.y/(p*1.55);v=r.x/p-r.y/(p*1.55);verre(r,M,pal,seed,(np.floor(u)*3+np.floor(v)*5).astype(int)%997);a,b=np.abs(u-np.rint(u))*p*.84,np.abs(v-np.rint(v))*p*.84;plomb(r,M&((a<.52)|(b<.52)));pass
def bordure_v(r,M,l=2.7,pal=(V_BL[0],V_VE[0],V_BL[1]),pas=6.4,seed=2):
    B=M&(r.di<l);verre(r,B,pal,seed,np.floor(r.y/pas).astype(int)*2+np.floor(r.x/pas).astype(int)%2);plomb(r,M&(np.abs(r.di-l)<.5));plomb(r,B&(((r.y%pas)<.8)))
def tige_v(r,M,C,e=.62): 
    z=r.z.copy();m=r.m.copy();k=r.k0.copy();r.z[:]=-9;r.jonc(C,e,-1,PB);T=r.z>-2;r.z,r.m,r.k0=z,m,k;plomb(r,M&T)
def poly_v(r,M,C,pal,seed=1,bord=.55):
    q=np.zeros(r.x.shape,np.uint8);cv2.fillPoly(q,[np.array([[x*S-.5,(r.H-y)*S-.5] for x,y in C],np.int32)],1);d=cv2.distanceTransform(q,cv2.DIST_L2,5)/S;e=cv2.distanceTransform(1-q,cv2.DIST_L2,5)/S;verre(r,M&(q>0),pal,seed);plomb(r,M&(e<bord*1.6)&(q==0))
def vegetal(r,M,x,y0,h,s=1,seed=1):
    """tige art nouveau : coup de fouet, feuilles longues, fleur en coupe"""
    for e in(-1,1):
        B=[(x+e*a*s,y0+b*h) for a,b in bzz((0,0,1.5,.35,9.5,.35,8.2,.62),20)];tige_v(r,M,B)
        L=[(x+e*a*s,y0+b*h) for a,b in np.r_[bzz((.4,.05,3,.20,8.5,.16,9.2,.36),14),bzz((9.2,.36,5.2,.34,1.8,.24,.4,.05),14)]];poly_v(r,M,L,V_VE,seed+e)
        q=(x+e*8.2*s,y0+.62*h);F_=[(q[0]+a*s,q[1]+b*s) for a,b in((0,0),(-2.6,2),(-3,5.2),(-1.2,4),(0,6.4),(1.2,4),(3,5.2),(2.6,2))];poly_v(r,M,F_,V_AM,seed)
    tige_v(r,M,[(x,y0),(x,y0+.66*h)],.7);q=(x,y0+.66*h);s2=s*1.25
    for e in(-1,1): poly_v(r,M,[(q[0]+e*a*s2,q[1]+b*s2) for a,b in((.0,0),(3.4,1.6),(4.6,5.6),(3.4,8.6),(2.4,6),(.6,3))],V_RO,seed+e)
    poly_v(r,M,[(q[0]+a*s2,q[1]+b*s2) for a,b in((0,1),(-2.1,5),(0,9.4),(2.1,5))],V_AM,3)
def lanc(r,O): r.ouvre(O,REM)
def eclaire(r):
    """le verre ne recoit pas d'ombre portee forte : il laisse passer la lumiere"""
    return r
def verriere(w=5,h=5,genre='losanges'):
    """grande baie : lancettes, trefles, rose en haut, sous un arc"""
    r=R(w,h);W,H=w*32,h*32;n=w;X,Y=r.x,r.y;cx=W/2;q=W*.60;ys=H-W*.72;arc=(np.abs(X-cx)<W/2-6)&((Y<ys)|((np.abs(X-cx)+q-W/2+6)**2+(Y-ys)**2<q*q));O=np.zeros(X.shape,bool);l=(W-12-3.6*(n-1))/n
    for i in range(n):
        c=6+l/2+i*(l+3.6);t=ys-2+((-6) if abs(i-(n-1)/2)<.6 and n%2 else 0 if n%2 else -4);t=ys-W*.115;O|=ogv(X,Y,c,6,l,t)
    top=ys-6+l*1.02
    Rr=W*.190;cy=ys+W*.318;O|=np.hypot(X-cx,Y-cy)<Rr
    for e in(-1,1):
        d=np.zeros(X.shape,bool);c0=(cx+e*W*.300,ys+W*.118);
        for a in range(3): d|=np.hypot(X-c0[0]-W*.044*cos(a*2*pi/3+pi/2),Y-c0[1]-W*.044*sin(a*2*pi/3+pi/2))<W*.050
        O|=d
    O&=arc&(cv2.distanceTransform(arc.astype(np.uint8),cv2.DIST_L2,5)/S>3);r.ouvre(O,REM);Z=r.di>0;ros=np.hypot(X-cx,Y-cy)
    if genre=='losanges': losanges(r,Z)
    else: verre(r,Z,V_CL,2,(np.floor(Y/17+.35*np.sin(X/9))).astype(int)*3+(np.floor(X/(l+3.6))).astype(int));plomb(r,Z&(np.abs((Y/17+.35*np.sin(X/9))-np.rint(Y/17+.35*np.sin(X/9)))*17<.5))
    LM=Z&(Y<ys-W*.115+l*1.1)&(ros>Rr+1)&(np.hypot(Y-ys-W*.118,np.abs(X-cx)-W*.300)>W*.098);bordure_v(r,LM);TR=Z&~LM&(ros>Rr+1);verre(r,TR,(V_BL[0],V_CL[1]),6,np.floor(np.arctan2(Y-ys-W*.118,np.abs(X-cx)-W*.300)/(pi/3)+.5).astype(int)%6);plomb(r,TR&(np.abs(((np.arctan2(Y-ys-W*.118,np.abs(X-cx)-W*.300)/(pi/3))%1)-.5)*np.hypot(Y-ys-W*.118,np.abs(X-cx)-W*.300)*pi/3<.45));TC=TR&(np.hypot(Y-ys-W*.118,np.abs(X-cx)-W*.300)<W*.030);verre(r,TC,(V_AM[0],),2)
    if genre!='losanges':
        for i in range(n): c=6+l/2+i*(l+3.6);G=LM&(np.abs(X-c)<l/2-2.9);vegetal(r,G,c,12,(ys-6)*.62,1.0,i+1);vegetal(r,G,c,12+(ys-6)*.55,(ys-6)*.32,.8,i+4) if ys>90 else None
    else:
        for i in range(n):
            c=6+l/2+i*(l+3.6)
            for y in(ys*.33,ys*.78): e=np.abs(X-c)/(l*.27)+np.abs(Y-y)/(l*.42);G=LM&(e<1);verre(r,G,(V_BL[0],),2);plomb(r,LM&(np.abs(e-1)<.12));verre(r,LM&(e<.48),(V_AM[0],),3);plomb(r,LM&(np.abs(e-.5)<.10))
    M=Z&(ros<Rr+1);a=np.arctan2(Y-cy,X-cx);p=ros/Rr;verre(r,M,(V_BL[0],V_CL[1]),5,np.floor(a/(pi/6)+.5).astype(int)%12);pet=(p<.30+.42*np.abs(np.cos(a*3))**.7);verre(r,M&pet,(V_AM[0],V_RO[0]),4,np.floor(a/(pi/3)+.5).astype(int)%6);d1=cv2.distanceTransform((~pet).astype(np.uint8),cv2.DIST_L2,5)/S;plomb(r,M&~pet&(d1<.95));plomb(r,M&~pet&(np.abs(((a/(pi/6))%1)-.5)*ros*pi/6<.5));plomb(r,M&(np.abs(p-.25)<.05));verre(r,M&(p<.20),(V_VE[0],),1);plomb(r,M&(np.abs(p-.84)<.045));T=Z&(Y>ys-2)&(ros>Rr+1)&~LM
    r.t=~arc;r.profil(np.where(arc,cv2.distanceTransform(arc.astype(np.uint8),cv2.DIST_L2,5)/S,-1),[(0,5.4,'P'),(1.3,7.2,'P','d'),(3,6,'P')]);return r
def eventail(w=8):
    """demi-lune en eventail, dessin art nouveau : sept rayons, un coeur"""
    h=w/2;r=R(w,h);W,H=w*32,h*32;X,Y=r.x-W/2,r.y;ro=np.hypot(X,Y-3);a=np.arctan2(Y-3,X);R1=W/2-5;R0=W*.185;n=7;pas=pi/n;u=a/pas;i=np.clip(np.floor(u),0,n-1).astype(int);dl=np.minimum(u-i,i+1-u)*pas*ro;O=(ro<R1)&(ro>R0+4.5)&(dl>2.3)&(Y>5);O|=(ro<R0)&(Y>5);arc=(ro<W/2-.5);r.ouvre(O,REM);Z=r.di>0;c=(ro-R0)/(R1-R0);
    verre(r,Z,(V_CL[0],V_CL[2],V_CL[3]),3,i+np.floor(c*3.2+.25*np.sin(u*2*pi)).astype(int)*3);plomb(r,Z&(ro>R0+4)&(np.abs(((c*3.2+.25*np.sin(u*2*pi))%1)-.5)>.478));L=Z&(ro>R0+4)
    B=L&(r.di<2.9);verre(r,B,(V_BL[0],V_BL[1]),2,np.floor(c*9).astype(int));plomb(r,L&(np.abs(r.di-2.9)<.5))
    for k in range(n):
        A0=(k+.5)*pas;f=lambda x,y:(W/2+cos(A0)*y+sin(A0)*x,3+sin(A0)*y-cos(A0)*x);G=L&(i==k)&(r.di>3.2);h_=R1-R0;y0=R0+5
        for e in(-1,1):
            tige_v(r,G,[f(e*x,y0+y*h_) for x,y in bzz((0,0,1,.34,W*.052,.30,W*.040,.60),22)]);poly_v(r,G,[f(e*x,y0+y*h_) for x,y in np.r_[bzz((.4,.05,3,.22,W*.05,.16,W*.046,.40),14),bzz((W*.046,.40,W*.026,.36,2,.26,.4,.05),14)]],V_VE,k+e)
            q=(W*.040,.60);sc=W/210;poly_v(r,G,[f(e*(q[0]+x*sc),y0+q[1]*h_+y*sc) for x,y in((0,0),(-2.4,2),(-2.8,5.4),(-1.1,4.2),(0,6.8),(1.1,4.2),(2.8,5.4),(2.4,2))],V_AM,k)
        tige_v(r,G,[f(0,y0),f(0,y0+.60*h_)],.7);sc=W/130
        for e in(-1,1): poly_v(r,G,[f(e*x*sc,y0+.58*h_+y*sc) for x,y in((0,0),(3.4,1.6),(4.6,5.6),(3.4,8.6),(2.4,6),(.6,3))],V_RO if k%2 else V_BL,k+e)
        poly_v(r,G,[f(x*sc,y0+.58*h_+y*sc) for x,y in((0,1),(-2.1,5),(0,9.4),(2.1,5))],V_AM,k)
    C=Z&(ro<=R0+1);p=W*.062;verre(r,C,(V_CL[1],),3)     # coeur : ecailles
    for j in range(5,-1,-1):
        y0=3+j*p*.72
        for i2 in range(-6,7):
            x0=(i2+(j%2)*.5)*p;d0=np.hypot(X-x0,Y-y0);K=C&(d0<p*.60)&(Y>=y0-p*.2);verre(r,K,((V_BL[0],V_CL[0],V_VE[0],V_CL[2],V_AM[0])[(i2*2+j)%5],),j*7+i2+9);plomb(r,C&(np.abs(d0-p*.60)<.5)&(Y>=y0-p*.2))
    r.t=~arc;return r
def lattis(w,h):      # simple champ de losanges, montants de bois
    r=R(w,h);O=(((r.x%32)>2.4)&((r.x%32)<29.6)&((r.y%64)>2.4)&((r.y%64)<61.6));r.ouvre(O,[(0,1.4,'P'),(1,3.6,'P','d'),(2.4,3.8,'P')]);losanges(r,r.di>0,8);return r
# ---- plafonds
def plaf_caisson():
    r=R(2,2);d=r.dcadre(0,0,64,64);r.profil(d,[(0,12,'P'),(3.4,12,'P'),(4.4,10.4,'F','b'),(6.4,9.6,'P','c'),(10.5,6,'P'),(11.5,6.6,'D','b'),(13.6,3.4,'D'),(17,3.4,'F'),(18,4.2,'F','b'),(19.4,3,'D'),(99,3)]);r.fleur(32,32,11.5,8,3,'F');r.fleur(32,32,6.4,8,5.6,'F',None,pi/8)
    for a in range(4):
        t=a*pi/2+pi/4;c=(32+cos(t)*16.2,32+sin(t)*16.2)
        for e in(-1,0,1): r.feuille(*c,7.4,t+pi+e*.8,.27,3,'D',e*-.3)
    for x,y in((0,0),(64,0),(0,64),(64,64)): r.boule(x,y,3.2,3.2,12,'F')
    return r
def plaf_platre():
    r=R(4,4);W=128;d=r.dcadre(0,0,W,W);r.profil(d,[(0,5,'P'),(2,5,'P'),(3,6.4,'P','b'),(6,3,'P'),(17,3,'F'),(18,4.6,'F','b'),(20,2,'P'),(99,2)])
    q=R(4,1);q.rinceau(20,-4.6,64-6,4.6,3,'P',1.0);q.rinceau(70,-4.6,108,4.6,3,'P',1.0,-1)
    for k in range(4):
        g=R(4,4);g.z[:]=-9;g.rinceau(20,6.9,57,16.1,3,'P',1.05);g.rinceau(71,6.9,108,16.1,3,'P',1.05,-1);g.fleur(64,11.5,5.4,6,3,'P');g.fleur(11.5,11.5,6.6,8,3,'P');Z=np.rot90(g.z,k);r.z=np.where(Z>-8,np.maximum(Z,r.z),r.z)
    e=np.hypot(r.x-64,r.y-64);r.profil(np.where(e<31,31-e,-1),[(0,2,'P'),(1,4.6,'P','b'),(4,2.4,'P'),(12.5,2.4,'F'),(13.5,4,'F','b'),(15,2.6,'P'),(99,2.6)])
    for a in range(16): t=a*pi/8;r.feuille(64+cos(t)*18,64+sin(t)*18,9,t,.28,2.4,'P')
    r.fleur(64,64,13,8,2.6,'P');r.fleur(64,64,7.4,8,5.4,'P','F',pi/8)
    for sx in(-1,1):
        for sy in(-1,1):
            t=atan2(sy,sx);c=(64+sx*36,64+sy*36)
            for e in(-1.2,-.6,0,.6,1.2): r.feuille(*c,11-abs(e)*2.4,t+pi*0+e*.9,.24,2,'P',-e*.25)
            r.boule(*c,2,2,3,'F')
    return r
def planches():
    r=R(1,1);u=r.x%8;r.pose(r.x>-1,3-1.6*np.clip(1-np.minimum(u,8-u)/.8,0,1),'D');return r
def poutre_r():    # dessous de poutre : cannelures et rosaces
    r=R(1,1);r.profil(np.minimum(r.y,32-r.y),[(0,3,'P'),(2,5,'P','d'),(5,3.4,'F','b'),(6.4,2.4,'P'),(99,2.4)]);r.fleur(16,16,6.4,8,2.4,'P','F')
    for e in(-1,1): r.jonc([(16+e*9,16),(16+e*16,16)],1.4,2.4,'P')
    return r
# ---- arches : panneau perce, moulure qui suit la courbe, ecoincons sculptes
def ouv(genre,X,Y,W,H):
    cx=W/2;b=W/2-5
    if genre=='Plein cintre': ys=H-7-b;return (np.abs(X-cx)<b)&((Y<ys)|(np.hypot(X-cx,Y-ys)<b))
    if genre=='Brisée': q=b*1.45;ys=H-7-sqrt(q*q-(q-b)**2);return (np.abs(X-cx)<b)&((Y<ys)|((np.abs(X-cx)+q-b)**2+(Y-ys)**2<q*q))
    if genre=='Anse de panier': ry=b*.52;ys=H-7-ry;return (np.abs(X-cx)<b)&((Y<ys)|((np.abs((X-cx)/b))**2.3+(np.abs(Y-ys)/ry)**2.3<1))
    if genre=='Accolade': ys=H-5-b*.95;t=np.abs(X-cx)/b;c=np.where(t>.45,np.sqrt(np.clip(1-((t-.45)/.55)**2,0,1))*.52,.52+.43*(1-t/.45)**1.9);return (t<1)&(Y<ys+c*b)
    if genre=='Trilobée':
        q=b*.62;ys=H-7-b*1.12;O=(np.abs(X-cx)<b-1)&(Y<ys)
        for x,y in((-b*.40,b*.16),(b*.40,b*.16),(0,b*.52)): O|=np.hypot(X-cx-x,Y-ys-y)<(q-1 if x else b*.60)
        return O&(np.abs(X-cx)<b)
def arche_r(w,h,genre):
    r=R(w,h);W,H=w*32,h*32;O=ouv(genre,r.x,r.y,W,H);r.ouvre(O,[(0,4,'P'),(1.2,7,'P','d'),(3.6,5.4,'F','b'),(4.8,4.6,'P'),(5,4.6,'P','c'),(7.5,7.4,'P','d'),(9.6,6,'P'),(10.4,3.2,'D'),(99,3.2)]);r.t=O;pl=(r.y>H-7);c=r.dcadre(0,-99,W,H);E=~O&(r.de>10);r.profil(np.where(~O,np.where(c<6,c,-1),-1),[(0,6.6,'P'),(3.4,6.6,'P'),(4.2,5.4,'F','b'),(5.4,3.4,'D')])
    d=cv2.distanceTransform(((~O)&(r.de>11)&(c>6)).astype(np.uint8),cv2.DIST_L2,5)/S
    for e in(-1,1):      # volutes : la plus grande au plus large, puis de plus petites dans les pointes
        S_=np.where(e*(r.x-W/2)>0,d,0);pr=None
        for num in range(5):
            j=np.unravel_index(S_.argmax(),S_.shape);R_=float(S_[j])
            if R_<2.6: break
            x,y=float(r.x[j]),float(r.y[j]);t=np.linspace(0,1,40);sg=e*(1 if num%2==0 else -1);ra=R_*.98*(1-.78*t);an=(pi/2+e*.2 if pr is None else atan2(pr[1]-y,pr[0]-x))-sg*t*7.;r.jonc(np.stack([x+ra*np.cos(an),y+ra*np.sin(an)],1),max(.8,min(1.6,R_*.13)),3.2,'F',.7);r.fleur(x,y,R_*.44,6,3.4,'F')
            for k in((4,11,18) if R_>5 else (8,)): v=(cos(an[k]),sin(an[k]));r.feuille(x+ra[k]*v[0]*.9,y+ra[k]*v[1]*.9,R_*.8,an[k]-sg*.9,.27,3.2,'F',sg*.3)
            pr=(x,y);S_=np.where(np.hypot(r.x-x,r.y-y)<R_*1.75,0,S_);S_=np.where(np.abs(r.x-x)>R_*0,S_,S_)
    return r
def planche_v():
    P,D,F=M_('t_p'),M_('t_d'),M_('ore');CR_=TX['creme'];L=[]
    A=lambda n,r,p=P,d=D,f=F:L.append((n,*r.rendre(p,d,f)))
    A('v1',verriere(5,6,'losanges'));A('v2',verriere(5,6,'art'),CR_,CR_);A('ev',eventail(8));A('cais',plaf_caisson());A('plat',plaf_platre(),AP['blanc_veine']*0+np.array((206,196,172)),None,F)
    for g_ in('Plein cintre','Brisée','Anse de panier','Accolade','Trilobée'): A(g_,arche_r(4,3 if g_!='Anse de panier' else 2,g_))
    A('jamb',ch_jamb(3),AP['rose_brun'],AP['bordeaux']);A('mont',enc_mont(2));A('plac',placard_r(2))
    W=Image.new('RGB',(1900,1900),(222,217,206));x=y=20;hm=0
    for n_,a,m in L:
        i=Image.fromarray(np.dstack([a,(m*255).astype('uint8')]));i=i.resize((i.width*3,i.height*3),0)
        if x+i.width>1880: x=20;y+=hm+20;hm=0
        W.paste(i,(x,y),i);x+=i.width+16;hm=max(hm,i.height)
    W.save('/tmp/e/f/RV.png')
if __name__=='__main__':
    if 'v' in sys.argv: planche_v();sys.exit()
    P,D,F,B=M_('t_p'),M_('t_d'),M_('ore'),AP['rose_brun'];L=[]
    A=lambda n,r,p=P,d=D,f=F:L.append((n,*r.rendre(p,d,f)))
    A('jambage',ch_jamb(3),B,AP['noir_veine'] if 'noir_veine' in AP else B);A('linteau',ch_lint(3),B,B);A('foyer',foyer(3,2));A('trumeau',trum(3,3));A('montant',enc_mont(2));A('angle',enc_ang());A('linteau enc',enc_lint(2));A('livres',livres_r(3,3));A('placard',placard_r(2));A('pilastre',pilastre_r(4));A('corniche',corn_r(3));A('rideau',rideau_r(1,3,'bordeaux'));A('retenu',rideau_r(2,5,'bordeaux',True));A('lambr',lambr_r(3,'bordeaux'));A('plaque',plaque());A('tab',tablette(2))
    print(list(AP)[:60]);W=Image.new('RGB',(1900,1500),(222,217,206));x=y=20;hm=0
    for n_,a,m in L:
        i=Image.fromarray(np.dstack([a,(m*255).astype('uint8')]));i=i.resize((i.width*4,i.height*4),0)
        if x+i.width>1880: x=20;y+=hm+20;hm=0
        W.paste(i,(x,y),i);x+=i.width+16;hm=max(hm,i.height)
    W.save('/tmp/e/f/RA.png')
