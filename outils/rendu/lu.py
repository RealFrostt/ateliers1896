"""Lumieres en images croisees : 32 pixels par bloc, deux plans a angle droit, la partie allumee a part (elle brille la nuit).
Un modele : 16 par bloc, y=0 au sol, le mur en z=-8, comme lf.py."""
import numpy as np
from math import *
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()])
FER2=hx('141416 1c1c1f 26272a 323437 414347 55585c');BRONZE=hx('1b110b 2c1c11 41291a 583a23 72502f 8d6a42');SOIE=hx('8c7356 a98d68 c5aa80 dcc598 ecdcb2 f6ebc8')
RAMPES=dict(ferb=FER2,bronzel=BRONZE,soie=SOIE);NOMS=dict(ferb='Fer',bronzel='Bronze',soie='Abat-jour')
FLA=hx('9c4426 cc6a2e e59a45 f3c56a fbe9a6');CI=hx('75674f 9c8c70 bdae8e d6cab0 e6dec8');PLOMB=hx('2c1d12');MECHE=hx('2e1e13')
V=dict(a=hx('8f6233 b5884c d3ad72'),r=hx('7a3b30 a1574a c07d68'),v=hx('4c5636 6b764c 8d9668'),i=hx('a88f66 cbb48a e4d3ab'))
FIXES=[FLA,CI,PLOMB,MECHE,*V.values()]                     # jamais teintes
BRILLE=[]                                                     # images qui brillent
class M:
    def __init__(s): s.f=[]
def vide(h,w): return np.zeros((h,w,4),'uint8')
def rang(o,y,a,L,ramp):
    for i,c in enumerate(L): o[y,a+i,:3]=ramp[int(c)];o[y,a+i,3]=255
def poser(m,im,x,y,z,ang,brille=0,xc=None):
    """un plan, centre en x,z ; seules les lignes pleines sont gardees"""
    r=np.where(im[...,3].any(1))[0];c=np.where(im[...,3].any(0))[0]
    if not len(r): return
    h,w=im.shape[:2];xc=w/2 if xc is None else xc;a,b=(c[0]-xc)/2,(c[-1]+1-xc)/2;y0,y1=y+(h-1-r[-1])/2,y+(h-r[0])/2;im=im[r[0]:r[-1]+1,c[0]:c[-1]+1].copy();k,s=cos(ang),-sin(ang)
    if brille: BRILLE.append(im)
    m.f.append((np.array([(x+a*k,y0,z+a*s),(x+b*k,y0,z+b*s),(x+b*k,y1,z+b*s),(x+a*k,y1,z+a*s)]),im,[(0,1),(1,1),(1,0),(0,0)],5))
def croix(m,im,x,y,z,ang=pi/4,brille=0):
    for i,q in enumerate(im if isinstance(im,(list,tuple)) else (im,im)): poser(m,q,x,y,z,ang+i*pi/2,brille)
def cierge(m,x,y,z,n,ang=pi/4,coulure=0):
    """bougie de deux pixels de large, n pixels de cire, et sa flamme"""
    o=vide(n+1,6)
    for i in range(n): c=min(4,int(1+i/(n-1)*4.6));rang(o,n-i,2,[min(4,c),max(0,c-1)],CI)
    o[1,3,3]=0;o[1,2,:3]=CI[4];o[2,3,:3]=CI[3];rang(o,0,2,[0],MECHE)
    if coulure: rang(o,n-1,4,[1],CI);rang(o,n-2,4,[2],CI)
    croix(m,o,x,y,z,ang);f=vide(6,6)
    for y_,a,L in((5,2,'43'),(4,1,'343'),(3,1,'232'),(2,2,'21'),(1,2,'1'),(0,2,'0')): rang(f,y_,a,L,FLA)
    croix(m,f,x,y+(n+1)/2,z,ang,1)
def dessin(L,ramp,h=32,w=24):
    o=vide(h,w)
    for y,a,t in L: rang(o,y,a,t,ramp)
    return o
def chandelle():
    m=M();croix(m,dessin([(31,1,'22345321'),(30,2,'234532'),(29,4,'32'),(28,4,'42'),(27,3,'2431'),(26,3,'3542'),(25,3,'2321'),(24,4,'31'),(23,4,'31'),(22,4,'42'),(21,3,'3431'),(20,4,'21'),(19,2,'344321')],FER2,w=10),0,0,0);cierge(m,0,6.5,0,11,coulure=1);return m
