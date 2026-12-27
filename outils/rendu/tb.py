"""tapis d'apparat : dessin vectoriel d'un quart, tres dense, reduit a 32 pixels par bloc. Dessins originaux."""
import numpy as np,cv2
from math import pi,cos,sin,atan2,hypot
K=8           # finesse du dessin : 8 points par pixel final
NIV=0         # 0 tres dense, 1 equilibre, 2 plus simple
ECH=(1,1.55,2.0);VMIN=(1.35,2.5,2.9);VMAR=(1.0,1.5,1.7);FMIN=(1.0,1.8,2.1);FMAR=(.75,.95,1.1)
#            champ    champ+   contour  bordure  creme    or       brun     rouille  rose
COUL={'Bordeaux et noir':'#5d1219 #6b1a1f #2a0a0c #17110f #dcc596 #b48746 #704a28 #94402c #b9835a',
'Vert sapin et noir':'#24382c #2d4435 #101b14 #15120f #d8c598 #b18a4b #6a4d2c #8c4a30 #a8906a',
'Bleu nuit et bordeaux':'#1c2740 #24314e #0c111d #4e1219 #d9c69c #b38b4e #6c4e2f #93452f #a3937c',
'Brun tabac et noir':'#4a2e1f #573726 #1f120b #17110e #dcc79b #b88c4c #7a532e #8f3f2a #b58c62',
'Ivoire et bordeaux':'#cdb88c #d8c59b #6e4f2f #551219 #efe0ba #a4763a #6b4727 #8a2f26 #a87f50',
'Sarcelle et brun':'#1f4346 #285154 #0d2123 #2a1a12 #dac8a0 #b58d50 #6d5031 #95492f #9c9c84'}
def hx(s): return [tuple(int(h[i:i+2],16) for i in(1,3,5)) for h in s.split()]
CH,CP,NO,BO,CR,OR,BR,RO,RS=range(9)
class T:
    def __init__(s,w,h,c,fond=CH,ox=0,oy=0):
        s.c=c;s.w,s.h=w,h;s.ox,s.oy=ox,oy;s.a=np.zeros((h*K,w*K,3),np.uint8);s.a[:]=c[fond];s.o=np.zeros((h*2,w*2),np.uint8)
    def q(s,p): return np.round((np.array(p,float)+(s.ox,s.oy))*K*16).astype(np.int32)
    def f(s,p,k,occ=1):
        cv2.fillPoly(s.a,[s.q(p)],s.c[k] if isinstance(k,int) else k,cv2.LINE_AA,4)
        if occ: cv2.fillPoly(s.o,[np.round((np.array(p,float)+(s.ox,s.oy))*2).astype(np.int32)],255)
    def l(s,p,k,e=.8,occ=1):
        cv2.polylines(s.a,[s.q(p)],False,s.c[k] if isinstance(k,int) else k,max(1,int(round(e*K))),cv2.LINE_AA,4)
        if occ: cv2.polylines(s.o,[np.round((np.array(p,float)+(s.ox,s.oy))*2).astype(np.int32)],False,255,2)
rot=lambda p,x,y,a:[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in p]
cer=lambda x,y,r,n=0,a=0,ph=0,m=60:[(x+r*(1+a*cos(n*t+ph))*cos(t),y+r*(1+a*cos(n*t+ph))*sin(t)) for t in np.arange(m)*2*pi/m]
def bz(*q,n=26): q=np.array(q,float).reshape(4,2);t=np.linspace(0,1,n)[:,None];return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
def petale(g,x,y,a,l,w,k,occ=1): t=np.linspace(0,1,14);v=lambda u:w*sin(pi*u**1.45)**.75 if 0<u<1 else 0;g.f(rot([(l*u,v(u)) for u in t]+[(l*u,-v(u)) for u in t[::-1]],x,y,a),k,occ)
def fleur(g,x,y,r,n=6,p=CR,c=RO,a=0,co=NO):
    for i in range(n): b=a+i*2*pi/n;g.f(cer(x+r*.60*cos(b),y+r*.60*sin(b),r*.47,m=16),co)
    for i in range(n): b=a+i*2*pi/n;g.f(cer(x+r*.58*cos(b),y+r*.58*sin(b),r*.36,m=16),p)
    g.f(cer(x,y,r*.36,m=16),c);g.f(cer(x,y,r*.17,m=12),OR)
