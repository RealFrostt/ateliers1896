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
def fin(h,f0,f1,blocs=4,seed=5):
    """contraste faible, chaque pixel un peu different ; 4 x 4 blocs pour que l'irregularite ne se repete pas"""
    n=32*blocs;fl=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),1.8)[32:64,32:64];h=np.tile(h+.25*fl,(blocs,blocs));r=np.random.default_rng(seed)
    h=h/h.max()+r.normal(0,.055,(n,n));k=h.ravel().argsort().argsort().reshape(n,n)/(n*n-1);t=np.interp(k,[0,.10,.25,.5,.75,.9,1],[0,.07,.16,.34,.58,.78,1])
    t=np.clip(t,0,1);a=hx(f0)*(1-t[...,None])+hx(f1)*t[...,None];return np.clip(a*(1+r.normal(0,.013,(n,n,3))),0,255)
COULEURS={'prune':('Prune','#372230','#55344d'),'bleu':('Bleu nuit','#1c3240','#335464'),'vert':('Vert','#22352b','#3d5a48'),'rouge':('Rouge','#451a1d','#6b3032'),'brun':('Brun','#33241c','#574030'),
 'noir':('Noir','#1a1918','#33302d'),'gris':('Gris perle','#6d6f70','#8b8d8b'),'creme':('Crème','#a8997c','#c6b99b'),'ocre':('Ocre','#7a5c2e','#a17f48'),'rose':('Rose ancien','#7b5251','#9d7470'),'turquoise':('Turquoise','#27504f','#46756f'),
 'bleu_or':('Bleu et or','#1c2f3d','#6b603f'),'vert_or':('Vert et or','#1f3128','#686139'),'rouge_or':('Rouge et or','#43171a','#7d5733'),'noir_or':('Noir et or','#191714','#5f502f'),'creme_bleu':('Crème et bleu','#b3a68a','#778386')}
def tous():
    g=damas();return {f'papier_ovale_{c}':fin(g,a,b) for c,(_,a,b) in COULEURS.items()}
