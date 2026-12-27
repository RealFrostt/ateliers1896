"""tapis persans, 32 pixels par bloc. Dessins originaux : on dessine un quart, puis on le replie."""
import numpy as np,cv2
from math import pi,cos,sin,atan2,hypot
# roles : 0 champ 1 champ ombre 2 bordure 3 ivoire 4 accent 5 accent clair 6 or 7 feuille 8 contour 9 bordure ombre
PAL={'Rouge et bleu nuit':'#8c2f2a #6f2320 #222c45 #dccba4 #b5503a #6f8fa3 #c39a4e #5d6f4a #1d1a1c #182036',
'Bleu nuit et rouge':'#27355a #1d2848 #7e2b29 #dccba4 #b04a38 #86a5b5 #c39a4e #6b7d57 #17171d #64211f',
'Ivoire et rouge':'#d8c7a0 #c3b088 #83302b #efe2c2 #a8432f #5f7f92 #b98e44 #66774f #33262a #69241f',
'Vert et or':'#3b5642 #2d4434 #5d2a26 #dccba4 #a7593a #8fae9a #c7a052 #86965a #171d19 #481f1c',
'Bordeaux et ocre':'#5c1f2a #481720 #b08a4c #e0cfa6 #a5503a #7d97a0 #cda75a #73804f #1f1216 #96733c',
'Turquoise et ivoire':'#3a7076 #2c595f #d2c198 #ece0c0 #a34a36 #22404f #c29a50 #5f7a4c #15262a #b9a67c',
'Noir et or':'#262327 #1b191c #6b2a28 #d8c69c #a9502f #7f8f95 #c69c4c #6f7a4e #0e0d0f #531f1e',
'Rose ancien et gris':'#a8716a #925d58 #4b5561 #e0d2b4 #7e3532 #9fb0b4 #b9955a #75805f #2b2528 #3b444f'}
def pal(n): return np.array([[int(h[i:i+2],16) for i in(1,3,5)] for h in PAL[n].split()],float)
def poly(c,p,k): cv2.fillPoly(c,[np.round(np.array(p,float)).astype(np.int32)],int(k))
def trait(c,p,k,e=1): cv2.polylines(c,[np.round(np.array(p,float)).astype(np.int32)],False,int(k),e)
def cercle(x,y,r,n=0,a=0,ph=0,m=48): return [(x+r*(1+a*cos(n*t+ph))*cos(t),y+r*(1+a*cos(n*t+ph))*sin(t)) for t in np.arange(m)*2*pi/m]
def rosette(c,x,y,r,p1=3,p2=4,co=6,n=8):
    poly(c,cercle(x,y,r+1,n,.13),8);poly(c,cercle(x,y,r,n,.13),p1)
    if r>4: poly(c,cercle(x,y,r*.62,n,.16,pi),p2)
    poly(c,cercle(x,y,max(1,r*.28)),co)
def tourner(p,x,y,a): return [(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in p]
def feuille(c,x,y,l,a,k=7,g=.30,courbe=.25):
    o=[(l*t,-l*g*sin(pi*t)**.8+l*courbe*t*t) for t in np.linspace(0,1,8)];q=[(l*t,l*g*sin(pi*t)**.8+l*courbe*t*t) for t in np.linspace(1,0,8)];poly(c,tourner(o+q,x,y,a),k)
def palmette(c,x,y,r,a,p1=4,p2=3,co=6):
    """fleur vue de profil, ouverte vers a"""
    ev=lambda s,n=7,d=.16:[(s*(1+d*abs(sin(n*t/2+pi/2)))*cos(t)*1.05,s*(1+d*abs(sin(n*t/2+pi/2)))*sin(t)) for t in np.linspace(-1.9,1.9,34)]+[(-s*.75,0)]
    for e in(-1,1): feuille(c,x-r*.5*cos(a),y-r*.5*sin(a),r*1.35,a+e*2.0,7,.24,.3*e)
    poly(c,tourner([(u*1.0,v) for u,v in ev(r+1)],x,y,a),8);poly(c,tourner(ev(r),x,y,a),p1);poly(c,tourner(ev(r*.68,5),x,y,a),p2);poly(c,tourner(ev(r*.38,3),x,y,a),co)
def rinceau(c,p,k,pas=9,l=5,kf=7,dep=4):
    p=np.array(p,float);trait(c,p,k);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];i=0
    for d in np.arange(dep,s[-1]-2,pas):
        j=min(len(p)-2,np.searchsorted(s,d));t=atan2(*(p[j+1]-p[j])[::-1]);e=1 if i%2 else -1;feuille(c,p[j][0],p[j][1],l,t+e*.9,kf,.28,.25*e);i+=1