def palm(g,x,y,r,a,p=CR,q=OR,c=RO,co=NO):
    """palmette : couronne de petales pointus, eventail interieur, coeur, deux crosses a la base"""
    for e in(-1,1):
        t=np.linspace(0,1,16);b=[(-r*.55-r*.35*sin(pi*u),e*(r*.15+r*1.0*u-r*.30*u*u)) for u in t];g.l(rot(b,x,y,a),q,r*.13+.35);petale(g,*rot([(-r*.30,e*r*.75)],x,y,a)[0],a+e*.75,r*.75,r*.15,q)
    N=7
    for i in range(N): b=-1.62+3.24*i/(N-1);petale(g,x-r*.25*cos(a),y-r*.25*sin(a),a+b,r*(1.32-.20*abs(b)),r*.36,co)
    for i in sorted(range(N),key=lambda i:-abs(i-3)): b=-1.62+3.24*i/(N-1);petale(g,x-r*.25*cos(a),y-r*.25*sin(a),a+b,r*(1.22-.20*abs(b)),r*.27,p if i%2 else q)
    for i in (0,4,1,3,2): b=-1.1+2.2*i/4;petale(g,x-r*.30*cos(a),y-r*.30*sin(a),a+b,r*.86,r*.21,co);petale(g,x-r*.30*cos(a),y-r*.30*sin(a),a+b,r*.78,r*.15,c if i%2==0 else q)
    g.f(cer(x-r*.26*cos(a),y-r*.26*sin(a),r*.24,m=16),co);g.f(cer(x-r*.26*cos(a),y-r*.26*sin(a),r*.17,m=16),p)
def saz(g,p,w,k1=OR,k2=CR,co=NO):
    """longue feuille courbe, bord dentele, moitie claire moitie sombre"""
    p=np.array(p,float);n=len(p);d=np.gradient(p,axis=0);d/=np.hypot(*d.T)[:,None];N=np.stack([-d[:,1],d[:,0]],1);t=np.linspace(0,1,n);W=w*np.sin(pi*t**.72)**.8;dent=.78+.62*((t*8)%1);A=p+N*(W*dent)[:,None];B=p-N*(W*.62)[:,None]
    g.f(np.concatenate([p+N*(W*dent+.55)[:,None],(p-N*(W*.62+.55)[:,None])[::-1]]),co);g.f(np.concatenate([A,p[::-1]]),k1);g.f(np.concatenate([p,B[::-1]]),k2);g.l(p[2:-1],BR,.45)
def feuil(g,x,y,a,l,k=OR,occ=1): t=np.linspace(0,1,9);g.f(rot([(l*u,l*.24*sin(pi*u)+l*.22*u*u) for u in t]+[(l*u,-l*.10*sin(pi*u)+l*.22*u*u) for u in t[::-1]],x,y,a),k,occ)
def tige(g,p,k=BR,pas=5.5,l=3.6,e=.75,kf=(OR,RS,CR)):
    p=np.array(p,float);g.l(p,k,e);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    for i,d in enumerate(np.arange(pas*.6,s[-1]-1,pas)): j=min(len(p)-2,np.searchsorted(s,d));t=atan2(p[j+1][1]-p[j][1],p[j+1][0]-p[j][0]);feuil(g,p[j][0],p[j][1],t+(1 if i%2 else -1)*.85,l,kf[i%3])
