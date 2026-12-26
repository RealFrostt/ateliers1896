"""Papiers peints en 32 pixels : dessin serre, presque ton sur ton, un motif par bloc en quinconce."""
import numpy as np,cv2
from bruit import hx
def eventail(g,x0,y0,n,a0,a1,L,c,v,bout=1.):
    """feuilles en eventail : traits d'un pixel qui partent du pied, se courbent et s'epanouissent au bout"""
    for k in range(n):
        q=k/max(1,n-1);a=a0+(a1-a0)*q;l=L(q);x,y=x0,y0;pas=int(l*2)
        for i in range(pas):
            u=i/pas;an=a+c*q*u*u;x+=np.sin(an)*.5;y-=np.cos(an)*.5;X,Y=int(np.floor(x)),int(np.floor(y))
            if X<0: continue
            w=v*(.55+.45*u)*(1 if (int(i/2)+k)%4 else .62);g[Y%32,X%16]=max(g[Y%32,X%16],w)
            if u>.72 and bout: 
                X2=min(15,X+1);g[Y%32,X2]=max(g[Y%32,X2],w*.72*bout)
def medaillon(var,ferme=False):
    """moitie droite d'un bouquet en amande, centre en y=16 : corolle vers le haut, calice vers le bas, coeur double"""
    g=np.zeros((32,16));e=eventail;R=10.6-.6*var;V=15.0-1.0*var;P=1.55
    if ferme: R,V,P=9.0-.5*var,14.8-.4*var,1.6
    def bord(y0):                                       # chaque feuille s'arrete sur le contour en amande
        def f(a,sens):
            for r in np.arange(1,18,.25):
                x=r*np.sin(a);y=y0-sens*r*np.cos(a)-16
                if (x/R)**P+(abs(y)/V)**P>1: return r
            return 17
        return f
    for sens,y0,n,v in((1,21,6,.92),(-1,14,5,.80)):
        f=bord(y0)
        for k in range(n):
            a=.10+1.42*k/(n-1);a=a-.10*(k%2)*sens;l=f(a,sens)-(.4 if k%2 else 1.9);q=k/(n-1);x,y=.3,y0;pas=int(l*2)
            for i in range(pas):
                u=i/pas;an=a+.55*q*u*u-.22*np.sin(np.pi*u);x+=np.sin(an)*.5;y-=sens*np.cos(an)*.5;X,Y=int(x),int(np.floor(y))
                if 0<=X<16:
                    w=v*(.50+.50*u)*(1 if (i//3+k)%3 else .30);g[Y%32,X]=max(g[Y%32,X],w)
                    if u>.70: Z=min(15,X+1);g[Y%32,Z]=max(g[Y%32,Z],w*.7)
    # coeur : un petit bouton cerne, puis perles et jours
    for y,x,w in((13,0,1),(14,0,.9),(14,1,.95),(15,0,.35),(15,1,1.),(16,0,.25),(16,1,.35),(16,2,1.),(17,0,.9),(17,1,1.),(17,2,.4),(18,0,1.),(19,0,.4),(20,0,.85),(20,1,.3),(8,0,.9),(9,0,.3),(10,0,.85),(10,1,.3),(6,0,.3),(4,0,.9),(3,0,.8),(24,0,.9),(26,0,.35),(28,0,.85),(29,0,.7),(16,5,.15),(15,6,.95),(17,6,.9),(16,8,.9),(12,3,.15),(21,3,.15)): g[y,x]=w
    halo=np.array([[max(0,1-(x/R)**P-(abs(y-16)/V)**P) for x in range(16)] for y in range(32)])
    if ferme:                              # amande nette : rien ne deborde, le bord est fait de petites feuilles
        yy,xx=np.mgrid[:32,:16];w=(9.4-.5*var)*np.cos(np.clip(abs(yy-16)/15.4,0,1)*np.pi/2)**.82;m=xx+.5<w;f=m&(xx+.5>w-1.5)
        g=np.where(m,np.maximum(g*.95,.10),0);g=np.where(f,np.where((yy+var)%3==0,.25,.80),g)
        dent=(xx+.5>=w)&(xx+.5<w+1)&((yy+2*var)%4==1);g=np.where(dent,.55,g);return g
    return g*(.80+.20*np.clip(halo*3,0,1))
def motif(ferme=False):
    h=np.zeros((32,32));Y=np.arange(32)
    for var,cx,dy in((0,16,0),(1,0,16)):
        g=np.roll(medaillon(var,ferme),dy,0)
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
def tissu(h,f0,f1,blocs=2,seed=4,halo=.10):
    """detail net, halo clair tres leger derriere chaque medaillon, trame irreguliere"""
    n=32*blocs;fl=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),2.4)[32:64,32:64];h=(h-h.mean())/h.std()*1.0+(fl-fl.mean())/h.std()*halo
    h=np.tile(h,(blocs,blocs));r=np.random.default_rng(seed);h=h+r.normal(0,.22,(n,n))
    k=h.ravel().argsort().argsort().reshape(n,n)/(n*n-1);t=np.interp(k,[0,.10,.25,.5,.75,.9,1],[0,.08,.18,.36,.59,.77,1])
    a=hx(f0)*(1-t[...,None])+hx(f1)*t[...,None];a*=1+r.normal(0,.013,(n,n,3));return np.clip(a,0,255)
COULEURS={'prune':('Prune','#372230','#55344d'),'bleu':('Bleu nuit','#1c3240','#335464'),'vert':('Vert','#22352b','#3d5a48'),'rouge':('Rouge','#451a1d','#6b3032'),'brun':('Brun','#33241c','#574030'),
 'noir':('Noir','#1a1918','#33302d'),'gris':('Gris perle','#6d6f70','#8b8d8b'),'creme':('Crème','#a8997c','#c6b99b'),'ocre':('Ocre','#7a5c2e','#a17f48'),'rose':('Rose ancien','#7b5251','#9d7470'),'turquoise':('Turquoise','#27504f','#46756f'),
 'bleu_or':('Bleu et or','#1c2f3d','#8a7340'),'vert_or':('Vert et or','#1f3128','#84743f'),'rouge_or':('Rouge et or','#43171a','#94703d'),'noir_or':('Noir et or','#191714','#7a663a'),'creme_bleu':('Crème et bleu','#b3a68a','#5f7684')}
def tous():
    o={}
    for m,f,h in(('feuillage',False,.10),('ovale',True,.20)):
        g=motif(f)
        for c,(_,a,b) in COULEURS.items(): o[f'papier_{m}_{c}']=tissu(g,a,b,halo=h)
    return o
