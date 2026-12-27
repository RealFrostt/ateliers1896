from nv import *
import collections
def mesure(lab,f):
    w=Nv();f(w);r=subprocess.run(['java','-cp',KN,'Monde'],input='\n'.join(w.l),capture_output=True,text=True);n=len([l for l in r.stdout.split('\n') if l]);b=len(w.m);print(f'{lab:34s} blocs {b:4d}  faces {n:6d}  par bloc {n/b:6.1f}')
def mur(p,H=4,W=8,c=15):
    def f(w):
        for x in range(W):
            for y in range(H): w.p(p,x,y,0,B,0,c); 
        for x in range(-1,W+1):
            for y in range(-1,H+1): w.l.append(f'B {x} {y} -1')
        for y in range(H): w.l.append(f'B -1 {y} 0');w.l.append(f'B {W} {y} 0')
        for x in range(W): w.l.append(f'B {x} -1 0');w.l.append(f'B {x} {H} 0')
    return f
for p in('GOTHIQUE','LAMBRIS','PANNEAU','INCRUSTE','PLINTHE','CIMAISE','CORNICHE','PILASTRE','DEMI_LUNE','ENCADREMENT_MONTANT','ENCADREMENT_ANGLE','ENCADREMENT_CLE','CHEMINEE_TETE','NICHE','TRUMEAU','BIBLIOTHEQUE','PLACARD'): mesure(p,mur(p))
def lib(p,W,H,h=0):
    def f(w):
        for x in range(W):
            for y in range(H): w.p(p,x,y,0,B)
    return f
for p,W,H in(('CLAUSTRA',8,4),('EPIS',8,1),('CRETE',8,1),('FRISE_CERCLES',8,1),('RAMPE',8,1),('BALUSTRADE',8,1),('COLONNE',1,8),('COLONNE_CARREE',1,8),('VITRAIL_LANCETTE',8,4),('VITRAIL_ROSACE',8,4),('VITRAGE',8,4),('RIDEAU',8,4),('TAPIS',8,1)): mesure(p,lib(p,W,H))
for p in('GRANDS','PETITS','SOLIVES','VOLIGES','LOSANGES','PLATRE','CAISSONS'):
    def f(w):
        for x in range(9):
            for z in range(9): w.p('PLAFOND_'+p,x,0,z,B)
    mesure('PLAFOND_'+p,f)
for p,L,H in(('DENTELLE',6,3),('ACCOLADE',6,4),('ARC_CHARPENTE',7,3),('ARC_CHARPENTE',10,4)):
    def f(w):
        for i in range(L):
            for j in range(H): w.p(p,i,j,0,B,0,1,0,L,i,j)
    mesure(f'{p} {L}',f)