def spirale(x,y,R,a,s,tours=1.35,n=60): t=np.linspace(0,1,n);r=R*(1-.80*t);return np.stack([x+r*np.cos(a+s*t*tours*2*pi),y+r*np.sin(a+s*t*tours*2*pi)],1)
def vides(g,masque,rmin,rmax,nb,poser,marge=.6,rng=None):
    """remplit le plus grand vide, encore et encore"""
    for i in range(nb):
        o=np.pad((g.o==0)&(masque>0),1).astype(np.uint8);d=cv2.distanceTransform(o,cv2.DIST_L2,5)[1:-1,1:-1]/2;y,x=np.unravel_index(d.argmax(),d.shape);r=d[y,x]-marge
        if r<rmin: break
        r=min(r,rmax);poser(x/2-g.ox,y/2-g.oy,r,i)
def brin(g,rng):
    def f(x,y,r,i):
        a=rng.uniform(0,2*pi)
        if r>4.6: palm(g,x,y,r*.72,a,CR if i%2 else RS,OR,RO)
        elif r>2.6:
            fleur(g,x,y,r*.74,5+i%2,(CR,RS,OR)[i%3],RO,a)
            for e in range(2): feuil(g,x+r*.5*cos(a+e*3),y+r*.5*sin(a+e*3),a+e*3,r*.85,OR if i%2 else BR)
        elif r>1.5: fleur(g,x,y,r*.95,5,(CR,OR,RS)[i%3],RO,a)
        else: feuil(g,x-r*cos(a),y-r*sin(a),a,r*2.0,(OR,BR,RS)[i%3])
    return f
def contour(cx,cy,rx,ry,n=8,a=.10,m=360):
    """cartouche a lobes ronds, deux tailles de lobes ; les lobes des axes sont plus grands"""
    o=[]
    for t in np.linspace(0,2*pi,m,endpoint=False):
        u=t*n/(2*pi);f=abs(((u+.5)%1)-.5)*2;g_=int(round(u))%2==0;k=1-a*1.25*f**2.6+(a*.55 if g_ else 0)*(1-f**2);k+=.030*abs(cos(pi*(u*3)))*(1-f)
        o.append((cx+rx*k*cos(t),cy+ry*k*sin(t)))
    return o
def remplir_forme(g,pts,seed,rmin=.9,rmax=3.4,nb=400,marge=.45):
    m=np.zeros(g.o.shape,np.uint8);cv2.fillPoly(m,[np.round((np.array(pts,float)+(g.ox,g.oy))*2).astype(np.int32)],255);m=cv2.erode(m,np.ones((4,4),np.uint8));vides(g,m,rmin,rmax,nb,brin(g,np.random.default_rng(seed)),marge)
def libre(g,pts,k):
    """peint une forme sans l'occuper : on pourra la remplir"""
    g.f(pts,k,0);cv2.fillPoly(g.o,[np.round((np.array(pts,float)+(g.ox,g.oy))*2).astype(np.int32)],0)
def medaillon(g,rx,ry,pend=True):
    if pend:
        for s,(px,py) in enumerate(((0,ry*1.42),(0,ry*1.42))):
            L=[(0,py-ry*.32),(rx*.20,py-ry*.12),(rx*.27,py),(rx*.17,py+ry*.12),(rx*.06,py+ry*.20),(0,py+ry*.34)];L+=[(-u,v) for u,v in L[::-1]];q=[(u*1.12,py+(v-py)*1.10) for u,v in L];g.f(q,OR);g.f(L,BO);palm(g,0,py-ry*.02,rx*.16,pi/2,CR,OR,RO)
    o=contour(0,0,rx,ry);g.f(o,CR);g.f(contour(0,0,rx*.965,ry*.965),OR);g.f(contour(0,0,rx*.935,ry*.935),NO);i=contour(0,0,rx*.90,ry*.90);libre(g,i,BO)
    for t in range(8): a=t*pi/4+pi/8;x,y=rx*.66*cos(a),ry*.66*sin(a);palm(g,x,y,min(rx,ry)*.135,atan2(y,x),CR if t%2 else RS,OR,RO)
    for t in range(8): a=t*pi/4;x,y=rx*.70*cos(a),ry*.70*sin(a);b=atan2(y,x);[saz(g,rot(bz(-rx*.10,e*rx*.03,-rx*.02,e*rx*.13,rx*.06,e*rx*.05,rx*.15,e*rx*.12),x,y,b),rx*.034) for e in(-1,1)]
    k=contour(0,0,rx*.40,ry*.40,8,.13);g.f(contour(0,0,rx*.445,ry*.445,8,.13),NO);g.f(k,OR);g.f(contour(0,0,rx*.35,ry*.35,8,.13),RS)
    for t in range(8): a=t*pi/4;petale(g,0,0,a,min(rx,ry)*.34,min(rx,ry)*.085,NO);petale(g,0,0,a,min(rx,ry)*.32,min(rx,ry)*.066,CR);fleur(g,rx*.26*cos(a+pi/8),ry*.26*sin(a+pi/8),min(rx,ry)*.055,5,CR,RO,a)
    fleur(g,0,0,min(rx,ry)*.15,8,CR,RO);remplir_forme(g,i,7,FMIN[NIV],min(rx,ry)*(.075+.02*NIV),marge=FMAR[NIV])
