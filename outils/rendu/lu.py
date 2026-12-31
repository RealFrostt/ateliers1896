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
# ------------------------------------------------ 0.26 : les autres luminaires, meme trait
OPALE=hx('85775a a8976f c6b48a dfcda3 eedfb8 f8ecca');FIXES.append(OPALE)
def gal(o,y0,L,ramp,cx=None,t=3.3,cote=1):
    """piece tournee vue de face : L = demi-largeurs, de haut en bas. Lumiere a gauche, arete claire la ou elle s'evase"""
    c=o.shape[1]/2 if cx is None else cx;n=len(ramp)-1
    for i,l in enumerate(L):
        up=L[i-1] if i else l;dn=L[i+1] if i<len(L)-1 else l;b=(l>up)*.9-(l>dn)*1.1
        for x in range(int(c-l),int(c+l)): e=(x+.5-c)/l;k=int(np.clip(round(t+b-2.3*abs(e+.35*cote)),0,n));o[y0+i,x,:3]=ramp[k];o[y0+i,x,3]=255
    return o
def trait(o,P,ramp,ep=2,t=3):
    """fer courbe : ligne brisee lissee, epaisseur en pixels ; le dessus prend la lumiere"""
    P=np.array(P,float)
    for _ in range(3): P=np.concatenate([P[:1],np.stack([P[:-1]*.75+P[1:]*.25,P[:-1]*.25+P[1:]*.75],1).reshape(-1,2),P[-1:]])
    S=set()
    for a,b in zip(P,P[1:]):
        for u in np.linspace(0,1,int(np.abs(b-a).max()*3)+2): q=a+(b-a)*u;S.add((int(floor(q[1])),int(floor(q[0]))))
    for y,x in S:
        for d in range(ep):
            if 0<=y+d<o.shape[0] and 0<=x<o.shape[1]: o[y+d,x,:3]=ramp[int(np.clip(t+(d==0)-(d==ep-1),0,len(ramp)-1))];o[y+d,x,3]=255
    return o
def maillons(m,y0,y1):
    n=int(round((y1-y0)*2));o=vide(n,4)
    for i in range(n):
        rang(o,n-1-i,1,'32' if i%4 in(0,3) else '',FER2)
        if i%4 in(1,2): rang(o,n-1-i,0,[4],FER2);rang(o,n-1-i,3,[2],FER2)
    croix(m,o,0,y0,0)
def lanterne(m,x,y,z,ramp=FER2,anse=0,ang=pi/4,pied=1):
    """lanterne a quatre carreaux : 12 a 16 pixels de large, 24 de haut. y : dessous"""
    h=25;o=vide(h,18);v=vide(h,18)
    for r in range(8,20):
        l=7 if r<12 else 6 if r<16 else 5
        for c in range(9-l,9+l):
            e=(c+.5-9)/l;d=hypot(e*1.1,(r-14.5)/7);k=5-3.2*d**1.5;v[r,c,:3]=OPALE[int(np.clip(round(k),0,5))];v[r,c,3]=255
    for r,a,L in((17,8,'43'),(16,8,'44'),(15,8,'34'),(14,8,'23'),(13,8,'1'),(12,9,'0')): rang(v,r,a,L,FLA)
    gal(o,0,[1,2,1,2,3,5,7,8],ramp);gal(o,20,[6,7,4,2,1][:5 if pied else 2],ramp)
    for r in range(8,20):
        l=7 if r<12 else 6 if r<16 else 5;rang(o,r,9-l,[4],ramp);rang(o,r,8+l,[1],ramp);v[r,[9-l,8+l],3]=0
    for r in(12,): rang(o,r,3,'3'*12,ramp);v[r,3:15,3]=0
    croix(m,o,x,y,z,ang);croix(m,v,x,y,z,ang,1)
