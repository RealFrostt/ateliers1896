"""Papiers peints en 32 pixels : dessin serre, presque ton sur ton, un motif par bloc en quinconce."""
import numpy as np,cv2
from bruit import hx
def damas(graine=3):
    """damas serre : bouquets ovales en quinconce, couronne entre deux, creux sombres sur les cotes.
    Le feuillage est un fouillis de petites feuilles symetriques, pas un quadrillage."""
    r=np.random.default_rng(graine);y=np.arange(32)[:,None]+.5;x=np.arange(16)[None]+.5;h=np.zeros((32,32))
    for cx,dy,f,g0 in((16,0,1.,0),(0,16,.93,1)):
        b=r.random((32,16));v=(np.roll(b,1,0)+np.roll(b,-1,0)+np.pad(b,((0,0),(1,0)))[:,:-1]+np.pad(b,((0,0),(0,1)))[:,1:])/4;b=b-v*.85     # feuilles bien separees
        b=(b.argsort(None).argsort().reshape(b.shape))/511.
        ov=(x/8.4)**1.45+(abs(y-14.5)/10.9)**1.6;corps=np.clip((1.16-ov)*2.0,0,1)                                              # ovale ferme
        e=corps*(.05+.62*b+.24*np.clip(1-ov,0,1))
        e=np.maximum(e,np.where((ov>.80)&(ov<1.06),.20+.55*(((np.arctan2(y-14.5,x)*7.5)%2)<1.1),0))                    # contour de petites feuilles
        for c,w in((9.0,.9),(14.6,1.),(19.6,.85)):                                                                      # trois etages de petales
            arc=abs(y-c-(x**1.5)*.13);e=np.where((arc<.55)&(x<6.6)&(ov<.9),np.maximum(e,w*(.92-.09*x)),e);e=np.where((arc>=.55)&(arc<1.25)&(y>c)&(x<5)&(ov<.9),e*.55,e)
        for yy,w in((6.5,.95),(7.5,.8),(10.5,.45),(11.5,.98),(12.5,.9),(13.5,.35),(16.5,.95),(17.5,.8),(18.5,.3),(21.5,.9),(22.5,.7)): e=np.where((y==yy)&(x<1),w*.80,e)
        yc=(y-29.8+16)%32-16;co=(x/4.4)**2+(yc/2.9)**2                                                                      # couronne et ses deux pieds
        e=np.maximum(e,np.clip((1.15-co)*2.2,0,1)*(.10+.72*b));e=np.where((abs(x-2.5)<.6)&(yc>2)&(yc<4.6),.85,e);e=np.where((x<1)&(abs(yc)<1),.78,e);e=np.where((abs(x-3.5)<.6)&(yc>-4.2)&(yc<-2.4),.8,e)
        d=abs(((y-14.5+16)%32)-16);g=abs(d-8-(8-x)*.9)<2.3;e=np.maximum(e,np.where(g,np.clip(b*.95-.30,0,.55),0))
        k=np.roll(e,dy,0)
        for q in range(12):
            for X in(cx+q,cx-1-q): h[:,X%32]=np.maximum(h[:,X%32],k[:,q]*f)
    return h