def ecoin(g,X,Y,rx,ry,k=CR):
    """coin du champ en (X,Y)"""
    def arc(f): 
        o=[]
        for t in np.linspace(0,pi/2,140): u=abs(((t*5/(pi/2))%1)-.5)*2;q=f*(1-.15*u**2.4);o.append((X-rx*q*abs(cos(t))**.80,Y-ry*q*abs(sin(t))**.80))
        return [(X,Y)]+o
    g.f(arc(1.05),NO);g.f(arc(1.025),OR);g.f(arc(.985),NO);i=arc(.955);libre(g,i,k)
    c=list(g.c);palm(g,X-rx*.27,Y-ry*.27,min(rx,ry)*.19,atan2(-ry,-rx),RO,OR,CR,BR)
    for e in(0,1):
        p=bz(X-rx*.30,Y-ry*.10,X-rx*.46,Y-ry*.02,X-rx*.52,Y-ry*.24,X-rx*.74,Y-ry*.12) if e==0 else bz(X-rx*.10,Y-ry*.30,X-rx*.02,Y-ry*.46,X-rx*.24,Y-ry*.52,X-rx*.12,Y-ry*.74);saz(g,p,min(rx,ry)*.045,OR,BR,NO)
    m=np.zeros(g.o.shape,np.uint8);cv2.fillPoly(m,[np.round((np.array(i,float)+(g.ox,g.oy))*2).astype(np.int32)],255);m=cv2.erode(m,np.ones((3,3),np.uint8));rng=np.random.default_rng(3)
    def f(x,y,r,j):
        a=rng.uniform(0,2*pi)
        if r>3.4: p=spirale(x,y,r*.95,a,1 if j%2 else -1,1.15);tige(g,p,BR if k==CR else OR,3.4,2.8,.7,(OR,BR,RO) if k==CR else (OR,CR,RS));fleur(g,p[-1][0],p[-1][1],r*.38,6,RO if k==CR else CR,OR if k==CR else RO,a,BR if k==CR else NO)
        elif r>1.7: fleur(g,x,y,r*.8,5,(RO if j%3 else OR) if k==CR else (CR if j%3 else RS),CR if k==CR else RO,a,BR)
        else: feuil(g,x-r*cos(a),y-r*sin(a),a,r*2.1,(OR,BR,RO)[j%3])
    vides(g,m,FMIN[NIV]*.9,min(rx,ry)*(.13+.03*(NIV>0)),400,f,FMAR[NIV]*.85)
def champ(w,h,c,genre,seed=1):
    """plus le niveau est simple, plus les motifs sont grands"""
    global K
    e=ECH[NIV];K0=K
    if e==1: return champ_(w,h,c,genre,seed)
    K=int(round(K0*e));w_,h_=int(round(w/e/2))*2,int(round(h/e/2))*2;a=champ_(w_,h_,c,genre,seed);K=K0;return cv2.resize(a,(w*K0,h*K0),interpolation=cv2.INTER_AREA)
