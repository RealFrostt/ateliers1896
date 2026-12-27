"""Peint les ombres dans la texture, a 32 pixels par bloc, sur des faces plates.
Chaque carreau est decoupe en rectangles (matiere, clarte) : les matieres restent celles que le joueur choisit.
Les couleurs fixes (livres, verre, tissu, tapis) deviennent de petites images."""
import numpy as np
from math import pi,cos,sin
P,D,F='P','D','F';NUM={P:0,D:1,F:2}
NIVEAUX=np.array([.30,.40,.52,.68,.84,1.,1.24])
_r=np.random.default_rng(5).normal(0,1,(256,256))
class Toile:
    """w x h blocs. Par pixel : matiere ou couleur, hauteur (pour les ombres), clarte."""
    def __init__(s,w,h,fond=None):
        s.w,s.h=w,h;H,W=h*32,w*32;y,x=np.mgrid[:H,:W];s.ix,s.iy=x,y;s.X=(x+.5)/32;s.Y=h-(y+.5)/32
        s.M=np.full((H,W),-1);s.A=np.zeros((H,W,3));s.T=np.full((H,W),255);s.Z=np.zeros((H,W));s.K=np.ones((H,W));s.sans=False
        if fond: s.r(0,0,w,h,fond,0)
    def m(s,Q,t,z,k=1.,alpha=255):
        kk=np.broadcast_to(k,s.Z.shape)
        if isinstance(t,str): s.M=np.where(Q,NUM[t],s.M);s.K=np.where(Q,kk,s.K)
        else: s.M=np.where(Q,9,s.M);s.A[Q]=(np.array(t,float)*(kk*(1+.045*_r[s.iy%256,s.ix%256]))[...,None])[Q];s.K=np.where(Q,1,s.K);s.T=np.where(Q,alpha,s.T)
        s.Z=np.where(Q,z,s.Z)
    def r(s,x0,y0,x1,y1,t,z,k=1.): s.m((s.X>x0)&(s.X<x1)&(s.Y>y0)&(s.Y<y1),t,z,k)
    def e(s,cx,cy,a,b,t,z,k=1.): s.m(((s.X-cx)/a)**2+((s.Y-cy)/b)**2<1,t,z,k)
    def l(s,cx,cy,a,b,t,z,k=1.): s.m(np.abs(s.X-cx)/a+np.abs(s.Y-cy)/b<1,t,z,k)
    def clarte(s):
        Z=s.Z;H,W=Z.shape;k=np.ones(Z.shape)
        if s.sans: return s.K
        def dec(dy,dx): return Z[np.ix_(np.clip(np.arange(H)+dy,0,H-1),np.clip(np.arange(W)+dx,0,W-1))]
        for q,v in enumerate((.34,.44,.56,.70,.84),1): k=np.where(dec(-q,0)-Z>=q*.8,np.minimum(k,v),k)
        for q,v in enumerate((.50,.66,.82),1):
            for d in(-q,q): k=np.where(dec(0,d)-Z>=q,np.minimum(k,v),k)
        k=np.where(dec(1,0)-Z>=1,np.minimum(k,.80),k);c=k>.95
        k=np.where(c&(Z-dec(-1,0)>=.9),1.24,k);k=np.where(Z-dec(1,0)>=.9,k*.70,k);k=np.where(c&((Z-dec(0,-1)>=.9)|(Z-dec(0,1)>=.9)),k*.9,k);return k*s.K
CARREAUX={};IMAGES={}     # nom -> [(x0,y0,x1,y1,matiere,clarte)], en pixels depuis le bas gauche ; nom -> (image RGBA, mode)
def rectangles(c):
    """regroupe les pixels identiques en grands rectangles ; essaie les deux sens"""
    def essai(c):
        H,W=c.shape;v=c<0;o=[]
        for y in range(H):
            for x in range(W):
                if v[y,x]: continue
                q=c[y,x];a=x
                while a<W and not v[y,a] and c[y,a]==q: a+=1
                b=y+1
                while b<H and (c[b,x:a]==q).all() and not v[b,x:a].any(): b+=1
                v[y:b,x:a]=True;o.append((x,y,a,b,q))
        return o
    a=essai(c);b=[(y,x,z,w,q) for x,y,w,z,q in essai(c.T)];return min(a,b,key=len)
