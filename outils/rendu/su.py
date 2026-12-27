from st import *
from math import degrees,atan
st(2)
RG=np.random.default_rng(5);GR=RG.normal(0,1,(256,256))
class Toile:
    """dessin a plat, 32 pixels par bloc : une couleur et une hauteur par pixel, puis les ombres"""
    def __init__(s,w,h): s.w,s.h=w,h;H,W=int(round(h*32)),int(round(w*32));s.A=np.zeros((H,W,3));s.Z=np.zeros((H,W));y,x=np.mgrid[:H,:W];s.X=(x+.5)/32;s.Y=h-(y+.5)/32;s.ix=x;s.iy=y;s.K=np.ones((H,W));s.V=np.zeros((H,W),bool)
    def m(s,M,t,z,k=1.):
        if isinstance(t,str): c=TX[t].astype(float)[s.iy%TX[t].shape[0],s.ix%TX[t].shape[1]]
        else: c=np.array(t,float)*(1+.045*GR[s.iy%256,s.ix%256])[...,None]
        kk=np.broadcast_to(k,s.Z.shape);s.A[M]=c[M]*kk[M][...,None];s.Z=np.where(M,z,s.Z);s.V|=M
    def r(s,x0,y0,x1,y1,t,z,k=1.): s.m((s.X>x0)&(s.X<x1)&(s.Y>y0)&(s.Y<y1),t,z,k)
    def e(s,cx,cy,a,b,t,z,k=1.): s.m(((s.X-cx)/a)**2+((s.Y-cy)/b)**2<1,t,z,k)
    def l(s,cx,cy,a,b,t,z,k=1.): s.m(np.abs(s.X-cx)/a+np.abs(s.Y-cy)/b<1,t,z,k)
    def c(s,C,e,t,z,k=1.): d,_=dist(np.stack([s.X,s.Y],-1),np.array(C,float));s.m(d*32<e,t,z,k)
    def fini(s):
        Z=s.Z;H,W=Z.shape;k=np.ones(Z.shape)
        def dec(dy,dx): 
            yy=np.clip(np.arange(H)+dy,0,H-1);xx=np.clip(np.arange(W)+dx,0,W-1);return Z[np.ix_(yy,xx)]
        for q,v in enumerate((.34,.44,.56,.70,.84),1): k=np.where(dec(-q,0)-Z>=q*.8,np.minimum(k,v),k)
        for q,v in enumerate((.50,.66,.82),1):
            for d in(-q,q): k=np.where(dec(0,d)-Z>=q,np.minimum(k,v),k)
        k=np.where(dec(1,0)-Z>=1,np.minimum(k,.80),k);clair=k>.95
        k=np.where(clair&(Z-dec(-1,0)>=.9),1.24,k);k=np.where(Z-dec(1,0)>=.9,k*.70,k);k=np.where(clair&((Z-dec(0,-1)>=.9)|(Z-dec(0,1)>=.9)),k*.9,k)
        return np.clip(s.A*(k*s.K)[...,None],0,255)
P,D,O='v_cadre','v_champ','ore'
# ------------------ murs peints
def lambris(t,x,y,h=2):
    t.r(x,y,x+1,y+h,P,4);t.r(x+.10,y+.26,x+.90,y+h-.24,P,0);t.r(x+.20,y+.36,x+.80,y+h-.34,D,2.6);t.r(x,y,x+1,y+.16,P,8);t.r(x,y+.13,x+1,y+.16,P,6);t.r(x,y+h-.14,x+1,y+h,P,8);t.r(x,y+h-.17,x+1,y+h-.14,P,6)
def corniche(t,x,y,m=P,o=O):
    t.r(x,y,x+1,y+1,m,3);t.r(x,y+.08,x+1,y+.13,o,5);t.r(x,y+.13,x+1,y+.40,m,0)
    for i in range(4): t.r(x+.05+i*.25,y+.16,x+.18+i*.25,y+.42,m,4)
    t.r(x,y+.42,x+1,y+.52,m,6);t.r(x,y+.52,x+1,y+.57,o,8);t.r(x,y+.57,x+1,y+.78,m,10);t.r(x,y+.78,x+1,y+1,m,13)