def champ_(w,h,c,genre,seed=1):
    """w x h en pixels finaux ; dessine le quart bas droit, centre en (0,0), avec une marge pour les motifs a cheval"""
    W,H=w//2,h//2;mg=14;g=T(W+2*mg,H+2*mg,c,CH,mg,mg);rng=np.random.default_rng(seed);R=min(W,H)
    if genre=='medaillon': medaillon(g,R*.50,R*.56);ecoin(g,W,H,W*.60,H*.40)
    if genre=='ecoincons noirs': medaillon(g,R*.62,R*.62*min(1.45,H/W));ecoin(g,W,H,W*.62,H*.36,BO)
    if genre=='rinceaux':
        for t in range(8): a=t*pi/4+pi/8;saz(g,rot(bz(R*.17,0,R*.24,R*.07,R*.30,-R*.05,R*.40,R*.03),0,0,a),R*.026)
        for t in range(4): a=t*pi/2;L=R*.24;[g.f(rot([(L*.55,0),(L*.80,s*L*.24),(L*1.0,s*L*.22),(L*1.42,0),(L*1.02,s*L*.10),(L*.80,s*L*.12)],0,0,a),OR) for s in(-1,1)];palm(g,L*1.55*cos(a),L*1.55*sin(a),R*.085,a)
        g.f(contour(0,0,R*.20,R*.20,8,.16),NO);g.f(contour(0,0,R*.185,R*.185,8,.16),OR);g.f(contour(0,0,R*.155,R*.155,8,.16),RO);fleur(g,0,0,R*.13,8,CR,RO)
        for y,r in((H*.52,R*.15),(H*.93,R*.17)): palm(g,0,y,r,pi/2 if y<H*.8 else -pi/2,CR,OR,RO)
    m=np.zeros(g.o.shape,np.uint8);m[mg*2:(mg+H)*2,mg*2:(mg+W)*2]=255
    def vol(x,y,r,i):
        """grande volute : tige doree, palmette au coeur, deux longues feuilles en S sur le bord"""
        a=atan2(y,x)+(.6 if i%2 else 2.4);s=1 if i%2 else -1;p=spirale(x,y,r*.93,a,s,1.1);g.l(p,NO,1.7,0);tige(g,p,OR,max(4.6,r*.33),max(3.2,r*.22),.85,(OR,CR,RS));e=p[-1];palm(g,e[0],e[1],max(3.4,r*.36),atan2(p[-1][1]-p[-5][1],p[-1][0]-p[-5][0]),(CR,RS,CR)[i%3],OR,RO)
        for t in(.03,.36): j=int(t*(len(p)-1));fleur(g,p[j][0],p[j][1],max(2.6,r*.17),6,(CR,OR)[int(t>.2)],RO,a)
        if r>9:
            for t in(.17,.52): j=int(t*(len(p)-1));d=atan2(p[j+1][1]-p[j][1],p[j+1][0]-p[j][0]);l=r*.62;saz(g,rot(bz(-l*.45,0,-l*.15,-s*l*.34,l*.15,s*l*.10,l*.60,-s*l*.26),p[j][0],p[j][1],d),r*.062)
    vides(g,m,6.0,R*.24,40,vol,.9)
    def petit(x,y,r,i):
        a=rng.uniform(0,2*pi)
        if r>3.2: palm(g,x,y,r*.80,a,(CR,RS)[i%2],OR,RO)
        elif r>1.9:
            q=bz(x-r*cos(a),y-r*sin(a),x-r*.3*sin(a),y+r*.3*cos(a),x+r*.4*sin(a),y-r*.4*cos(a),x+r*cos(a),y+r*sin(a));g.l(q,OR,.65);fleur(g,x+r*.55*cos(a),y+r*.55*sin(a),r*.52,5,(CR,OR,RS)[i%3],RO,a);feuil(g,x-r*.2*cos(a),y-r*.2*sin(a),a+2.4,r*.9,(OR,BR)[i%2]);feuil(g,x,y,a-2.0,r*.9,(RS,OR)[i%2])
        else: feuil(g,x-r*cos(a),y-r*sin(a),a,r*2.1,(OR,BR,RS)[i%3])
    vides(g,m,VMIN[NIV],5.0,2600,petit,VMAR[NIV])
    q=g.a[mg*K:(mg+H)*K,mg*K:(mg+W)*K];d=np.concatenate([q[:,::-1],q],1);return np.concatenate([d[::-1],d],0)