def potence():
    m=M();lanterne(m,0,.6,1.2);o=vide(18,24);trait(o,[(0,3),(19,3)],FER2,2,3);trait(o,[(1,16),(3,10),(9,9),(12,5)],FER2,2,3);trait(o,[(7,8),(4,8),(4,5),(7,6)],FER2,1,3);trait(o,[(18,4),(18,7)],FER2,1,4);rang(o,1,19,'43',FER2);rang(o,2,20,'32',FER2)
    poser(m,o,0,7,-8,-pi/2,xc=0);p=vide(18,6);gal(p,0,[1,2,2,1,1,1,1,1,1,1,1,1,1,1,2,3,2,1],FER2);poser(m,p,0,7,-7.9,0);return m
def suspendue(p):
    m=M()
    if p in('milieu','gauche'): maillons(m,0,16);return m
    lanterne(m,0,.5,0);maillons(m,13,16);return m
def posee():
    m=M();lanterne(m,0,0,0,pied=0);m.f=[(v-np.array([0,1.5,0]),*r) for v,*r in m.f];o=vide(12,16);trait(o,[(3,11),(2,1),(14,1),(12,11)],FER2,1,3);poser(m,o,0,7.6,0,pi/4);return m
def bougeoir():
    m=M();o=vide(12,22);gal(o,0,[3,2,2,3,2,2,3,5,6,5],FER2);trait(o,[(16,8),(20,6),(18,2),(14,4)],FER2,1,3);croix(m,o[:10],0,0,0);cierge(m,0,5,0,11,coulure=1);return m
def candel3():
    """chandelier de fer a trois branches"""
    m=M();o=vide(32,28);gal(o,15,[3,2,1,1,2,1,1,1,2,1,1,2,1,2,4,5,6],FER2)
    for s in(-1,1):
        X=14+s*9;trait(o,[(14,22),(14+s*4,26),(14+s*9,25),(X,19)],FER2,1,3);trait(o,[(14+s*2,20),(14+s*5,20),(14+s*5,23),(14+s*3,23)],FER2,1,2);gal(o,17,[3,2,1],FER2,X)
    a=0;croix(m,o[:,7:21],0,0,0,a+pi/2);m.f.pop();poser(m,o,0,0,0,a);cierge(m,0,8.5,0,10,a+pi/4);cierge(m,-4.5,7.5,0,8,a+pi/4,1);cierge(m,4.5,7.5,0,8,a+pi/4);return m