def ranger(nom,t,mode=0,k0=1.):
    """decoupe la toile en carreaux nom_x_y (nom seul si elle fait un bloc)"""
    k=t.clarte()
    for i in range(t.w):
        for j in range(t.h):
            n=nom if t.w*t.h==1 else f'{nom}_{i}_{j}';s=np.s_[(t.h-1-j)*32:(t.h-j)*32,i*32:i*32+32];M=t.M[s];q=np.abs(k[s][...,None]*k0-NIVEAUX).argmin(-1)
            c=np.where((M>=0)&(M<9),M*10+q,-1);CARREAUX[n]=[(x,32-y1,x1,32-y,int(v)//10,float(NIVEAUX[int(v)%10])) for x,y,x1,y1,v in rectangles(c)]
            if (M==9).any(): IMAGES[n]=(np.dstack([np.clip(t.A[s]*k[s][...,None],0,255),np.where(M==9,t.T[s],0)]).round().astype('uint8'),mode or int((M!=9).any()))
def bez(p,n=24): p=np.array(p,float).reshape(4,2);t=np.linspace(0,1,n+1)[:,None];return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def dist(Q,C):
    d=np.full(Q.shape[:2],9.);gy=np.zeros(Q.shape[:2])
    for a,b in zip(C,C[1:]):
        ab=b-a;t=np.clip(((Q-a)@ab)/max(1e-9,ab@ab),0,1);q=Q-(a+t[...,None]*ab);l=np.hypot(q[...,0],q[...,1]);m=l<d;d=np.where(m,l,d);gy=np.where(m,q[...,1]/np.maximum(l,1e-6),gy)
    return d,gy
# ------------------ mur gothique : nervures entrelacees sur deux blocs, puis des futs
def gothique(H,seul=False):
    t=Toile(1,H);t.sans=True;n=32;Q=np.stack([t.X,t.Y],-1);e=.47 if seul else 1;yo=H-1.95*e;C=[]
    for s in(0,1):
        f=lambda c:np.stack([c[:,0] if s==0 else 1-c[:,0],c[:,1]*e+yo],1);g=.8 if seul else 1
        C+=[(f(bez((0,0,0,.42,.2,.62,.5,.86))),2.35*g),(f(bez((.5,.86,.38,1.02,0,1.04,0,1.32))),2.2*g),(f(bez((0,1.32,0,1.58,.38,1.6,.5,1.82))),2.2*g),(f(bez((.03,-.05,.07,.28,.19,.36,.3,.28))),1.45*g),(f(bez((.3,.28,.19,.48,.33,.62,.5,.66))),1.45*g),(np.array([(s,-1.),(s,yo+.05)]),2.35*g)]
        C+=[(c+np.array([1. if s else -1.,0]),e_) for c,e_ in C[-6:]]
    C+=[(np.array([(-1.,.2),(2.,.2)]),1.6),(np.array([(-1.,H-.1),(2.,H-.1)]),1.6)]
    h=np.full(t.X.shape,-9.);gy=np.zeros(t.X.shape)
    for c,e_ in C: d,g=dist(Q,c);v=e_-d*n;m=v>h;h=np.where(m,v,h);gy=np.where(m,g,gy)
    rib=h>0;k=np.ones(t.X.shape);b=h<1.15;k=np.where(rib&b&(gy>.35),1.24,k);k=np.where(rib&b&(gy<-.35),.62,k);k=np.where(rib&b&(np.abs(gy)<=.35),.86,k)
    dn=lambda q:np.vstack([rib[:1].repeat(q,0),rib[:-q]]);p=np.where(-h<1.1,.32,np.where(-h<2.1,.46,np.where(-h<3.2,.66,np.where(-h<4.6,.84,1.))))
    for q,v in((1,.28),(2,.36),(3,.50),(4,.70)): p=np.where(dn(q)&~rib,np.minimum(p,v),p)
    up=np.vstack([rib[1:],rib[-1:]]);p=np.where(up&~rib,np.maximum(p,.66),p);k=np.where(rib,k,p);t.m(rib,P,0);t.m(~rib,D,0)
    cy=yo+1.31*e;r=np.abs(t.X-.5)/(.085*(.7 if seul else 1))+np.abs(t.Y-cy)/(.125*(.7 if seul else 1));los=r<1;k=np.where((r<1.45)&~los,.45,k)
    k=np.where(los,np.where(t.Y>cy,np.where(t.X<.5,1.24,1.),np.where(t.X<.5,.8,.62)),k);t.m(los,F,0);t.K=k;return t
# ------------------ encadrement
def montant(t,x,y,h=1): t.r(x,y,x+1,y+h,P,4);t.r(x+.06,y,x+.94,y+h,P,6);t.r(x+.18,y,x+.82,y+h,P,3);[t.r(x+a,y,x+a+.10,y+h,P,0) for a in(.26,.45,.64)]
def pied(t): montant(t,0,0);t.r(0,0,1,.55,P,8);t.r(0,.55,1,.62,F,7);t.r(.2,.12,.8,.44,P,4);t.r(.28,.19,.72,.37,P,6)
def coin(t): t.r(0,0,1,1,P,6);t.r(.1,.1,.9,.9,P,2);t.e(.5,.5,.33,.33,P,5);t.e(.5,.5,.24,.24,P,2);[t.e(.5+.13*cos(a),.5+.13*sin(a),.09,.09,P,5) for a in np.arange(6)*pi/3];t.e(.5,.5,.07,.07,F,7)
def linteau(t): t.r(0,0,1,1,P,4);t.r(0,.06,1,.94,P,6);t.r(0,.18,1,.82,P,3);[t.r(0,a,1,a+.10,P,0) for a in(.26,.45,.64)]
def cle(t): linteau(t);k=.5+.22*(t.Y-.5);t.m(np.abs(t.X-.5)<k*.62,P,10);t.m((np.abs(t.X-.5)<k*.40)&(t.Y>.16)&(t.Y<.84),P,7);t.l(.5,.5,.13,.24,F,9)
def appui(t): t.r(0,0,1,1,P,0);t.r(.1,.1,.9,.42,P,3);t.r(0,.55,1,1,P,3);t.r(0,.62,1,.80,P,7);t.r(0,.80,1,1,P,11);t.r(0,.55,1,.60,F,5)
# ------------------ vitraux
V1=[(128,150,166),(112,136,155),(146,166,176),(98,121,142)];TU=[(52,118,128),(44,104,118),(66,132,136)];VE=[(94,136,78),(112,150,92)];AM=[(178,146,84),(196,166,106)];PLOMB=[(30,30,32),(196,188,170)];VERRE=205
class Vitre:
    def __init__(s,t,ton): s.t,s.pb=t,PLOMB[ton]
    def verre(s,M,pal,g=1): t=s.t;t.m(M,tuple(min(255,q*1.32+8) for q in pal[g%len(pal)]),0,1+.10*_r[(t.iy//3)%256,(t.ix//3)%256],VERRE)
    def plomb(s,M,z=1.2): s.t.m(M,s.pb,z)
    def champ(s,M):
        t=s.t;u,v=t.X/.5+t.Y/.5,t.X/.5-t.Y/.5;h=(np.floor(u).astype(int)%2)*2+np.floor(v).astype(int)%2
        for i in range(4): s.verre(M&(h==i),V1,i)
        a,b=np.abs(u-np.rint(u)),np.abs(v-np.rint(v));s.plomb(M&((a<.075)|(b<.075)));s.verre(M&(a<.14)&(b<.14),VE,0)
    def bord(s,M,d,l=.13):
        t=s.t;B=M&(d<l);q=np.floor((t.X+t.Y)*3).astype(int)
        for i in range(3): s.verre(B&(q%3==i),TU,i)
        s.plomb(M&(np.abs(d-l)<.018));s.plomb(B&(((t.X+t.Y)*3)%1<.1))
def lancette(h,ton):
    t=Toile(1,h,P);t.Z[:]=5;v=Vitre(t,ton);n=.10;a,b=n,1-n;l=b-a;hy=h-1.05
    if h==1: hy=.12
    q=.86 if h==1 else 1
    G=[(a,.08),(a,hy)]+[(a+l*u,hy+w*q) for u,w in bez((0,0,-.02,.24,.12,.36,.26,.30),8)[1:]]+[(a+l*u,hy+w*q) for u,w in bez((.26,.30,.14,.52,.34,.72,.5,.92),8)[1:]];C=G+[(1-u,w) for u,w in G[::-1][1:]]+[(a,.08)];C=np.array(C);ins=np.zeros(t.X.shape,bool)
    for p,r in zip(C,C[1:]):
        c=(p[1]>t.Y)!=(r[1]>t.Y);ins^=c&(t.X<(r[0]-p[0])*(t.Y-p[1])/(r[1]-p[1] if abs(r[1]-p[1])>1e-9 else 1e-9)+p[0])
    d,_=dist(np.stack([t.X,t.Y],-1),C);v.plomb(ins,0);v.champ(ins);v.bord(ins,d);cy=hy+.42*q;v.plomb(np.abs(t.X-.5)/.13+np.abs(t.Y-cy)/.17<1);v.verre(ins&(np.abs(t.X-.5)/.10+np.abs(t.Y-cy)/.135<1),AM,0);return t
def rosace(w,ton):
    t=Toile(w,w,P);t.Z[:]=3;v=Vitre(t,ton);c=w/2;R=c*.98;r=np.hypot(t.X-c,t.Y-c);t.e(c,c,R,R,P,6);t.e(c,c,R-.09*c,R-.09*c,P,4)
    for i in range(6):
        a=i*pi/3+pi/6;q=np.hypot(t.X-c-.56*R*cos(a),t.Y-c-.56*R*sin(a));M=q<.27*R;v.plomb(M,0);v.champ(M)
        if w>1: v.bord(M,.27*R-q,.075)
    M=r<.24*R;v.plomb(M,0);v.verre(r<.21*R,AM,1);v.verre(r<.12*R,VE,1)
    if w>1: v.plomb(np.abs(r-.12*R)<.02,1)
    return t
# ------------------ bibliotheque
LV=[(94,40,34),(58,66,44),(44,58,72),(112,78,42),(70,46,32),(120,98,62),(82,34,46),(50,48,44),(104,60,34)];OR=(150,118,66)
def livres(g):
    t=Toile(1,1);r=np.random.default_rng(100+g);u=0.02
    while u<.96:
        w=min(r.choice([3,4,4,5])/32,1-u);h=r.uniform(.50,.78);c=LV[r.integers(len(LV))]
        if r.random()<.10 and u<.8: u+=.10;continue
        t.r(u,0,u+w,.09+h,c,4+int(r.integers(0,2)));t.r(u,.09+h*.16,u+w,.09+h*.16+.032,OR,5);t.r(u,.09+h*.80,u+w,.09+h*.80+.032,OR,5)
        if w>.11: t.r(u+.03,.09+h*.55,u+w-.03,.09+h*.70,OR,5,.8)
        u+=w
    return t
def objet(g):
    t=Toile(1,1)
    if g==0: t.e(.5,.14,.17,.06,OR,4);t.e(.5,.46,.21,.27,(54,84,90),5);t.r(.44,.68,.56,.80,OR,5);t.r(.3,.44,.7,.48,OR,5)
    if g==1: t.r(.34,.09,.66,.15,(84,56,38),4);t.r(.47,.15,.53,.26,OR,4);t.e(.5,.50,.25,.25,(78,100,96),5);t.e(.42,.56,.10,.08,(140,120,78),5);t.e(.58,.44,.09,.10,(140,120,78),5);t.r(.25,.49,.75,.52,OR,5,.9)
    if g==2: [t.r(.18+a,.09+i*.12,.80+b,.09+i*.12+.11,LV[c],4+i%2) or t.r(.24+a,.09+i*.12,.27+a,.09+i*.12+.11,OR,5) for i,(a,b,c) in enumerate(((0,.04,0),(.04,-.02,2),(.02,.02,1),(.08,-.06,3)))];t.e(.52,.64,.10,.07,OR,5);t.r(.50,.66,.54,.78,(214,204,176),5)
    return t
def placard(t): t.r(0,0,1,1,P,4);t.r(.09,.16,.91,.92,P,0);t.r(.18,.25,.82,.83,D,3);t.r(0,0,1,.12,P,8);t.e(.82,.54,.045,.045,F,6)
# ------------------ cheminee
def jamb(t): t.r(0,0,1,1,P,5);t.r(.16,0,.84,1,P,2);t.r(.26,0,.74,1,P,5)
def jpied(t): jamb(t);t.r(0,0,1,.42,P,9);t.r(0,.42,1,.48,F,8)
def jtete(t): jamb(t);t.r(.05,.18,.95,.95,P,8);t.e(.5,.56,.30,.30,P,4);t.e(.5,.56,.20,.20,F,7);t.e(.5,.56,.12,.12,P,9)
def clin(t): t.r(0,0,1,1,P,5);t.r(0,.18,1,.82,P,2);t.r(0,.28,1,.72,P,4);t.r(0,0,1,.08,F,7)
def ccle(t): clin(t);k=.62+.3*(t.Y-.5);t.m(np.abs(t.X-.5)<k*.62,P,9);t.e(.5,.52,.20,.27,F,11);t.e(.5,.52,.13,.19,P,8)
def foyer(t): j=np.floor(t.Y*4);t.r(0,0,1,1,(54,40,34),2);t.m((t.Y*4%1<.14)|((t.X*2+(j%2)*.5)%1<.07),(28,23,21),0)
def trumeau(g,d,h,b):
    t=Toile(1,1);e=np.full(t.X.shape,9.)
    for a,q in((g,t.X),(d,1-t.X),(h,1-t.Y),(b,t.Y)): e=e if a else np.minimum(e,q)
    t.r(0,0,1,1,(92,108,110),1,.92+.30*np.clip(np.sin((t.X+t.Y)*2*pi),0,1)**5);t.m(e<.32,F,6);t.m(e<.26,P,8);t.m(e<.14,P,5);return t
def niche(w,h):
    t=Toile(w,h);cx=w/2;R=.80 if w==2 else .34;ys=h-R-.19;d=np.where(t.Y>ys,np.hypot(t.X-cx,t.Y-ys),np.abs(t.X-cx));e=.17 if w==2 else .12;t.r(0,0,w,h,P,3)
    t.m((d<R+e)&(d>=R),P,7);t.m((d<R+e*.7)&(d>R+e*.35),P,5);M=d<R;u=np.abs(t.X-cx)/R;kk=np.where(u<.35,.84,np.where(u<.62,.68,np.where(u<.84,.52,.40)));a=np.arctan2(t.Y-ys,t.X-cx)
    kk=np.where(t.Y>ys,np.where(np.sin(a*9)>.2,.68,.52)*np.where(d<.22,1.3,1),kk);t.m(M,D,0,kk);t.r(0,0,w,.12,P,10);return t
def socle(t): t.r(0,0,1,1,P,3);t.r(0,0,1,.22,P,8);t.r(0,.22,1,.27,F,6);t.r(.16,.36,.84,.72,P,0);t.r(.24,.43,.76,.65,P,2.5);t.r(0,.80,1,1,P,9)
def rive(t): t.r(0,0,1,1,P,3);t.r(0,.80,1,1,P,11);t.r(0,.73,1,.80,P,7);t.r(.07,.22,.93,.64,P,0);t.r(.15,.29,.85,.57,D,2.4);t.r(0,0,1,.12,P,7);t.r(0,.12,1,.15,F,5)
# ------------------ rideaux
TISSUS={'bordeaux':(112,38,40),'vert':(50,78,56),'bleu':(44,58,92),'ocre':(150,112,56)};GAL=(170,134,72)
def plis(X,n=4.,ph=0): s=np.sin((X*n+ph)*2*pi);return np.where(s>.75,1.22,np.where(s>.25,1.05,np.where(s>-.25,.86,np.where(s>-.75,.64,.46))))
def droit(c,bas):
    t=Toile(1,1);t.r(0,0,1,1,c,6,plis(t.X,4))
    if bas: t.r(0,0,1,.07,GAL,7)
    return t
def retenu(c):
    """un bloc de large, deux de haut : plein en haut, serre par l'embrasse, ouvert en bas"""
    t=Toile(1,2);v=t.Y/2;ye=.34;g=np.where(v>ye,1-.60*np.clip(1-(v-ye)/(1-ye),0,1)**2.2,.40+.26*np.clip(1-v/ye,0,1)**.8);M=t.X<g;t.m(M,c,6,plis(t.X/g,4));t.m(M&(t.X>g-.055),GAL,7);t.m(M&(t.Y<.05),GAL,7);t.m(M&(np.abs(v-ye)<.022),GAL,9);return t
def lambrequin(c):
    t=Toile(1,1);q=.62-.30*np.abs(np.sin(t.X*pi));M=t.Y>q;t.m(M,c,9,plis(t.X,4,.2));t.m(M&(t.Y<q+.07),GAL,10);return t
# ------------------ tapis : bordure d'un bloc, champ de losanges, motif de deux blocs
TAPIS={'rouge':((112,38,36),(196,178,140),(44,46,58),(156,118,66)),'bleu':((46,60,88),(200,186,152),(92,40,40),(160,124,72)),'vert':((52,76,58),(198,182,144),(62,44,36),(162,126,70)),'brun':((110,80,54),(206,190,156),(58,42,36),(168,132,76))}
def tissage(t): t.K=1+.05*_r[t.iy%256,t.ix%256]*(t.iy%2)
def fond_tapis(t,c):
    R,C,N,B=c;A=lambda M,q,k=1.:t.m(M,q,0,k);A(t.X>=0,R);a,b=np.abs(t.X%1-.5),np.abs(t.Y%1-.5);A(np.abs(a+b-.42)<.03,tuple(q*1.25 for q in R));A(a+b<.16,C,.86);A(a+b<.09,N);q=np.abs(t.X-np.rint(t.X))+np.abs(t.Y-np.rint(t.Y));A(q<.13,B);A(q<.07,R)
def tapis(c,cfg):
    """le nord en haut de l'image"""
    R,C,N,B=c;t=Toile(1,1);t.sans=True;fond_tapis(t,c);A=lambda M,q,k=1.:t.m(M,q,0,k);x,y=t.X,1-t.Y
    if cfg=='champ': return t
    if cfg in('bord','angle','rentrant'):
        d,s={'bord':(y,x),'angle':(np.minimum(x,y),np.where(x<y,y,x)),'rentrant':(np.maximum(x,y),np.where(x<y,x,y))}[cfg]
        A(d<1,N);A((d<.96)&(d>.90),C,.9);A((d<.86)&(d>.82),R,1.2);A(d<.21,C,.9);A(d<.16,R);A(d<.05,C,.8);q=np.abs(s%1-.5);e=np.abs(d-.52);Q=(d<.82)&(d>.21)
        if cfg=='bord': A(Q&(q/.5+e/.30<.62),R,1.15);A(Q&(q/.5+e/.30<.40),C,.88);A(Q&(q/.5+e/.30<.20),N);A(Q&((.5-q)/.2+e/.2<.62),B);A(Q&((.5-q)/.2+e/.2<.28),R)
        else: q=np.abs(x-.5)+np.abs(y-.5);A(q<.30,R,1.15);A(q<.22,C,.88);A(q<.12,N)
        return t
    # etroit : un seul bloc de large, bordure fine
    d={'bande':np.minimum(y,1-y),'bout':np.minimum(np.minimum(y,1-y),x),'seul':np.minimum(np.minimum(y,1-y),np.minimum(x,1-x))}[cfg];A(d<.27,N);A((d<.27)&(d>.235),C,.9);A(d<.13,C,.9);A(d<.095,R);A(d<.035,C,.8);return t
def motif(c,w):
    R,C,N,B=c;t=Toile(w,w);t.sans=True;fond_tapis(t,c);A=lambda M,q,k=1.:t.m(M,q,0,k);h=w/2;x,y=(t.X-h)/(h*.95),(t.Y-h)/(h*.95);e=np.hypot(x,y);an=np.arctan2(y,x);k=1+.07*np.cos(an*8);k/=1.07
    A(e<k,C,.88);A(e<k*.92,N);A((e<k*.78)&(e>k*.71),B);A(e<k*.60,R,1.1);p=np.abs(np.cos(an*4));A((e<.52*p+.06)&(e>.12),C,.88);A((e<.40*p)&(e>.16),N);A(e<.13,B);return t
def tout():
    ranger('gothique',gothique(3));ranger('gothique_long',gothique(4));ranger('gothique_deux',gothique(2));ranger('gothique_seul',gothique(1,True))      # _0_0 pied, les deux derniers la tete
    for n,f in(('encadrement_pied',pied),('encadrement_montant',lambda t:montant(t,0,0)),('encadrement_angle',coin),('encadrement_linteau',linteau),('encadrement_cle',cle),('encadrement_appui',appui),('placard',placard),('cheminee_pied',jpied),('cheminee_jambage',jamb),('cheminee_tete',jtete),('cheminee_linteau',clin),('cheminee_cle',ccle),('foyer',foyer),('socle',socle),('rive_galerie',rive)):
        t=Toile(1,1);f(t);ranger(n,t)
    for v in(0,1):
        t=Toile(1,1);Vitre(t,v).champ(t.X>=0);ranger(f'vitrail{v}_champ',t,2)
        for h in(1,3): ranger(f'vitrail{v}_lancette{h}',lancette(h,v),2)
        for w in(1,2): ranger(f'vitrail{v}_rosace{w}',rosace(w,v),2)
    for g in range(6): ranger(f'livres_{g}',livres(g),1)
    for g in range(3): ranger(f'objet_{g}',objet(g),1)
    for q in range(16): ranger(f'trumeau_{q}',trumeau(q&1,q&2,q&4,q&8))
    for w in(1,2):
        for h in(1,3): ranger(f'niche{w}_{h}',niche(w,h))
    for i,c in enumerate(TISSUS.values()):
        ranger(f'rideau{i}_droit',droit(c,0),1);ranger(f'rideau{i}_ourlet',droit(c,1),1);ranger(f'rideau{i}_retenu',retenu(c),1);ranger(f'rideau{i}_lambrequin',lambrequin(c),1)
    for i,c in enumerate(TAPIS.values()):
        for n in('champ','bord','angle','rentrant','bande','bout','seul'): t=tapis(c,n);ranger(f'tapis{i}_{n}',t)
        for w in(1,2): ranger(f'tapis{i}_motif{w}',motif(c,w))
def fichier():
    """texte lu par Peintre.java : une ligne par carreau, une ligne par image"""
    l=[f"i {n} {m}" for n,(a,m) in IMAGES.items()]
    for n,r in CARREAUX.items(): l.append(f'c {n} '+' '.join(f'{a},{b},{c},{d},{m},{int(k*100)}' for a,b,c,d,m,k in r))
    return '\n'.join(l)+'\n'
tout()
if __name__=='__main__':
    for n,r in CARREAUX.items(): print(n,len(r),end=' | ')
    print(len(CARREAUX),len(IMAGES),len(fichier()))