# ------------------ encadrement de fenetre
def montant_(t,x,y,h=1,m=P): t.r(x,y,x+1,y+h,m,4);t.r(x+.06,y,x+.94,y+h,m,6);t.r(x+.18,y,x+.82,y+h,m,3);[t.r(x+a,y,x+a+.10,y+h,m,0) for a in(.26,.45,.64)]
def pied(t,x,y,m=P): montant_(t,x,y,1,m);t.r(x,y,x+1,y+.55,m,8);t.r(x,y+.55,x+1,y+.62,O,7);t.r(x+.2,y+.12,x+.8,y+.44,m,4);t.r(x+.28,y+.19,x+.72,y+.37,m,6)
def coin_(t,x,y,m=P): t.r(x,y,x+1,y+1,m,6);t.r(x+.1,y+.1,x+.9,y+.9,m,2);t.e(x+.5,y+.5,.33,.33,m,5);t.e(x+.5,y+.5,.24,.24,m,2);[t.e(x+.5+.13*cos(a),y+.5+.13*sin(a),.09,.09,m,5) for a in np.arange(6)*pi/3];t.e(x+.5,y+.5,.07,.07,O,7)
def linteau_(t,x,y,m=P): t.r(x,y,x+1,y+1,m,4);t.r(x,y+.06,x+1,y+.94,m,6);t.r(x,y+.18,x+1,y+.82,m,3);[t.r(x,y+a,x+1,y+a+.10,m,0) for a in(.26,.45,.64)]
def cle_(t,x,y,m=P): linteau_(t,x,y,m);k=.5+.22*(t.Y-y-.5);t.m((np.abs(t.X-x-.5)<k*.62)&(t.Y>y)&(t.Y<y+1),m,10);t.m((np.abs(t.X-x-.5)<k*.40)&(t.Y>y+.16)&(t.Y<y+.84),m,7);t.l(x+.5,y+.5,.13,.24,O,9)
def appui(t,x,y,m=P): t.r(x,y+.55,x+1,y+1,m,3);t.r(x,y+.62,x+1,y+.80,m,7);t.r(x,y+.80,x+1,y+1,m,11);t.r(x,y+.55,x+1,y+.60,O,5)
# ------------------ vitrail
PB=(30,30,32);V1=[(128,150,166),(112,136,155),(146,166,176),(98,121,142),(136,154,160)];TU=[(52,118,128),(44,104,118),(66,132,136)];VE=[(94,136,78),(112,150,92)];AM=[(178,146,84),(196,166,106)]
def verre(t,M,pal,g=1): 
    c=np.array(pal[g%len(pal)],float);t.m(M,tuple(c),0,1+.10*GR[(t.iy//3)%256,(t.ix//3)%256])
def losange(t,x,y,M=None):
    """champ : quadrillage en losanges, raccord d'un bloc a l'autre"""
    M=(t.X>x)&(t.X<x+1)&(t.Y>y)&(t.Y<y+1) if M is None else M;a=np.floor((t.X/.5+t.Y/.75)).astype(int);b=np.floor((t.X/.5-t.Y/.75)).astype(int);h=(a*7+b*13)%5
    for i in range(5): verre(t,M&(h==i),V1,i)
    u=np.abs((t.X/.5+t.Y/.75)%1-.5);v=np.abs((t.X/.5-t.Y/.75)%1-.5);t.m(M&((u>.445)|(v>.445)),PB,1.2);n=(np.abs((t.X/.5+t.Y/.75)-np.rint(t.X/.5+t.Y/.75))<.13)&(np.abs((t.X/.5-t.Y/.75)-np.rint(t.X/.5-t.Y/.75))<.13);verre(t,M&n,VE,0)
def bordv(t,M,d,larg=.13):
    """bordure turquoise a distance d du plomb exterieur"""
    B=M&(d<larg);s=np.floor((t.X*1.0+t.Y)*2.6).astype(int)
    for i in range(3): verre(t,B&(s%3==i),TU,i)
    t.m(M&(np.abs(d-larg)<.018),PB,1.2);t.m(B&(((t.X+t.Y)*2.6)%1<.09),PB,1.2)
def lancette(t,x,y,w,h,m=P,nerv=.10):
    """lancette de w sur h blocs, tete trilobee"""
    P2=np.stack([t.X,t.Y],-1);a=x+nerv;b=x+w-nerv;hy=y+h-w*1.05
    C=[(a,y+.08),(a,hy)]+[(a+(b-a)*u,hy+v*w) for u,v in bez((0,0),(-.02,.24),(.12,.36),(.26,.30),8)[1:]]+[(a+(b-a)*u,hy+v*w) for u,v in bez((.26,.30),(.14,.52),(.34,.72),(.5,.92),8)[1:]]
    C=C+[(a+b-u,v) for u,v in C[::-1][1:]]+[(a,y+.08)];poly=np.array(C)
    ins=np.zeros(t.X.shape,bool)
    for p,q in zip(poly,poly[1:]):
        c=((p[1]>t.Y)!=(q[1]>t.Y));xx=np.where(c,(q[0]-p[0])*(t.Y-p[1])/((q[1]-p[1]) if abs(q[1]-p[1])>1e-9 else 1e-9)+p[0],0);ins^=c&(t.X<xx)
    t.r(x,y,x+w,y+h,m,5);d,_=dist(P2,poly);t.m(ins,PB,0);losange(t,0,0,ins);bordv(t,ins,d,.13)
    cx,cy=(a+b)/2,hy+.42*w;t.l(cx,cy,.13,.17,PB,1.2);M=ins&(np.abs(t.X-cx)/.10+np.abs(t.Y-cy)/.135<1);verre(t,M,AM,0)
def rosace(t,cx,cy,R,m=P):
    P2=np.stack([t.X,t.Y],-1);r=np.hypot(t.X-cx,t.Y-cy);a=np.arctan2(t.Y-cy,t.X-cx);t.e(cx,cy,R,R,m,6);t.e(cx,cy,R-.09,R-.09,m,4)
    for i in range(6):
        q=i*pi/3+pi/6;M=((t.X-cx-.56*R*cos(q))**2+(t.Y-cy-.56*R*sin(q))**2<(.27*R)**2);t.m(M,PB,0);losange(t,0,0,M);bordv(t,M,.27*R-np.hypot(t.X-cx-.56*R*cos(q),t.Y-cy-.56*R*sin(q)),.075)
    M=r<.24*R;t.m(M,PB,0);verre(t,M&(r<.21*R),AM,1);verre(t,M&(r<.12*R),VE,1);t.m(M&(np.abs(r-.12*R)<.02),PB,1)
# ------------------ bibliotheque
LV=[(94,40,34),(58,66,44),(44,58,72),(112,78,42),(70,46,32),(120,98,62),(82,34,46),(50,48,44),(104,60,34)]
def livres(t,x,y,g=0,m=P):
    r=np.random.default_rng(100+g);t.r(x,y,x+1,y+1,m,0,.42);t.r(x,y,x+1,y+.09,m,9);u=x+.02
    while u<x+.98:
        w=r.choice([.09,.12,.125,.16]);h=r.uniform(.50,.78);w=min(w,x+1-u);c=LV[r.integers(len(LV))]
        if r.random()<.10 and u<x+.8: u+=.10;continue
        t.r(u,y+.09,u+w,y+.09+h,c,4+int(r.integers(0,2)));t.r(u,y+.09+h*.16,u+w,y+.09+h*.16+.032,(168,132,70),5);t.r(u,y+.09+h*.80,u+w,y+.09+h*.80+.032,(168,132,70),5)
        if w>.11: t.r(u+.03,y+.09+h*.55,u+w-.03,y+.09+h*.70,(168,132,70),5,.8)
        u+=w
def etagere(t,x,y,m=P): t.r(x,y,x+1,y+1,m,0,.42);t.r(x,y,x+1,y+.09,m,9);t.e(x+.5,y+.17,.17,.05,(150,116,60),4);t.e(x+.5,y+.46,.21,.25,(54,84,90),5);t.r(x+.44,y+.68,x+.56,y+.78,(150,116,60),5)
def placard(t,x,y,m=P): t.r(x,y,x+1,y+1,m,4);t.r(x+.09,y+.16,x+.91,y+.92,m,0);t.r(x+.18,y+.25,x+.82,y+.83,D,3);t.r(x,y,x+1,y+.12,m,8);t.e(x+.82,y+.54,.045,.045,O,6)
def montbib(t,x,y,h=1,m=P,l=.16): t.r(x-l/2,y,x+l/2,y+h,m,9);t.r(x-.025,y,x+.025,y+h,m,6)
# ------------------ cheminee
def jamb(t,x,y,h=1,m='noir',o=O): t.r(x,y,x+1,y+h,m,5);t.r(x+.16,y,x+.84,y+h,m,2);t.r(x+.26,y,x+.74,y+h,m,5)
def jpied(t,x,y,m): jamb(t,x,y,1,m);t.r(x,y,x+1,y+.42,m,9);t.r(x,y+.42,x+1,y+.48,O,8)
def jtete(t,x,y,m): jamb(t,x,y,1,m);t.r(x+.05,y+.22,x+.95,y+.95,m,8);t.e(x+.5,y+.58,.30,.30,m,4);t.e(x+.5,y+.58,.20,.20,O,7);t.e(x+.5,y+.58,.12,.12,m,9)
def clin(t,x,y,m): t.r(x,y,x+1,y+1,m,5);t.r(x,y+.18,x+1,y+.82,m,2);t.r(x,y+.28,x+1,y+.72,m,4);t.r(x,y,x+1,y+.08,O,7)
def ccle(t,x,y,m): clin(t,x,y,m);k=.62+.3*(t.Y-y-.5);t.m((np.abs(t.X-x-.5)<k*.62)&(t.Y>y-.0)&(t.Y<y+1),m,9);t.e(x+.5,y+.52,.20,.27,O,11);t.e(x+.5,y+.52,.13,.19,m,8)
def foyer(t,x,y,w,h):
    t.r(x,y,x+w,y+h,(66,48,40),-6);j=np.floor(t.Y*5);M=(t.X>x)&(t.X<x+w)&(t.Y>y)&(t.Y<y+h);t.m(M&((t.Y*5%1<.14)|((t.X*2.5+(j%2)*.5)%1<.07)),(34,27,24),-7);t.K=np.where(M,np.clip(.42+.5*np.exp(-((t.X-x-w/2)**2/1.1+(t.Y-y-.25)**2/.7)),0,1),t.K)
def trumeau(t,x,y,w,h,m=P): t.r(x,y,x+w,y+h,m,4);t.r(x+.18,y+.2,x+w-.18,y+h-.2,m,8);t.r(x+.28,y+.3,x+w-.28,y+h-.3,O,6);t.r(x+.35,y+.37,x+w-.35,y+h-.37,(92,108,110),1,.9+.25*np.clip(np.sin((t.X*1.3+t.Y)*2.2),0,1)**3)
# ------------------ rideaux
VL=np.array((104,34,36.))
def plis(X,n=5.,ph=0): s=np.sin((X*n+ph)*2*pi);return np.where(s>.75,1.22,np.where(s>.25,1.05,np.where(s>-.25,.86,np.where(s>-.75,.64,.46))))
def rideau(t,x0,x1,y,h,mir=0,emb=True):
    """le bord interieur est tire vers le cote par l'embrasse"""
    v=(t.Y-y)/h;ye=.36;g=np.where(v>ye,1-.62*np.clip(1-(v-ye)/(1-ye),0,1)**2.2,.38+.24*np.clip(1-v/ye,0,1)**.8) if emb else 1.;L=x1-x0;u=(t.X-x0)/L if not mir else (x1-t.X)/L
    M=(u>=0)&(u<g)&(v>0)&(v<1);t.m(M,tuple(VL),6,plis(u/np.maximum(g,1e-3),5));t.m(M&(u>g-.055),(170,134,72),7);t.m(M&(v<.02),(170,134,72),7)
    if emb: t.m(M&(np.abs(v-ye)<.016),(170,134,72),9);t.m((u>=0)&(u<.40)&(np.abs(v-ye)<.016),(170,134,72),9)
def lambreq(t,x,y,w):
    d=.30*np.abs(np.sin((t.X-x)*pi));M=(t.X>x)&(t.X<x+w)&(t.Y<y+1)&(t.Y>y+.62-d);t.m(M,tuple(VL),9,plis(t.X,4,.2)*.98);t.m(M&(t.Y<y+.62-d+.06),(170,134,72),10);t.r(x,y+.86,x+w,y+1,P,13);t.r(x,y+.83,x+w,y+.87,O,11)
# ------------------ niche, socle, galerie, tapis
def niche(t,x,y,w,h,m='creme'):
    cx=x+w/2;R=w/2-.18;ys=y+h-R-.2;d=np.where(t.Y>ys,np.hypot(t.X-cx,t.Y-ys),np.abs(t.X-cx));B=(t.X>x)&(t.X<x+w)&(t.Y>y)&(t.Y<y+h)
    t.m(B&(d<R+.18)&(d>=R),m,7);t.m(B&(d<R+.12)&(d>R+.06),m,5);M=B&(d<R);u=(t.X-cx)/R;kk=np.where(np.abs(u)<.35,.80,np.where(np.abs(u)<.62,.70,np.where(np.abs(u)<.84,.56,.42)));a=np.arctan2(t.Y-ys,t.X-cx);kk=np.where(t.Y>ys,np.where(np.sin(a*9)>.2,.66,.48)*np.where(d<.22,1.25,1),kk);t.m(M,m,0,kk);t.r(x,y,x+w,y+.12,m,10)
def socle(t,x,y,m): t.r(x,y,x+1,y+1.0,m,3);t.r(x,y,x+1,y+.22,m,8);t.r(x,y+.22,x+1,y+.27,O,6);t.r(x+.16,y+.36,x+.84,y+.72,m,0);t.r(x+.24,y+.43,x+.76,y+.65,m,2.5);t.r(x,y+.80,x+1,y+1,m,9)
def rive(t,x,y,m=P): t.r(x,y,x+1,y+1,m,3);t.r(x,y+.80,x+1,y+1,m,11);t.r(x,y+.73,x+1,y+.80,m,7);t.r(x+.07,y+.22,x+.93,y+.64,m,0);t.r(x+.15,y+.29,x+.85,y+.57,D,2.4);t.r(x,y,x+1,y+.12,m,7);t.r(x,y+.12,x+1,y+.15,O,5)
def rconsole(t,x,y,m=P): t.r(x+.26,y+.80,x+.74,y+1,m,12);C=bez((.5,.82),(.5,.55),(.5,.4),(.5,.12),6);t.m((np.abs(t.X-x-.5)<.10+.11*(t.Y-y))&(t.Y>y+.10)&(t.Y<y+.82),m,8);t.r(x+.46,y+.2,x+.54,y+.76,m,5);t.e(x+.5,y+.12,.12,.10,O,9)
RT,CT,NT,BT=(112,38,36),(196,178,140),(44,46,58),(156,118,66)
def tap(t,X,Z,M,b=None,champ=True):
    """X, Z : distances au bord (bandes) ; champ : semis"""
    pass
def tapisT(w,h):
    t=Toile(w,h);d=np.minimum(np.minimum(t.X,w-t.X),np.minimum(t.Y,h-t.Y));A=t.m;tout=np.ones(t.X.shape,bool);A(tout,RT,0)
    # champ : losanges fleuris
    a=np.abs((t.X%1)-.5);b=np.abs((t.Y%1)-.5);A((np.abs(a+b-.42)<.03),(142,64,52),0);A(a+b<.16,CT,0,.86);A(a+b<.09,NT,0);cr=np.minimum(a,b);cx=np.abs(t.X-np.rint(t.X));cy=np.abs(t.Y-np.rint(t.Y));A(cx+cy<.13,BT,0);A(cx+cy<.07,RT,0)
    # bordure d'un bloc
    A(d<1,NT,0);A((d<.96)&(d>.90),CT,0,.9);A((d<.86)&(d>.82),RT,0,1.2);A(d<.17,RT,0);A((d<.21)&(d>.16),CT,0,.9);A(d<.05,CT,0,.8)
    s=np.where((t.X<1)|(t.X>w-1),t.Y,t.X);q=np.abs(s%1-.5);e=np.abs(d-.52);B=(d<.82)&(d>.21);A(B&(q/.5+e/.30<.62),RT,0,1.15);A(B&(q/.5+e/.30<.40),CT,0,.88);A(B&(q/.5+e/.30<.20),NT,0);A(B&((.5-q)/.2+e/.2<.62),BT,0);A(B&((.5-q)/.2+e/.2<.28),RT,0)
    for x0 in(0,w-1):
        for y0 in(0,h-1):
            C=(t.X>x0)&(t.X<x0+1)&(t.Y>y0)&(t.Y<y0+1)&B;u=np.abs(t.X-x0-.5);v=np.abs(t.Y-y0-.5);A(C,NT,0);A(C&(u+v<.30),RT,0,1.15);A(C&(u+v<.22),CT,0,.88);A(C&(u+v<.12),NT,0)
    t.K=1+.05*GR[t.iy%256,t.ix%256]*(t.iy%2);return t
def medt(t,cx,cy,a,b):
    e=np.hypot((t.X-cx)/a,(t.Y-cy)/b);an=np.arctan2((t.Y-cy)/b,(t.X-cx)/a);k=1+.07*np.cos(an*8);t.m(e<k,CT,0,.88);t.m(e<k*.94,NT,0);t.m((e<k*.78)&(e>k*.72),BT,0);t.m(e<k*.60,RT,0,1.1);p=np.abs(np.cos(an*4));t.m((e<.52*p+.06)&(e>.12),CT,0,.88);t.m((e<.40*p)&(e>.16),NT,0);t.m(e<.12,BT,0)
TX['rose_brun']=AP['rose_brun'].astype('uint8')
TX['noir']=AP['noir_veine'].astype('uint8') if AP['noir_veine'].dtype!=np.uint8 else AP['noir_veine']
def pose(g,nom,t,x,y,z,xc=None):
    tex(nom,t.fini() if isinstance(t,Toile) else t);g.quad((x,y,z),(x+t.w,y,z),(x+t.w,y+t.h,z),(x,y+t.h,z),nom,[(0,t.h),(t.w,t.h),(t.w,0),(0,0)])
def troue(t,x0,y0,x1,y1): t.r(x0,y0,x1,y1,(255,0,255),0)
def quads_troues(g,nom,t,z,trous):
    """pose la toile sauf dans les ouvertures"""
    tex(nom,t.fini());xs=sorted({0,t.w,*[a for q in trous for a in(q[0],q[2])]});ys=sorted({0,t.h,*[a for q in trous for a in(q[1],q[3])]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if any(q[0]<=a and b<=q[2] and q[1]<=c and d<=q[3] for q in trous): continue
            g.quad((a,c,z),(b,c,z),(b,d,z),(a,d,z),nom,[(a,t.h-c),(b,t.h-c),(b,t.h-d),(a,t.h-d)])
def bx(g,x0,y0,z0,x1,y1,z1,m): g.box(x0,y0,z0,x1,y1,z1,m)
def salon(out):
    g=G();W,H=21,8;t=Toile(W,H);t.r(0,0,W,H,'papier_ovale_vert',0)
    for x in range(W): lambris(t,x,0);corniche(t,x,7)
    # fenetre : encadrement 5 x 6, ouverture 3 x 4
    fx=6
    for y in range(1,6): montant_(t,fx,y);montant_(t,fx+4,y)
    pied(t,fx,0);pied(t,fx+4,0);coin_(t,fx,6);coin_(t,fx+4,6);linteau_(t,fx+1,6);cle_(t,fx+2,6);linteau_(t,fx+3,6);[appui(t,fx+1+i,1) for i in range(3)]
    niche(t,18,1,2,4.4,'creme')
    O_=[(fx+1,2,fx+4,6)];N_=[(18.18,2.12,19.82,4.2)];quads_troues(g,'mur_p',t,0,O_)
    a,b,c,d=O_[0];e=-.6
    for q in(((a,b,e),(a,b,0),(a,d,0),(a,d,e)),((c,b,e),(c,b,0),(c,d,0),(c,d,e)),((a,b,e),(c,b,e),(c,b,0),(a,b,0)),((a,d,e),(c,d,e),(c,d,0),(a,d,0))): g.quad(*q,'v_cadre')
    v=Toile(3,4);v.r(0,0,3,4,P,5);[lancette(v,i,0,1,2.9) for i in range(3)];rosace(v,1.5,3.24,.70);[lancette(v,x,2.75,.72,1.2,nerv=.08) for x in(.0,2.28)] if 0 else None
    for x,y in((.36,3.55),(2.64,3.55)):
        M=(np.abs(v.X-x)/.30+np.abs(v.Y-y)/.40<1);v.m(M,PB,0);losange(v,0,0,M);bordv(v,M,(1-(np.abs(v.X-x)/.30+np.abs(v.Y-y)/.40))*.24,.075)
    vv=v.fini();gl=(v.Z<=1.5)[...,None];vit=np.where(gl,np.clip(vv*1.38+10,0,255),vv);tex('vitrail',vit);g.quad((a,b,e),(c,b,e),(c,d,e),(a,d,e),'vitrail',[(0,4),(3,4),(3,0),(0,0)])
    # rideaux
    r=Toile(5,6.4);r.V[:]=False;rideau(r,.12,1.75,0.04,5.9);rideau(r,3.25,4.88,.04,5.9,1);lambreq(r,0,5.4,5);im=r.fini();tex('rid',im)
    n=32;V=r.V
    for j in range(V.shape[0]//4):
        row=V[j*4+1];i=0
        while i<V.shape[1]:
            if row[i]:
                k=i
                while k<V.shape[1] and row[k]: k+=1
                zz=.42;y1=6.4-j*4/n;y0=y1-4/n;g.quad((fx+i/n,y0+.3,zz),(fx+k/n,y0+.3,zz),(fx+k/n,y1+.3,zz),(fx+i/n,y1+.3,zz),'rid',[(i/n,j*4/n+4/n),(k/n,j*4/n+4/n),(k/n,j*4/n),(i/n,j*4/n)]);i=k
            else: i+=1
    bx(g,fx-.1,6.55,.0,fx+5.1,6.7,.45,'v_cadre')
    # bibliotheque 4 x 7
    q=Toile(4,7)
    for x in range(4):
        placard(q,x,0);[livres(q,x,y,x*7+y) for y in range(1,6)];corniche(q,x,6)
    etagere(q,1,3);etagere(q,3,5);[montbib(q,x,1,5) for x in(0.08,2,3.92)];q.r(0,.9,4,1.06,P,11);bx(g,1,0,0,5,7,.7,'v_cadre');pose(g,'bib',q,1,0,.702)
    # cheminee 5 blocs
    cx=12;m='rose_brun';k=Toile(5,4)
    for x in(0,4): jpied(k,x,0,m);jamb(k,x,1,1,m);jtete(k,x,2,m)
    for x in(1,3): clin(k,x,2,m)
    ccle(k,2,2,m);k.r(0,3,5,3.35,m,8);k.r(0,3.0,5,3.05,O,9);bx(g,cx,0,0,cx+1,3.35,.55,m);bx(g,cx+4,0,0,cx+5,3.35,.55,m);bx(g,cx+1,2,0,cx+4,3.35,.55,m)
    tex('chem',k.fini())
    for a1,b1,c1,d1 in((0,0,1,3.35),(4,0,5,3.35),(1,2,4,3.35)): g.quad((cx+a1,b1,.553),(cx+c1,b1,.553),(cx+c1,d1,.553),(cx+a1,d1,.553),'chem',[(a1,4-b1),(c1,4-b1),(c1,4-d1),(a1,4-d1)])
    f=Toile(3,2);foyer(f,0,0,3,2);pose(g,'foy',f,cx+1,0,.02);bx(g,cx-.12,3.35,0,cx+5.12,3.5,.72,m);bx(g,cx-.2,3.5,0,cx+5.2,3.62,.82,'noir');bx(g,cx-.2,0,.55,cx+5.2,.08,1.5,'noir')
    for i,(xx,yy,zz) in enumerate(((1.7,.12,.25),(1.9,.30,.33),(1.8,.12,.42))): bx(g,cx+xx,yy,zz-.09,cx+xx+1.4,yy+.17,zz+.09,'v_creux')
    tr=Toile(3,3.3);trumeau(tr,0,0,3,3.3);bx(g,cx+1,3.62,0,cx+4,6.92,.14,'v_cadre');pose(g,'tru',tr,cx+1,3.62,.142)
    # socle dans la niche
    s=Toile(1,1);socle(s,0,0,'rose_brun');bx(g,18.5,0,.0,19.5,1,1.,'rose_brun');pose(g,'soc',s,18.5,0,1.002)
    # sol
    g.quad((0,0,0),(W,0,0),(W,0,9),(0,0,9),'parquet',[(0,0),(W,0),(W,9),(0,9)]);tp=tapisT(13,6);medt(tp,6.5,3,1.7,1.3);tex('tap',tp.fini());g.quad((4,.03,2),(17,.03,2),(17,.03,8),(4,.03,8),'tap',[(0,0),(13,0),(13,6),(0,6)])
    # murs de cote, plafond
    for x0 in(0,W):
        l=Toile(9,8);l.r(0,0,9,8,'papier_ovale_vert',0);[(lambris(l,i,0),corniche(l,i,7)) for i in range(9)];tex('cot',l.fini());g.quad((x0,0,0),(x0,0,9),(x0,8,9),(x0,8,0),'cot',[(0,8),(9,8),(9,0),(0,0)])
    dess(g,0,8,0);p_solives2(g,W,9);fin(g)
    g.rendu(out,(10.5,3.3,14.2),(10.5,3.75,0),50,2000,1000,sun=(0,1,0),sI=0,amb=1.16,aod=.7,ss=3)
def p_solives2(g,L,Z):
    fond(g,L,Z,'v_champ')
    for k in range(L*2): poutre_(g,(k/2+.25,0),(k/2+.25,Z),1.5,3,rain=False)
    for j in(3,6,9): poutre_(g,(0,j),(L,j),4.5,8)
def planche_kits(out):
    from PIL import Image,ImageDraw
    E=[];n=lambda w,h,f,*a:(w,h,f,a)
    def T1(w,h,fn): t=Toile(w,h);t.r(0,0,w,h,(60,56,52),0);fn(t);return t.fini()
    vg=lambda im:np.clip(im*1.25+6,0,255)
    tp=tapisT(6,5);medt(tp,3,2.5,1.05,1.05);tq=tp.fini()
    L=[('TAPIS',[('Angle',tq[:32,:32]),('Bord',tq[:32,64:96]),('Champ',tapisT(6,5).fini()[64:96,64:96]),('Motif 2×2',tq[48:112,64:128])]),
    ('ENCADREMENT',[('Pied',T1(1,1,lambda t:pied(t,0,0))),('Montant',T1(1,1,lambda t:montant_(t,0,0))),('Angle',T1(1,1,lambda t:coin_(t,0,0))),('Linteau',T1(1,1,lambda t:linteau_(t,0,0))),('Clé',T1(1,1,lambda t:cle_(t,0,0))),('Appui',T1(1,1,lambda t:appui(t,0,0)))]),
    ('VITRAIL',[('Champ',vg(T1(1,1,lambda t:losange(t,0,0)))),('Lancette 1×2',vg(T1(1,2,lambda t:lancette(t,0,0,1,2)))),('Rosace 2×2',vg(T1(2,2,lambda t:rosace(t,1,1,1)))),('Bas',vg(T1(1,2,lambda t:lancette(t,0,0,1,3)))[32:])]),
    ('BIBLIOTHÈQUE',[('Livres 1',T1(1,1,lambda t:livres(t,0,0,1))),('Livres 2',T1(1,1,lambda t:livres(t,0,0,2))),('Livres 3',T1(1,1,lambda t:livres(t,0,0,3))),('Objet',T1(1,1,lambda t:etagere(t,0,0))),('Placard',T1(1,1,lambda t:placard(t,0,0))),('Corniche',T1(1,1,lambda t:corniche(t,0,0)))]),
    ('CHEMINÉE',[('Pied',T1(1,1,lambda t:jpied(t,0,0,'rose_brun'))),('Jambage',T1(1,1,lambda t:jamb(t,0,0,1,'rose_brun'))),('Tête',T1(1,1,lambda t:jtete(t,0,0,'rose_brun'))),('Linteau',T1(1,1,lambda t:clin(t,0,0,'rose_brun'))),('Clé',T1(1,1,lambda t:ccle(t,0,0,'rose_brun'))),('Trumeau 2×2',T1(2,2,lambda t:trumeau(t,0,0,2,2)))]),
    ('RIDEAU',[('Droit',T1(1,2,lambda t:rideau(t,0,1,0,2,0,False))),('Retenu 2×2',T1(2,2,lambda t:rideau(t,0,1.9,0,2))),('Lambrequin',T1(1,1,lambda t:lambreq(t,0,0,1)))]),
    ('NICHE ET SOCLE',[('Niche 2×3',T1(2,3,lambda t:niche(t,0,0,2,3))),('Socle',T1(1,1,lambda t:socle(t,0,0,'rose_brun')))]),
    ('BORD DE GALERIE',[('Rive',T1(1,1,lambda t:rive(t,0,0))),('Console',T1(1,1,lambda t:rconsole(t,0,0))),('Lambris',T1(1,2,lambda t:lambris(t,0,0)))])]
    W=Image.new('RGB',(2000,1180),(214,209,198));d=ImageDraw.Draw(W);k=96;pos=[(0,0),(1000,0),(0,290),(1000,290),(0,590),(1000,590),(0,880),(1000,880)]
    X=[(0,20),(960,20),(0,260),(960,260),(0,560),(960,560)]
    y=14;col=0
    lay=[(20,14),(1010,14),(20,270),(1010,270),(20,560),(1010,560),(20,850),(1010,850)]
    for (t,ps),(x0,y0) in zip(L,lay):
        d.text((x0,y0),t,font=P_(22),fill=(40,34,30));hm=max(p.shape[0] for _,p in ps)
        x=x0;z=1.0 if hm>=96 else 1.0
        for nom,p in ps:
            e=3 if p.shape[0]<=64 else 2.4 if p.shape[0]<=96 else 2;im=Image.fromarray(np.clip(p,0,255).astype('uint8'));im=im.resize((int(im.width*e),int(im.height*e)),0);W.paste(im,(x,y0+34));d.text((x,y0+38+im.height),nom,font=P_(14),fill=(40,34,30));x+=max(im.width,110)+18
    W.save(out)

def panneau_(t,x,y,w,h,m=P,d=D): t.r(x,y,x+w,y+h,m,4);t.r(x+.10,y+.10,x+w-.10,y+h-.10,m,1);t.r(x+.16,y+.16,x+w-.16,y+h-.16,m,5);t.r(x+.27,y+.27,x+w-.27,y+h-.27,O,3.4);t.r(x+.31,y+.31,x+w-.31,y+h-.31,d,0);t.r(x+.42,y+.42,x+w-.42,y+h-.42,d,2.6)
def pilastre_(t,x,y,h,m=P):
    t.r(x,y,x+1,y+h,m,3);t.r(x+.09,y,x+.91,y+h,m,8);[t.r(x+a,y+.62,x+a+.095,y+h-1,m,4) for a in(.20,.36,.52,.68)];t.r(x,y,x+1,y+.34,m,11);t.r(x+.04,y+.34,x+.96,y+.40,O,10)
    t.r(x+.04,y+h-.86,x+.96,y+h-.80,O,10);t.r(x+.06,y+h-.80,x+.94,y+h-.22,m,8);t.r(x,y+h-.22,x+1,y+h,m,12);t.e(x+.5,y+h-.51,.20,.20,m,11);t.e(x+.5,y+h-.51,.12,.12,m,8);t.e(x+.5,y+h-.51,.06,.06,O,11)
def cimaise_(t,x,y,m=P): t.r(x,y,x+1,y+1,m,3);t.r(x,y+.66,x+1,y+1,m,8);t.r(x,y+.60,x+1,y+.66,O,7);t.r(x+.1,y+.12,x+.9,y+.5,m,0);t.r(x+.18,y+.19,x+.82,y+.43,D,2.5)
def plinthe_(t,x,y,m=P): t.r(x,y,x+1,y+1,m,3);t.r(x,y,x+1,y+.62,m,8);t.r(x,y+.62,x+1,y+.68,O,7);t.r(x,y+.68,x+1,y+.80,m,5)
def avant(ap,out):
    st(2);W=9;H=6
    if not ap:
        choisir(0);jv.KO='/tmp/e/k/o';w=Mo();B=('v_cadre','v_champ','or','x')
        for x in range(W):
            for y in range(H): w.p('CORNICHE' if y==H-1 else 'PLINTHE' if y==0 else 'PILASTRE' if x%4==0 else 'CIMAISE' if y==1 else 'PANNEAU',x,y,-1,B,0,15 if y in(0,1,5) else 1)
        w.g.quad((-1,0,0),(W+1,0,0),(W+1,0,4),(-1,0,4),'parquet',[(0,0),(11,0),(11,4),(0,4)]);w.emet();g=w.g
    else:
        g=G();t=Toile(W,H);t.r(0,0,W,H,P,4)
        for x in range(W): plinthe_(t,x,0);cimaise_(t,x,1)
        for x in(1,5): panneau_(t,x,2,3,3)
        for x in range(W): corniche(t,x,5)
        for x in(0,4,8): pilastre_(t,x,0,5)
        pose(g,'av',t,0,0,0);g.quad((-1,0,0),(W+1,0,0),(W+1,0,4),(-1,0,4),'parquet',[(0,0),(11,0),(11,4),(0,4)])
    g.rendu(out,(4.5,2.9,7.6),(4.5,2.9,0),62,1000,760,sun=(-.5,.45,.7),sI=.45,amb=.88,aod=.8,ss=3)
def galerie(out):
    g=G();W=17;H=13;t=Toile(W,H);t.r(0,0,W,H,'papier_ovale_vert',0);F=6
    for x in range(W): lambris(t,x,0);corniche(t,x,H-1);lambris(t,x,F+1)
    # grande baie du rez : encadrement 9 de large
    a,b,c,d=4,1,13,5
    for x in(a-1,c): pied(t,x,0);montant_(t,x,1,4);coin_(t,x,5)
    for x in range(a,c): linteau_(t,x,5);appui(t,x,0)
    cle_(t,8,5);quads_troues(g,'gm',t,0,[(a,b,c,d)]);e=-.6
    for q in(((a,b,e),(a,b,0),(a,d,0),(a,d,e)),((c,b,e),(c,b,0),(c,d,0),(c,d,e)),((a,b,e),(c,b,e),(c,b,0),(a,b,0)),((a,d,e),(c,d,e),(c,d,0),(a,d,0))): g.quad(*q,'v_cadre')
    v=Toile(9,4);v.r(0,0,9,4,P,5)
    for i in range(3): lancette(v,i,0,1,4);lancette(v,6+i,0,1,4);lancette(v,3+i,0,1,2)
    rosace(v,4.5,3,1.0)
    for i in range(1,9): v.r(i-.035,0,i+.035,4 if i<=3 or i>=6 else 2,P,8)
    vv=v.fini();gl=(v.Z<=1.5)[...,None];tex('vg',np.where(gl,np.clip(vv*1.38+10,0,255),vv));g.quad((a,b,e),(c,b,e),(c,d,e),(a,d,e),'vg',[(0,4),(9,4),(9,0),(0,0)])
    # tribune : sol, rive, consoles, garde-corps
    bx(g,0,F,0,W,F+1,2,'v_cadre');r=Toile(W,1)
    for x in range(W): rive(r,x,0)
    pose(g,'riv',r,0,F,2.003);bx(g,0,F+.80,1.9,W,F+1,2.14,'v_cadre')
    pr=[(0,0),(1.9,0),(1.9,-.22),(1.55,-.30),(1.05,-.45),(.62,-.80),(.42,-1.35),(.36,-1.8),(0,-1.95)]
    for x in(1.5,5.0,8.5,12.,15.5) if 0 else (.5,3.5,13.5,16.5):
        l=.2
        for p,q in zip(pr[1:],pr[2:]): g.quad((x-l,F+q[1],q[0]),(x+l,F+q[1],q[0]),(x+l,F+p[1],p[0]),(x-l,F+p[1],p[0]),'t_p',[(0,0),(.4,0),(.4,.5),(0,.5)])
        for s in(-l,l):
            for p,q in zip(pr[1:],pr[2:]): g.quad((x+s,F+p[1],0),(x+s,F+p[1],p[0]),(x+s,F+q[1],q[0]),(x+s,F+q[1],0),'t_d',[(0,-p[1]),(p[0],-p[1]),(q[0],-q[1]),(0,-q[1])])
        g.box(x-.27,F-.14,0,x+.27,F,2.0,'t_p');g.box(x-.12,F-2.12,0,x+.12,F-1.9,.4,'ore')
    st(2);w=Mo();w.g=g
    for x in range(W): w.p('RAMPE',x,F+1,1,('t_p','t_d','ore','x'))
    w.emet()
    for x0 in(0,W):
        l=Toile(8,H);l.r(0,0,8,H,'papier_ovale_vert',0);[(lambris(l,i,0),corniche(l,i,H-1)) for i in range(8)];tex('gc',l.fini());g.quad((x0,0,0),(x0,0,8),(x0,H,8),(x0,H,0),'gc',[(0,H),(8,H),(8,0),(0,0)])
    g.quad((0,0,0),(W,0,0),(W,0,8),(0,0,8),'parquet',[(0,0),(W,0),(W,8),(0,8)]);tp=tapisT(3,4);tq=tapisT(13,3);tex('tap2',tq.fini());g.quad((2,.03,3),(15,.03,3),(15,.03,6),(2,.03,6),'tap2',[(0,0),(13,0),(13,3),(0,3)])
    dess(g,0,H,0);p_solives2(g,W,8);fin(g)
    g.rendu(out,(8.5,4.0,14.6),(8.5,5.2,0),50,1700,1100,sun=(0,1,0),sI=0,amb=1.16,aod=.7,ss=3)
def cote(a,b,out):
    from PIL import Image,ImageDraw
    i=[Image.open(q) for q in(a,b)];l,h=i[0].size;W=Image.new('RGB',(l*2+20,h+50),(30,28,26));d=ImageDraw.Draw(W)
    for k,(im,n) in enumerate(zip(i,('AVANT : 0.11.0, formes en relief','APRÈS : ombres peintes, face plate'))): W.paste(im,(k*(l+20),50));d.text((k*(l+20)+14,10),n,font=P_(26),fill=(230,222,206))
    W.save(out)
if __name__=='__main__':
    q=sys.argv[1:] or list('skgv')
    if 's' in q: salon('S1.png')
    if 'k' in q: planche_kits('S2.png')
    if 'g' in q: galerie('S3.png')
    if 'v' in q: avant(1,'V1.png');avant(0,'V0.png');cote('V0.png','V1.png','S4.png')