def palme(var,ferme=False):
    """moitie droite d'un bouquet en amande, centre en y=16 : corolle vers le haut, calice vers le bas, coeur double"""
    g=np.zeros((32,16));R=10.6-.6*var;V=15.0-1.0*var;P=1.55
    if ferme: R,V,P=9.0-.5*var,14.8-.4*var,1.6
    def bord(y0):                                       # chaque feuille s'arrete sur le contour en amande
        def f(a,sens):
            for r in np.arange(1,18,.25):
                x=r*np.sin(a);y=y0-sens*r*np.cos(a)-16
                if (x/R)**P+(abs(y)/V)**P>1: return r
            return 17
        return f
    for sens,y0,n,v in((1,21,5,.95),(-1,14,4,.78)):
        f=bord(y0)
        for k in range(n):
            a=.10+1.42*k/(n-1);a=a-.10*(k%2)*sens;l=f(a,sens)-(.4 if k%2 else 1.9);q=k/(n-1);x,y=.3,y0;pas=int(l*2)
            for i in range(pas):
                u=i/pas;an=a+.55*q*u*u-.22*np.sin(np.pi*u);x+=np.sin(an)*.5;y-=sens*np.cos(an)*.5;X,Y=int(x),int(np.floor(y))
                if 0<=X<16:
                    w=v*(.50+.50*u)*(1 if (i//3+k)%5 else .72);g[Y%32,X]=max(g[Y%32,X],w)
                    if u>.70: Z=min(15,X+1);g[Y%32,Z]=max(g[Y%32,Z],w*.7)
    # coeur : un petit bouton cerne, puis perles et jours
    for y,x,w in((13,0,1),(14,0,.9),(14,1,.95),(15,0,.35),(15,1,1.),(16,0,.25),(16,1,.35),(16,2,1.),(17,0,.9),(17,1,1.),(17,2,.4),(18,0,1.),(19,0,.4),(20,0,.85),(20,1,.3),(8,0,.9),(9,0,.3),(10,0,.85),(10,1,.3),(6,0,.3),(4,0,.9),(3,0,.8),(24,0,.9),(26,0,.35),(28,0,.85),(29,0,.7),(16,5,.15),(15,6,.95),(17,6,.9),(16,8,.9),(12,3,.15),(21,3,.15)): g[y,x]=w
    halo=np.array([[max(0,1-(x/R)**P-(abs(y-16)/V)**P) for x in range(16)] for y in range(32)])
    if ferme:                              # amande nette : rien ne deborde, le bord est fait de petites feuilles
        yy,xx=np.mgrid[:32,:16];w=(9.4-.5*var)*np.cos(np.clip(abs(yy-16)/15.4,0,1)*np.pi/2)**.82;m=xx+.5<w;f=m&(xx+.5>w-1.5)
        g=np.where(m,np.maximum(g*.95,.10),0);g=np.where(f,np.where((yy+var)%3==0,.25,.80),g)
        dent=(xx+.5>=w)&(xx+.5<w+1)&((yy+2*var)%4==1);g=np.where(dent,.55,g);return g
    return g*(.80+.20*np.clip(halo*3,0,1))
def feuillage(ferme=False):
    h=np.zeros((32,32));Y=np.arange(32)
    for var,cx,dy in((0,16,0),(1,0,16)):
        g=np.roll(palme(var,ferme),dy,0)
        for x in range(11):
            for X in(cx+x,cx-1-x): h[:,X%32]=np.maximum(h[:,X%32],g[:,x]*1)
    if ferme:
        # petit bouton dans chaque croisement sombre
        for X,y in((7,0),(8,0),(23,0),(24,0),(7,16),(8,16),(23,16),(24,16),(7,31),(8,31),(23,31),(24,31),(7,15),(8,15),(23,15),(24,15)): h[y,X]=max(h[y,X],.45)
        return h
    # guirlande : folioles par paires et boutons, tout le long de l'ogive sombre
    for y in range(32):
        c=8.2+2.3*np.cos((y-15.5)*2*np.pi/32)
        for dx,v in(((0,.62),) if y%4==0 else ((-1,.8),(1,.5)) if y%4==1 else ((-2,.62),(2,.8)) if y%4==2 else ((0,.35),)):
            x=int(round(c+dx))
            for X in(16+x-1,16-x): h[y,X%32]=max(h[y,X%32],v*.80)
    return h
def fin(h,f0,f1,blocs=4,seed=5,grain=.055,halo=.25):
    """contraste faible, chaque pixel un peu different ; 4 x 4 blocs pour que l'irregularite ne se repete pas"""
    n=32*blocs;fl=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),1.8)[32:64,32:64];h=np.tile(h+halo*fl,(blocs,blocs));r=np.random.default_rng(seed)
    h=h/h.max()+r.normal(0,grain,(n,n));k=h.ravel().argsort().argsort().reshape(n,n)/(n*n-1);t=np.interp(k,[0,.10,.25,.5,.75,.9,1],[0,.07,.16,.34,.58,.78,1])
    t=np.clip(t,0,1);a=hx(f0)*(1-t[...,None])+hx(f1)*t[...,None];return np.clip(a*(1+r.normal(0,.013,(n,n,3))),0,255)
COULEURS={'prune':('Prune','#372230','#55344d'),'bleu':('Bleu nuit','#1c3240','#335464'),'vert':('Vert','#22352b','#3d5a48'),'rouge':('Rouge','#451a1d','#6b3032'),'brun':('Brun','#33241c','#574030'),
 'noir':('Noir','#1a1918','#33302d'),'gris':('Gris perle','#6d6f70','#8b8d8b'),'creme':('Crème','#a8997c','#c6b99b'),'ocre':('Ocre','#7a5c2e','#a17f48'),'rose':('Rose ancien','#7b5251','#9d7470'),'turquoise':('Turquoise','#27504f','#46756f'),
 'bleu_or':('Bleu et or','#1c2f3d','#6b603f'),'vert_or':('Vert et or','#1f3128','#686139'),'rouge_or':('Rouge et or','#43171a','#7d5733'),'noir_or':('Noir et or','#191714','#5f502f'),'creme_bleu':('Crème et bleu','#b3a68a','#778386')}
def tous():
    g,f=damas(),feuillage();return {**{f'papier_ovale_{c}':fin(g,a,b) for c,(_,a,b) in COULEURS.items()},**{f'papier_feuillage_{c}':fin(f,a,b,2,6,.03,.40) for c,(_,a,b) in COULEURS.items()}}