def bandeau(c,fin=0):
    """bordure d'un bloc, exterieur en haut : (bord, angle), 32x32"""
    B=((0,2.2,CH),(2.2,2.9,NO),(2.9,6.6,OR),(6.6,7.3,NO),(7.3,24.7,BO),(24.7,25.4,NO),(25.4,29.1,OR),(29.1,29.8,NO),(29.8,32,CH))
    def fond(g,ang):
        for a,b,k in B:
            if ang: g.f([(a,a),(40,a),(40,40),(a,40)],k,0)
            else: g.f([(-40,a),(72,a),(72,40),(-40,40)],k,0)
    def garde(g,y,ang):
        for x in np.arange(-32,65,4.):
            if ang and x<y-.5: continue
            for tr in((0,1) if ang else (0,)):
                Q=(lambda p:[(v,u) for u,v in p]) if tr else (lambda p:p)
                g.f(Q([(x,y),(x+1.35,y-1.05),(x+2.7,y),(x+1.35,y+1.05)]),RO,0);g.f(Q([(x+3.05,y-.55),(x+3.65,y),(x+3.05,y+.55),(x+2.6,y)]),CR,0)
    if NIV:
        def garde(g,y,ang):
            for x in np.arange(-32,65,16/3):
                if ang and x<y-.5: continue
                for tr in((0,1) if ang else (0,)):
                    Q=(lambda p:[(v,u) for u,v in p]) if tr else (lambda p:p)
                    g.f(Q([(x,y),(x+2,y-1.25),(x+4,y),(x+2,y+1.25)]),RO,0)
        g=T(96,32,c,BO,32,0);fond(g,0);garde(g,4.75,0);garde(g,27.25,0);y0=16
        for X in(-32,0,32): g.l([(X+t,y0+5.2*sin(2*pi*t/32)) for t in np.linspace(0,32,40)],OR,1.0)
        for X in(-32,0,32):
            for t,e in((4.6,1),(11.2,-1),(20.8,1),(27.4,-1)): y=y0+5.2*sin(2*pi*t/32);feuil(g,X+t,y,(.9*e if t<16 else pi+.9*e),5.4,OR if e>0 else RS)
            palm(g,X+16,y0+1.2,6.3,-pi/2,CR,OR,RO)
        for X in(-32,0,32,64): fleur(g,X,y0,5.0,6,RS if NIV==1 else CR,RO)
        b=g.a[:,32*K:64*K].copy();g=T(64,64,c,BO,0,0);fond(g,1);garde(g,4.75,1);garde(g,27.25,1);g.a[:32*K,32*K:64*K]=b;g.a[32*K:64*K,:32*K]=b.transpose(1,0,2)
        for e in(0,1): p=bz(16,16,20,24,26,22,32,16);g.l(p if e==0 else p[:,::-1],OR,1.0)
        for x,y,q in((23,20.6,-.9),(20.6,23,2.5),(26,20.3,.6),(20.3,26,.95)): feuil(g,x,y,q,5,OR)
        palm(g,16.8,16.8,6.6,-3*pi/4,CR,OR,RO);fleur(g,32,16,5.0,6,RS if NIV==1 else CR,RO);fleur(g,16,32,5.0,6,RS if NIV==1 else CR,RO);return b,g.a[:32*K,:32*K]
    g=T(96,32,c,BO,32,0);fond(g,0);garde(g,4.75,0);garde(g,27.25,0);g.o[:]=255;g.o[16:48]=0;y0=16
    for X in(-32,0,32):
        tige(g,[(X+t,y0+5.4*sin(2*pi*t/32)) for t in np.linspace(0,32,40)],BR,3.6,3.0,.7)
        palm(g,X+16,y0+.8,5.0,-pi/2,CR,OR,RO)
        for e in(-1,1): saz(g,[(X+16+e*(6+4.4*sin(t)),y0+4.6*cos(t)) for t in np.linspace(.25,2.6,20)],.85)
    for X in(-32,0,32,64): fleur(g,X,y0,3.7,8,RS,RO);fleur(g,X-4.6,y0-4.2,1.7,5,CR,RO);fleur(g,X+4.6,y0+4.2,1.7,5,CR,RO)
    rng=np.random.default_rng(5);m=np.zeros(g.o.shape,np.uint8);m[17:47,64:128]=255
    def f(x,y,r,i):
        for e in(-32,0,32):
            if r>1.4: fleur(g,x+e,y,r*.95,5,(OR,CR)[i%2],RO,i)
            else: feuil(g,x+e-r,y,.5*(-1)**i,r*2.1,(OR,BR,RS)[i%3])
    vides(g,m,.7,2.2,60,f,.35);b=g.a[:,32*K:64*K]
    g=T(64,64,c,BO,0,0);fond(g,1);garde(g,4.75,1);garde(g,27.25,1)
    g.a[:32*K,32*K:64*K]=b;g.a[32*K:64*K,:32*K]=b.transpose(1,0,2)
    for e in(0,1): p=bz(16,16,20,23,26,21,32,16);tige(g,p if e==0 else p[:,::-1],BR,3.4,3.,.7)
    palm(g,16.6,16.6,5.6,-3*pi/4,CR,OR,RO);fleur(g,32,16,3.7,8,RS,RO);fleur(g,16,32,3.7,8,RS,RO)
    for x,y in((23,11),(11,23),(24.5,20.5),(20.5,24.5)): fleur(g,x,y,1.8,5,CR,RO)
    for x,y,a in((27,12,0),(12,27,1.6),(10,10,.8),(22,17,.4),(17,22,1.2)): feuil(g,x,y,a,3,OR)
    return b,g.a[:32*K,:32*K]