def bz(*q,n=24): q=np.array(q,float).reshape(4,2);t=np.linspace(0,1,n)[:,None];return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
def replier(q,W,H):
    """q : quart haut gauche, axes compris"""
    h=np.concatenate([q[:,:W//2],q[:,:W//2][:,::-1]],1);return np.concatenate([h[:H//2],h[:H//2][::-1]],0)
# ---------- champs, qui se repetent tous les 2 blocs (64 pixels)
def ch_rinceaux():
    c=np.zeros((64,64),np.uint8);q=np.zeros((33,33),np.uint8)
    rinceau(q,bz(0,0,14,2,20,10,16,18),6,8,5);rinceau(q,bz(32,32,18,30,12,22,16,14),6,8,5);trait(q,bz(16,16,24,16,28,8,32,0),6);trait(q,bz(16,16,8,16,4,24,0,32),6)
    feuille(q,24,12,6,-.5,5);feuille(q,8,22,6,2.4,5);rosette(q,16,16,4,3,4,6,6);c=replier(q,64,64)
    def tore(f):
        g=np.full((192,192),255,np.uint8);[f(g,64+64*i,64+64*j) for i in(-1,0,1,2) for j in(-1,0,1,2)];m=g[64:128,64:128];return np.where(m<255,m,0)|0,m<255
    for f in(lambda g,x,y:rosette(g,x,y,9,4,3,6,8),lambda g,x,y:rosette(g,x+32,y+32,8,3,5,4,8),lambda g,x,y:(palmette(g,x+32,y+3,6,-pi/2,5,3,4),palmette(g,x+32,y-3,6,pi/2,5,3,4)) and None,lambda g,x,y:(palmette(g,x+3,y+32,6,pi,4,3,6),palmette(g,x-3,y+32,6,0,4,3,6)) and None):
        v,m=tore(f);c=np.where(m,v,c)
    return c.astype(np.uint8)
def ch_herati():
    g=np.full((192,192),255,np.uint8)
    for i in range(-1,4):
        for j in range(-1,4):
            for a,b in((0,0),(32,32)):
                X,Y=64*i+a,64*j+b
                for t in range(4):          # tiges qui relient les fleurs
                    q=t*pi/2+pi/4;trait(g,tourner(bz(10,0,18,7,26,-7,35.3,0),X,Y,q),6)
    for i in range(-1,4):
        for j in range(-1,4):
            for a,b in((0,0),(32,32)):
                X,Y=64*i+a,64*j+b
                for t in range(4):          # longues feuilles courbes autour du losange
                    q=t*pi/2+pi/4;x,y=X+14.5*cos(q),Y+14.5*sin(q);o=[(-9,4),(-5,-1.5),(0,-3.6),(5,-1.5),(9,4),(4.5,2.2),(0,1.0),(-4.5,2.2)];poly(g,tourner([(u*1.15,v*1.3) for u,v in o],x,y,q+pi/2),8);poly(g,tourner(o,x,y,q+pi/2),7 if t%2 else 5)
                trait(g,[(X,Y-10),(X+10,Y),(X,Y+10),(X-10,Y),(X,Y-10)],6);rosette(g,X,Y,6.5,3 if a==0 else 4,4 if a==0 else 3,6,8)
                for t in range(4): palmette(g,X+13*cos(t*pi/2),Y+13*sin(t*pi/2),3,t*pi/2,4 if a==0 else 3,3 if a==0 else 4,6)
    for i in range(-1,4):
        for j in range(-1,4):
            for a,b in((32,0),(0,32)): rosette(g,64*i+a,64*j+b,4.4,5,3,6,6)
    m=g[64:128,64:128];return np.where(m<255,m,0).astype(np.uint8)
def boteh(c,x,y,s,mir=1):
    f=lambda k:[(x+mir*k*u,y+k*v) for u,v in [*bz(0,10,-9,10,-9,-1,-3,-5),*bz(-3,-5,1,-8,4,-8,5,-12),*bz(5,-12,10,-7,4,-4,6,1),*bz(6,1,8,6,5,10,0,10)]]
    poly(c,f(s*1.12),8);poly(c,f(s),3);poly(c,[(a,b+s*1.2) for a,b in f(s*.66)],4);rosette(c,x-mir*s*.6,y+s*3.6,2.6*s,5,3,6,6)
def ch_boteh():
    g=np.full((192,192),255,np.uint8)
    for i in range(-1,7):
        for j in range(-1,7):
            x,y=32*i+16,32*j+16;trait(g,bz(x+16,y-16,x+24,y-6,x+8,y+6,x+16,y+16),6)
    for i in range(-1,7):
        for j in range(-1,7):
            x,y=32*i+16,32*j+16;boteh(g,x,y+1,1.12,1 if (i+j)%2 else -1)
            for e in(-1,1): feuille(g,x+16,y+17,8,-pi/2+e*.95,7,.3,.2*e);feuille(g,x+16,y+16,6,pi/2+e*.9,5,.3,.2*e)
            rosette(g,x+16,y+16,3.6,3 if j%2 else 5,4,6,6)
    m=g[64:128,64:128];return np.where(m<255,m,0).astype(np.uint8)
def ch_jardin():
    c=np.zeros((64,64),np.uint8)
    for i in(0,1):
        for j in(0,1):
            x,y=32*i,32*j;c[y:y+32,x:x+32]=2 if (i+j)%2 else 0;x+=16;y+=16
            if (i+j)%2==0:
                trait(c,[(x,y+11),(x,y-6)],6)
                for k,h in enumerate((7,2,-3)):
                    for e in(-1,1): feuille(c,x,y+h,9-2*k,-pi/2+e*1.05,7 if k%2 else 5,.28,.25*e)
                rosette(c,x,y-7,4,3,4,6,6)
                for e in(-1,1): rosette(c,x+e*8,y-6,2.4,4,3,6,5);rosette(c,x+e*8,y+8,2.4,3,4,6,5)
            else:
                poly(c,cercle(x,y,11,4,.22),8);poly(c,cercle(x,y,10,4,.22),4);rosette(c,x,y,6,3,5,6,8)
                for t in range(4): rosette(c,x+11.5*cos(t*pi/2+pi/4)*1.0,y+11.5*sin(t*pi/2+pi/4),2,3,4,6,4)
    for k in(0,32): c[k:k+2]=6;c[:,k:k+2]=6;c[(k-1)%64]=8;c[:,(k-1)%64]=8;c[k+2]=8;c[:,k+2]=8
    return c
def ch_geo():
    g=np.full((192,192),255,np.uint8);o=lambda r,f=.42:[(sx*r,y*r) for sx,y in((1,-f),(1,f),(f,1),(-f,1),(-1,f),(-1,-f),(-f,-1),(f,-1))]
    for i in range(-1,4):
        for j in range(-1,4):
            for a,b,t in((0,0,0),(32,32,1)):
                X,Y=64*i+a,64*j+b;P=lambda r:[(X+u,Y+v) for u,v in o(r)]
                for e in range(8):          # crochets
                    q=e*pi/4;R=23 if not t else 17;trait(g,tourner([(R-6,-3),(R,-3),(R,1),(R-3,1)],X,Y,q),6 if not t else 5)
                R=19 if not t else 13
                poly(g,P(R+1),8);poly(g,P(R),2 if not t else 3);poly(g,P(R-3),8);poly(g,P(R-4),3 if not t else 4)
                if not t: poly(g,P(R-7),8);poly(g,P(R-8),4)
                L=7.5 if not t else 6
                for e in range(4): poly(g,tourner([(0,-2),(L*.7,-L*.5),(L*1.3,0),(L*.7,L*.5),(0,2)],X,Y,e*pi/2),6 if not t else 3)
                cv2.rectangle(g,(X-3,Y-3),(X+2,Y+2),8,-1);cv2.rectangle(g,(X-2,Y-2),(X+1,Y+1),5,-1)
            for a,b in((32,0),(0,32)):
                X,Y=64*i+a,64*j+b
                for r,k in((10,8),(9,5),(6,8),(5,3),(2,4)): poly(g,[(X,Y-r),(X+r,Y),(X,Y+r),(X-r,Y)],k)
                for e in range(4): q=e*pi/2+pi/4;cv2.rectangle(g,(int(X+11*cos(q))-1,int(Y+11*sin(q))-1),(int(X+11*cos(q))+1,int(Y+11*sin(q))+1),6,-1)
    m=g[64:128,64:128];return np.where(m<255,m,0).astype(np.uint8)
CH={'rinceaux':ch_rinceaux,'herati':ch_herati,'boteh':ch_boteh,'jardin':ch_jardin,'geometrique':ch_geo}
# ---------- bordure d'un bloc : v = distance au bord, u le long
def bordure(kind=0):
    """renvoie (bord 32x32, angle 32x32), le bord exterieur en haut ; l'angle a l'exterieur en haut et a gauche"""
    def bandes(c,d):
        for a,b,k in((0,2,1),(2,3,8),(3,7,4 if kind!=1 else 5),(7,8,8),(8,25,2),(25,26,8),(26,29,6 if kind!=2 else 3),(29,30,8),(30,32,1)): c[(d>=a)&(d<b)]=k
    y,x=np.mgrid[:32,:32];b=np.zeros((32,32),np.uint8);bandes(b,y);a=np.zeros((32,32),np.uint8);bandes(a,np.minimum(x,y))
    for t in range(0,32,4): b[4:6,t+1:t+3]=3;b[27,t+1:t+3]=8
    for t in range(4,32,4):
        a[4:6,t+1:t+3]=3;a[t+1:t+3,4:6]=3
        if t>=28: a[27,t+1:t+3]=8;a[t+1:t+3,27]=8
    w=np.full((32,160),255,np.uint8)
    for i in range(5):
        X=32*i
        if kind==2:
            z=[(X+16,9),(X+24,16.5),(X+16,24),(X+8,16.5)];poly(w,z,8);poly(w,[(X+16,10),(X+23,16.5),(X+16,23),(X+9,16.5)],4);poly(w,[(X+16,13),(X+20,16.5),(X+16,20),(X+12,16.5)],3);w[16:18,X+15:X+18]=6
            for e in(-1,1): poly(w,[(X,16.5-e*7.5),(X+5,16.5-e*3),(X,16.5+e*1),(X-5,16.5-e*3)],5)
            continue
        trait(w,[(X+t,16.5+5*sin(2*pi*t/32)) for t in range(33)],6)
        for t,e in((5,1),(11,-1),(21,1),(27,-1)): feuille(w,X+t,16.5+5*sin(2*pi*t/32),6,(e*.9 if t<16 else pi+e*.9),7,.3,.2)
        if kind==0: palmette(w,X+16,17.5,5.6,-pi/2,4,3,6);rosette(w,X,16.5,4.4,3,5,6,6);rosette(w,X+32,16.5,4.4,3,5,6,6)
        else: rosette(w,X+16,16.5,6,3,4,6,8);rosette(w,X,16.5,3.6,5,3,6,5);rosette(w,X+32,16.5,3.6,5,3,6,5)
    m=w[:,64:96];M=(m<255)&(y>=8)&(y<25);b=np.where(M,m,b)
    q=np.full((32,32),255,np.uint8)
    if kind==2:
        poly(q,[(16,9),(24,16.5),(16,24),(8,16.5)],8);poly(q,[(16,10),(23,16.5),(16,23),(9,16.5)],5);poly(q,[(16,13),(20,16.5),(16,20),(12,16.5)],3)
    else:
        trait(q,[(16.5,17),(24,21),(32,16.5)],6);trait(q,[(17,16.5),(21,24),(16.5,32)],6);feuille(q,24,20,6,-1.0,7);feuille(q,20,24,6,2.4,7)
        if kind==0: palmette(q,16.5,16.5,6.2,-3*pi/4,4,3,6);rosette(q,32,16.5,4.4,3,5,6,6);rosette(q,16.5,32,4.4,3,5,6,6)
        else: rosette(q,16.5,16.5,7,3,4,6,8);rosette(q,32,16.5,3.6,5,3,6,5);rosette(q,16.5,32,3.6,5,3,6,5)
    d=np.minimum(x,y);M=(q<255)&(d>=8)&(d<25);return b,np.where(M,q,a).astype(np.uint8)
# ---------- medaillon de n blocs, et ecoincons
def medaillon(w,h=None):
    h=h or w;W,H=w*32,h*32;c=np.full((H,W),255,np.uint8);x,y=W/2-.5,H/2-.5;R=min(W,H)*.5;kx,ky=W/min(W,H),H/min(W,H)
    pend=(max(W,H)/min(W,H)>1.2)
    E=lambda r,n,a,ph=0:[(x+(u-x)*1,y+(v-y)*1) for u,v in cercle(x,y,r,n,a,ph,192)]
    r=R*(.80 if not pend else .92)
    for t in range(4):       # pendentifs sur les axes
        a=t*pi/2;L=R*(1.0) if not pend else (max(W,H)/2 if (t%2==0)==(W>H) else 0)
        if L<r: continue
        l=L-r*.80;f=lambda s:tourner([(r*.80+l*q,s*l*.42*sin(pi*q**.75)*(1 if e else -1)) for e in(0,1) for q in (np.linspace(0,1,14) if e else np.linspace(1,0,14))],x,y,a)
        poly(c,f(1.25),8);poly(c,f(1.0),4);poly(c,f(.55),3)
    poly(c,E(r,16,.045),8);poly(c,E(r-1.2,16,.045),6);poly(c,E(r-3,16,.045),8);poly(c,E(r-4,16,.045),2)
    s=r-4
    for t in range(16): a=t*pi/8;palmette(c,x+s*.80*cos(a),y+s*.80*sin(a),max(2.6,s*.115),a,4 if t%2 else 5,3,6)
    trait(c,E(s*.66,16,.05,pi)+E(s*.66,16,.05,pi)[:1],6)
    poly(c,E(s*.60,8,.09),8);poly(c,E(s*.575,8,.09),3)
    for t in range(8): a=t*pi/4+pi/8;feuille(c,x+s*.24*cos(a),y+s*.24*sin(a),s*.30,a,7,.24,0);a+=pi/8;rosette(c,x+s*.43*cos(a),y+s*.43*sin(a),max(1.6,s*.075),4,3,6,5)
    poly(c,E(s*.30,8,.12,pi),8);poly(c,E(s*.28,8,.12,pi),4);rosette(c,x,y,s*.17,3,2,6,8);return c
def ecoincon(n):
    """coin haut gauche du champ"""
    W=n*32;c=np.full((W,W),255,np.uint8);m=medaillon(2*n)[W:,W:];y,x=np.mgrid[:W,:W];t=np.arctan2(y,x);r=np.hypot(x,y);q=W*.93*(1+.05*np.cos(12*t))
    c[r<q]=8;c[r<q-1.2]=6;c[r<q-3]=8;c[r<q-4]=2;d=np.full((W,W),255,np.uint8)
    for k in range(5): a=(k+.5)*pi/10;palmette(d,W*.72*cos(a),W*.72*sin(a),W*.085,a,4 if k%2 else 5,3,6)
    for k in range(3): a=(k+.5)*pi/6;feuille(d,W*.28*cos(a),W*.28*sin(a),W*.28,a,7,.25,0)
    rosette(d,0,0,W*.24,3,4,6,12);return np.where((d<255)&(r<q-5),d,c)
def tapis(w,h,champ='rinceaux',bord=0,med=0,eco=0,medh=None):
    c=np.zeros((h*32,w*32),np.uint8);f=CH[champ]();H,W=h*32-64,w*32-64;oy,ox=(H//2)%64,(W//2)%64;yy,xx=np.mgrid[:H,:W];F=f[(yy-oy)%64,(xx-ox)%64]
    if eco:
        e=ecoincon(eco);n=eco*32
        for fy in(0,1):
            for fx in(0,1):
                q=e[::-1 if fy else 1,::-1 if fx else 1];s=np.s_[H-n:H,] if fy else np.s_[:n,];S=(slice(H-n,H) if fy else slice(0,n),slice(W-n,W) if fx else slice(0,n));F[S]=np.where(q<255,q,F[S])
    if med:
        m=medaillon(med,medh);a,b=m.shape;y0,x0=(H-a)//2,(W-b)//2;F[y0:y0+a,x0:x0+b]=np.where(m<255,m,F[y0:y0+a,x0:x0+b])
    c[32:-32,32:-32]=F;b,a=bordure(bord)
    for i in range(1,w-1): c[:32,i*32:i*32+32]=b;c[-32:,i*32:i*32+32]=b[::-1]
    for j in range(1,h-1): c[j*32:j*32+32,:32]=b.T;c[j*32:j*32+32,-32:]=b.T[:,::-1]
    c[:32,:32]=a;c[:32,-32:]=a[:,::-1];c[-32:,:32]=a[::-1];c[-32:,-32:]=a[::-1,::-1];return c
_r=np.random.default_rng(3)
def teindre(c,p,usure=1):
    """noeuds, et abrash : la laine change un peu de ton d'une rangee a l'autre"""
    P=pal(p);a=P[c];H,W=c.shape;n=_r.normal(0,.035,(H,W));y=np.arange(H)[:,None];x=np.arange(W)[None];t=1+n+.022*np.where((x+y)%2,1,-1);ab=np.repeat(_r.normal(0,.030,H//5+1),5)[:H][:,None]
    a=a*.93+a.mean(2,keepdims=True)*.07;return np.clip(a*(t+ab*usure)[...,None],0,255).astype('uint8')
if __name__=='__main__':
    from PIL import Image,ImageDraw,ImageFont
    P_=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
    L=[('Médaillon, rinceaux','Rouge et bleu nuit',(11,8,'rinceaux',0,5,2)),('Médaillon, herati','Bleu nuit et rouge',(11,8,'herati',1,5,2)),('Semis herati','Ivoire et rouge',(11,8,'herati',0,0,0)),
       ('Palmes (boteh)','Vert et or',(11,8,'boteh',1,0,0)),('Jardin','Turquoise et ivoire',(12,8,'jardin',0,0,0)),('Géométrique','Bordeaux et ocre',(12,8,'geometrique',2,0,0))]
    W=Image.new('RGB',(1900,1130),(222,217,206));d=ImageDraw.Draw(W)
    for k,(t,p,a) in enumerate(L):
        i=Image.fromarray(teindre(tapis(*a),p));e=600/i.width;i=i.resize((600,int(i.height*e)),Image.LANCZOS if 0 else 1);x,y=25+k%3*625,50+k//3*545;W.paste(i,(x,y));d.text((x,y-34),f'{t}, {p.lower()}',font=P_(20),fill=(40,34,30))
    W.save('T1.png')