COUPE=[(0,2,'244321'),(1,3,'2431'),(2,4,'31')]
def candelabre():
    m=M();an=pi/4-.38;o=dessin([(31,8,'011344432110'),(30,10,'12344321'),(29,12,'2431'),(28,13,'42'),(27,12,'2431'),(26,12,'3542'),(25,12,'2431'),(24,13,'31'),(23,13,'42'),(22,13,'31'),(21,12,'2431'),(20,13,'42'),(19,13,'31'),(18,12,'2431'),(17,12,'3421'),(16,11,'244321')],FER2,w=28)
    for s in(-1,1):
        for x,y,k in((1,24,3),(2,24,4),(2,25,2),(3,25,3),(4,25,4),(5,25,3),(6,25,3),(7,24,3),(6,24,4),(8,23,3),(7,23,4),(8,22,4),(8,21,3),(9,21,2),(9,22,2),(1,21,3),(2,20,4),(3,20,3),(4,21,3),(4,22,2),(3,23,2)): rang(o,y,14+x if s>0 else 13-x,[k-(s>0)],FER2)
        X=22 if s>0 else 4;rang(o,20,X,'32',FER2);rang(o,19,X-1,'3431',FER2);rang(o,18,X,'32',FER2);rang(o,17,X-2,'244321',FER2)
    croix(m,o,0,0,0,an);cierge(m,0,8,0,10,an);r=4.5
    for i in range(4): t=an+i*pi/2;cierge(m,r*cos(t),7.5,-r*sin(t),8,an,i%2)
    return m
PIED=[(18,11,'31'),(19,11,'31'),(20,10,'2431'),(21,11,'31'),(22,10,'2431'),(23,9,'244321'),(24,9,'255321'),(25,9,'134210'),(26,10,'2321'),(27,11,'31'),(28,10,'2431'),(29,9,'244321'),(30,7,'0234443210'),(31,6,'012233322110')]
FAITE=[(1,11,'43'),(2,10,'2431')]
def abatjour():
    m=M();croix(m,dessin(FAITE+PIED,BRONZE),0,0,0);o=vide(32,24);c=11.5
    for y,w in zip(range(3,18),(5,6,6,7,7,7,8,8,8,9,9,9,10,10,10)):
        for x in range(12-w,12+w):
            e=abs(x-c)/w;t=(y-3)/14;pli=int((x-c)/w*6+20)%2;k=4.9-2.9*e**2.4-1.6*abs(t-.5)-.55*pli
            if y in(3,16): k=1.6-1.2*e
            if y in(4,15): k=2.9-1.6*e
            if y==17: k=2.2-1.4*e if x%2 else -9
            if k>-5: rang(o,y,x,[np.clip(round(k),0,5)],SOIE)
    croix(m,o,0,0,0,brille=1);return m
def vitrail():
    m=M();a=dessin(FAITE+[(16,0,'011233444444443332211000'),(17,11,'20')]+PIED,BRONZE);b=a.copy()
    for y in(17,19,21): rang(a,y,16,[4],BRONZE)
    croix(m,(a,b),0,0,0);L=[]
    for g in(0,1):
        o=vide(32,24);c=11.5
        for y,w in zip(range(3,16),(3,5,6,8,9,9,10,10,11,11,12,12,12)):
            for x in range(12-w,12+w):
                e=abs(x-c)/w;l=2 if e<.42 else 1 if e<.8 else 0;u=(x-c)/w*3+g*.5+9;pl=u-int(u)<3/w*.45;fx=(x+g*3)%6-2.5;d=abs(fx)+abs(y-13)
                q=PLOMB[0] if y in(6,10) else V['i'][l] if y<6 else (PLOMB[0] if pl else V['a'][l]) if y<10 else V['i'][l] if y==13 and abs(fx)<1 else V['r'][l] if d<2.6 else PLOMB[0] if y>13 and abs(fx)>2 else V['v'][l]
                o[y,x,:3]=q;o[y,x,3]=255
        L.append(o)
    croix(m,L,0,0,0,brille=1);return m
def au_mur(L):
    """bougies sur leur bras de fer. L : (x, y du haut de la coupe, cire)"""
    m=M()
    for i,(x,y,n) in enumerate(L):
        z=-5.4;croix(m,dessin([(0,1,'244321'),(1,2,'2431'),(2,3,'31'),(3,3,'42'),(4,2,'2431'),(5,3,'21')],FER2,6,8),x,y-3,z);cierge(m,x,y,z,n,coulure=i%2==0)
        o=dessin([(0,0,'44'),(1,0,'43333'),(2,0,'3222'),(3,0,'42'),(4,0,'3'),(5,0,'2')],FER2,6,6);poser(m,o,x,y-4,-8,-pi/2,xc=0)      # bras, vu de cote
        p=dessin([(0,1,'32'),(1,0,'3432'),(2,0,'3432'),(3,0,'3321'),(4,0,'3432'),(5,1,'31')],FER2,6,4);poser(m,p,x,y-4,-7.9,0)
    return m
# petits objets (remplacent les modeles de meubles/objets) et lumieres au mur (remplacent celles de lf.py)
OBJETS=dict(chandelle=chandelle,chandelier_cinq=candelabre,lampe_plissee=abatjour,lampe_vitrail=vitrail)
MUR=dict(bougies_deux=lambda:au_mur([(-3,5,9),(3,7,10)]),bougies_trois=lambda:au_mur([(-4.6,5,9),(0,7.4,11),(4.6,4.4,8)]))
NEUF=[('bougie_murale','Bougie au mur',lambda:au_mur([(0,6,11)]),12,[[5,1,8,11,16,16]])]