def globe_(m,x,y,z,L,ang=pi/4,ramp=None,h0=0):
    """verre opale allume, vu de face : L = demi-largeurs de haut en bas"""
    ramp=OPALE if ramp is None else ramp;n=len(L);w=2*max(L);o=vide(n,w)
    for i,l in enumerate(L):
        for c in range(w//2-l,w//2+l): e=(c+.5-w/2)/l;k=5.2-2.4*abs(e)**2.2-1.6*abs(i/(n-1)-.55) if n>1 else 4;rang(o,i,c,[int(np.clip(round(k),0,5))],ramp)
    croix(m,o,x,y,z,ang,1)
def lampe():
    """lampe a petrole : pied de bronze, reservoir, globe d'opale, verre"""
    m=M();o=vide(32,20);gal(o,14,[2,3,2,5,6,6,5,3,1,2,1,1,2,3,4,6,7,7],BRONZE);croix(m,o,0,0,0);globe_(m,0,9,0,[2,2,2,4,6,7,8,8,9,9,9,8,7,5]);return m
def reverbere(p):
    m=M();o=vide(32,18)
    if p=='seul': gal(o,26,[2,2,3,4,5,6],FER2);croix(m,o,0,0,0);lanterne(m,0,3,0);return m
    if p=='droite': gal(o,0,[1]*14+[2,3,2,2,2,3,2,2,3,3,3,4,5,5,6,6,7,7],FER2)
    elif p=='milieu': gal(o,0,[1]*15+[2,2]+[1]*15,FER2)
    else: gal(o,26,[2,1,1,1,1,1],FER2);croix(m,o,0,0,0);lanterne(m,0,3,0);return m
    croix(m,o,0,0,0);return m
def suspension(m,R,y,ramp,n,h,cire=9):
    """cercle de bougies : n plans, deux bougies par plan ; h : hauteur du dessin en pixels, y : dessous"""
    w=4*R+8
    for i in range(n):
        o=vide(h,int(w));c=w/2;X=2*R;a=pi/8+i*pi/n
        for s in(-1,1): trait(o,[(c,h-6),(c+s*X*.45,h-1),(c+s*X,h-3),(c+s*X,h-9)],ramp,2,3);trait(o,[(c,2),(c+s*X*.2,h*.45),(c+s*X*.62,h-9),(c+s*X*.5,h-4)],ramp,1,3);gal(o,h-11,[3,2,1],ramp,c+s*X-(s>0)*0)
        poser(m,o,0,y,0,a)
        for s in(-1,1): cierge(m,s*R*cos(a),y+5.5,-s*R*sin(a),cire-(i%2),a,(i+s)%2)
    o=vide(h,10);gal(o,0,[1,1,2,1,1]+[1]*(h-14)+[2,3,4,4,3,2,1,2,1],ramp);croix(m,o,0,y,0)
def lustre(p):
    m=M()
    if p in('milieu','gauche'): maillons(m,0,16);return m
    suspension(m,6.4,0,FER2,3,24);maillons(m,12,16);return m
def lustre_cage(p):
    m=M()
    if p in('milieu','gauche'): maillons(m,0,16);return m
    suspension(m,11,-6,BRONZE,4,40,10);globe_(m,0,1,0,[2,4,5,6,6,6,5,4,2]);maillons(m,14,16);return m
def lanterne_hexa(p):
    m=M()
    if p in('milieu','gauche'): maillons(m,0,16);return m
    lanterne(m,0,.5,0,BRONZE);maillons(m,13,16);return m
def candelabre_pied(p):
    """candelabre sur pied, empilable"""
    m=M();o=vide(32,20)
    tete=lambda y:(lambda c:m.f.extend((v+np.array([0,y,0]),im,uv,d) for v,im,uv,d in c.f))(tete_())
    if p=='droite':
        gal(o,0,[1]*8+[2,3,2]+[1]*11,FER2)
        for s in(-1,1): trait(o,[(10,18),(10+s*3,24),(10+s*8,25),(10+s*8,30)],FER2,2,3)
        rang(o,31,1,'3432',FER2);rang(o,31,15,'3432',FER2)
    elif p=='milieu': gal(o,0,[1]*14+[2,3,3,2]+[1]*14,FER2)
    elif p=='gauche': tete(0);return m
    else: tete(1.5);gal(o,27,[2,3,4,5,6],FER2)
    croix(m,o,0,0,0,pi/4-.38);return m
def tete_():
    m=M();an=pi/4-.38;o=vide(32,30);gal(o,16,[4,3,1,1,2,1,1,2,3,2,1,1,2,1,1,1],FER2)
    for s in(-1,1): X=15+s*11;trait(o,[(15,24),(15+s*5,29),(15+s*11,28),(X,21)],FER2,2,3);trait(o,[(15+s*2,21),(15+s*6,21),(15+s*6,25),(15+s*3,25)],FER2,1,2);gal(o,18,[3,2,1],FER2,X)
    croix(m,o,0,0,0,an);cierge(m,0,8,0,10,an);r=5.5
    for i in range(4): t=an+i*pi/2;cierge(m,r*cos(t),7,-r*sin(t),8,an,i%2)
    return m
def tulipe():
    m=M();o=vide(18,18);trait(o,[(0,8),(4,2),(12,1),(13,6)],BRONZE,2,3);trait(o,[(2,12),(6,12),(6,8),(3,8)],BRONZE,1,3);poser(m,o,0,4.5,-8,-pi/2,xc=0)
    p=vide(16,8);gal(p,0,[1,2,2,3,3,3,3,3,3,3,2,2,3,2,1,1],BRONZE);poser(m,p,0,4,-7.9,0);b=vide(4,8);gal(b,0,[1,2,3,3],BRONZE);z=-8+13/2;croix(m,b,0,9.5,z);globe_(m,0,5.5,z,[3,3,4,4,5,5,5,6]);return m
def lecture():
    m=M();o=vide(16,26);trait(o,[(0,8),(5,13),(14,12),(18,5)],BRONZE,2,3);trait(o,[(3,4),(7,4),(8,8),(4,9)],BRONZE,1,3);poser(m,o,0,2,-8,-pi/2,xc=0);p=vide(16,8);gal(p,0,[1,2,3,3,3,3,3,3,3,3,3,3,3,2,2,1],BRONZE);poser(m,p,0,2,-7.9,0)
    z=1.;b=vide(10,12);gal(b,0,[2,3,4,5,5,5,4,3,2,1],BRONZE);croix(m,b,0,3.6,z);globe_(m,0,8.6,z,[2,3,3,3,2]);c=vide(9,20);gal(c,0,[1,2,3,3,5,6,7,8,9],BRONZE);croix(m,c,0,11,z);globe_(m,0,10.5,z,[8]);return m
def lampadaire():
    m=M();o=vide(64,24);gal(o,26,[1]*10+[2,3,3,2]+[1]*12+[2,3,2]+[1]*2+[2,3,4,6,8,9,9],BRONZE);croix(m,o,0,0,0);b=vide(9,12);gal(b,0,[2,3,4,5,5,4,3,2,1],BRONZE);croix(m,b,0,18,0);globe_(m,0,22,0,[2,2,2,2,5,7,8,9,10,10,11,11,11]);return m
# theiere et tasse : petit volume d'ivoire a filets bleus (essai valide par l'auteur)
IVO=hx('8d8371 b5aa94 d2c8b2 e6dec9 f3edda');AZ=hx('3c5277 5a7299 86a0bd');ORF=hx('6e4f28 93702f b8923f d8b862');FIXES+=[IVO,AZ,ORF]
def tour_(m,prof,dess,n=8,dens=4):
    """volume tourne, 64 pixels par bloc. prof : (hauteur, rayon) en seiziemes"""
    for (y0,a),(y1,b) in zip(prof,prof[1:]):
        h=max(1,round(hypot(y1-y0,b-a)*dens));w=max(1,round(2*max(a,b)*sin(pi/n)*dens))
        for i in range(n):
            t0,t1=2*pi*(i+.5)/n,2*pi*(i+1.5)/n;yy,xx=np.mgrid[:h,:w];im=vide(h,w);im[...,:3]=dess((i+(xx+.5)/w)/n,y1+(y0-y1)*(yy+.5)/h);im[...,3]=255;P=lambda t,r,y:(r*sin(t),y,r*cos(t))
            m.f.append((np.array([P(t0,a,y0),P(t1,a,y0),P(t1,b,y1),P(t0,b,y1)]),im,[(0,1),(1,1),(1,0),(0,0)],0))
def anse_(m,pts,r,b=3):
    P=[np.array(p,float) for p in pts]
    for i,(a,e) in enumerate(zip(P,P[1:])):
        ra,rb=(r[i],r[i+1]) if isinstance(r,(list,tuple)) else (r,r);t=e-a;L=np.linalg.norm(t);t/=L;n=np.array([-t[1],t[0],0]);z=np.array([0,0,1.]);h=max(1,round(L*4))
        for s1,s2,c in((n,z,1),(z,-n,0),(-n,-z,-1),(-z,n,0)): im=vide(h,2);im[...,:3]=IVO[int(np.clip(b+c,0,4))];im[...,3]=255;m.f.append((np.array([a+ra*(s1+s2),a+ra*(s2-s1),e+rb*(s2-s1),e+rb*(s1+s2)]),im,[(0,1),(1,1),(1,0),(0,0)],1))
def porcelaine(H,fleurs=((.24,0),(.46,4)),bandes=(.07,.64),or_=.70):
    def f(u,y):
        px=np.floor(u*56).astype(int);py=np.floor(y*4).astype(int);h=H*4;o=IVO[np.where(y>H*.72,4,3)-((px*7+py*5)%13==0)].copy()
        for g,d in fleurs: a=(px+d)%8-3;b=py-round(h*g);o[np.abs(a)+np.abs(b)==1]=AZ[1];o[(a==0)&(b==0)]=ORF[3];o[(np.abs(a)==1)&(b==-1)]=AZ[0]
        for g in bandes: o[py==round(h*g)]=AZ[0]
        o[py==round(h*or_)]=ORF[2];return o
    return f
def theiere():
    m=M();tour_(m,[(0,.95),(.25,1.1),(.5,.9),(1.1,1.8),(2.2,2.1),(3.1,1.6),(3.3,1.2),(3.8,.75),(4.,.3)],porcelaine(4.4));tour_(m,[(4.,.42),(4.4,.42),(4.6,.05)],lambda u,y:ORF[np.where(y>4.3,3,2)],6);anse_(m,[(1.7,1.3,0),(2.7,1.7,0),(3.1,2.7,0),(3.8,3.3,0)],[.42,.34,.27,.24]);anse_(m,[(-1.6,2.9,0),(-2.7,3.1,0),(-3.2,2.3,0),(-2.8,1.4,0),(-1.9,1.1,0)],.2);return m
def tasse():
    m=M();s=porcelaine(1,(),(.5,),.9);tour_(m,[(0,1.1),(.4,2.1),(.36,.02)],lambda u,y:IVO[np.where(y>.3,4,3)]);tour_(m,[(.35,.6),(.8,1.),(1.9,1.35)],porcelaine(1.9,((.55,0),),(.3,),.95))
    tour_(m,[(1.9,1.35),(1.6,1.2),(1.61,.02)],lambda u,y:np.where((y>1.62)[...,None],IVO[2],np.array([104,58,30])));anse_(m,[(1.2,1.6,0),(1.9,1.6,0),(1.9,1.,0),(1.1,.9,0)],.15);return m
OBJETS=dict(chandelle=chandelle,chandelier_cinq=candelabre,lampe_plissee=abatjour,lampe_vitrail=vitrail,theiere=theiere,tasse=tasse)
MUR=dict(bougies_deux=lambda:au_mur([(-3,5,9),(3,7,10)]),bougies_trois=lambda:au_mur([(-4.6,5,9),(0,7.4,11),(4.6,4.4,8)]),
 lanterne_potence=potence,lanterne_suspendue=suspendue,lanterne_posee=posee,bougeoir=bougeoir,chandelier=candel3,lampe_abatjour=lampe,reverbere=reverbere,lustre_fer=lustre,candelabre=candelabre_pied,
 lanterne_hexa=lanterne_hexa,lustre_cage=lustre_cage,applique_bras=lecture,applique_tulipe=tulipe,lampadaire=lampadaire)
NEUF=[('bougie_murale','Bougie au mur',lambda:au_mur([(0,6,11)]),12,[[5,1,8,11,16,16]])]
if __name__=='__main__':
    import oeil;L=[];U=lambda m,dy=0:[(v/16+np.array([0,dy,0]),im,uv,1 if d in(1,5) else 0,d in(0,1)) for v,im,uv,d in m.f]
    def vue(n,Q,e,f=58): o=oeil.Oeil(Q);L.append((f'{n} {len(Q)}',o,o.c+np.array(e)*o.R,o.c,f))
    for n in('bougeoir','chandelier','lampe_abatjour','lanterne_posee','lanterne_potence','applique_bras','applique_tulipe','lampadaire'): vue(n,U(MUR[n]()),(.7,.35,1.9))
    for n,h in(('lanterne_suspendue',2),('lanterne_hexa',2),('lustre_fer',2),('lustre_cage',2),('reverbere',3),('candelabre',3)): vue(n,sum((U(MUR[n]('droite' if y==0 else 'gauche' if y==h-1 else 'milieu'),y) for y in range(h)),[]),(.7,.3,1.9))
    vue('candelabre seul',U(MUR['candelabre']('seul')),(.7,.3,1.9));vue('reverbere seul',U(MUR['reverbere']('seul')),(.7,.3,1.9));vue('theiere',U(theiere()),(.5,.7,1.9));vue('tasse',U(tasse()),(.5,1.,1.9))
    oeil.planche(L,400,5).save('/tmp/v.png')