def reduire(a,s=32):
    """ramene a s pixels par bloc, puis raffermit un peu les traits"""
    k=32*K//s;h,w=a.shape[0]//k,a.shape[1]//k;r=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32);f=cv2.GaussianBlur(r,(0,0),.9);return np.clip(r+(r-f)*.75,0,255)
def tapis(w,h,coul='Bordeaux et noir',genre='medaillon',s=32,seed=1):
    c=hx(COUL[coul]);b,a=bandeau(c);n=32*K;A=np.zeros((h*n,w*n,3),np.uint8);A[n:-n,n:-n]=champ((w-2)*32,(h-2)*32,c,genre,seed)
    for i in range(1,w-1): A[:n,i*n:i*n+n]=b;A[-n:,i*n:i*n+n]=b[::-1]
    for j in range(1,h-1): A[j*n:j*n+n,:n]=b.transpose(1,0,2);A[j*n:j*n+n,-n:]=b.transpose(1,0,2)[:,::-1]
    A[:n,:n]=a;A[:n,-n:]=a[:,::-1];A[-n:,:n]=a[::-1];A[-n:,-n:]=a[::-1,::-1]
    r=reduire(A,s);H,W=r.shape[:2];R=np.random.default_rng(3);y,x=np.mgrid[:H,:W];t=1+R.normal(0,.03,(H,W))+.02*np.where((x+y)%2,1,-1)+np.repeat(R.normal(0,.022,H//5+1),5)[:H][:,None];return np.clip(r*t[...,None],0,255).astype('uint8')
if __name__=='__main__':
    from PIL import Image,ImageDraw,ImageFont
    P_=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
    W=Image.new('RGB',(1900,1840),(222,217,206));d=ImageDraw.Draw(W)
    for n in(1,2):
        NIV=n
        for k,(c,q) in enumerate((('Bordeaux et noir','medaillon'),('Vert sapin et noir','ecoincons noirs'),('Bordeaux et noir','rinceaux'))): i=Image.fromarray(tapis(9,13,c,q));W.paste(i.resize((576,832),0),(k*630+32,60+(n-1)*910))
    W.save('/tmp/e/f/U3.png')
