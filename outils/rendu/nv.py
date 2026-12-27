"""rend les nouvelles pieces avec le code Java du mod. A lancer depuis /tmp/e/f"""
import sys;sys.path.insert(0,'/tmp/e/f');sys.path.insert(0,'/home/claude/accordage/outils')
from sb import *
import peintre
st(2);KN='/tmp/e/k/n';NOMS=list(peintre.IMAGES)
tex('rb',AP['rose_brun']);tex('bv',AP['blanc_veine'])


B=('v_cadre','v_champ','v_champ','x');BO=('v_cadre','v_champ','ore','x');T=('t_p','t_d','ore','x');RB=('rb','v_champ','ore','x');CR_=('creme','creme','ore','x')
class Nv(Mo):
    def emet(s):
        r=subprocess.run(['java','-cp',KN,'Monde'],input='\n'.join(s.l),capture_output=True,text=True);print('\n'.join(l for l in r.stderr.split('\n') if 'Picked' not in l and l))
        for l in r.stdout.split('\n'):
            if not l: continue
            v=l.split();m=s.m[' '.join(v[:3])];f=list(map(float,v[3:23]));k=int(v[23]);p=np.array(f[:12]).reshape(4,3);u=np.array(f[12:20]).reshape(4,2);b=[int(t) for t in v[:3]]
            if k>=32:
                n=NOMS[k-32];a,mode=peintre.IMAGES[n];t='im_'+n
                if t not in TX: TX[t]=a[...,:3]
                if mode==1:
                    if abs(u[0]-u[2]).min()<.5: continue
                    o=p[np.argmin(np.hypot(u[:,0],u[:,1]))];X=p[np.argmin(np.hypot(u[:,0]-1,u[:,1]))]-o;Y=p[np.argmin(np.hypot(u[:,0],u[:,1]-1))]-o
                    for y in range(32):
                        x=0
                        while x<32:
                            if a[y,x,3]>99:
                                e=x
                                while e<32 and a[y,e,3]>99:e+=1
                                q=[o+X*i/32+Y*j/32 for i,j in((x,y),(e,y),(e,y+1),(x,y+1))];w=[(i/32,j/32) for i,j in((x,y),(e,y),(e,y+1),(x,y+1))];s.g.tri(q[0],q[1],q[2],w[0],w[1],w[2],t);s.g.tri(q[0],q[2],q[3],w[0],w[2],w[3],t);x=e
                            else: x+=1
                    continue
                # le verre : on ne garde que les pixels poses ; le reste est du bois, dessine a part
                if mode==2:
                    if t+'v' not in TX: TX[t+'v']=a[...,:3]
                    o=p[np.argmin(np.hypot(u[:,0],u[:,1]))];X=p[np.argmin(np.hypot(u[:,0]-1,u[:,1]))]-o;Y=p[np.argmin(np.hypot(u[:,0],u[:,1]-1))]-o
                    for y in range(32):
                        x=0
                        while x<32:
                            if a[y,x,3]>0:
                                e=x
                                while e<32 and a[y,e,3]>0:e+=1
                                q=[o+X*i/32+Y*j/32 for i,j in((x,y),(e,y),(e,y+1),(x,y+1))];w=[(i/32,j/32) for i,j in((x,y),(e,y),(e,y+1),(x,y+1))];s.g.tri(q[0],q[1],q[2],w[0],w[1],w[2],t);s.g.tri(q[0],q[2],q[3],w[0],w[2],w[3],t);x=e
                            else: x+=1
                    continue
            else:
                n=np.cross(p[2]-p[0],p[3]-p[1]);an=np.abs(n);d=(b[0]%8,b[2]%8) if an[1]>=max(an[0],an[2]) else (b[2]%8,-b[1]%8) if an[0]>an[2] else (b[0]%8,-b[1]%8);u=u+d;t=m[k%8] if k%8<4 else 'plomb'
                q=round(float(v[24])*20)/20
                if q!=1:
                    nm=f'{t}@{q}'
                    if nm not in TX: TX[nm]=np.clip(TX[t].astype(float)*q,0,255).astype('uint8')
                    t=nm
            s.g.tri(p[0],p[1],p[2],u[0],u[1],u[2],t);s.g.tri(p[0],p[2],p[3],u[0],u[2],u[3],t)
    def kit(s,p,w,h,x,y,z,m,mir=0,tour=0):
        for i in range(w):
            for j in range(h): s.p(p,x+(-i if mir else i),y+j,z,m,tour,1,mir,0,i,j)
def sol(w,x0,z0,x1,z1,m='parquet'): w.g.quad((x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1),m,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
def salon(out):
    w=Nv();L,Z,H=22,9,8;sol(w,0,0,L,Z)
    def mur(x,y): w.bloc(x,y,-1,x+1,y+1,0,'papier_ovale_vert')
    occ={}
    fx=6
    for y in range(7): occ[fx,y]=occ[fx+4,y]='ENCADREMENT_PIED' if y==0 else 'ENCADREMENT_ANGLE' if y==6 else 'ENCADREMENT_MONTANT'
    for i in(1,2,3): occ[fx+i,6]='ENCADREMENT_CLE' if i==2 else 'ENCADREMENT_LINTEAU';occ[fx+i,1]='ENCADREMENT_APPUI';[occ.__setitem__((fx+i,y),'VITRE') for y in range(2,6)]
    for x in(18,19):
        for y in(1,2,3,4): occ[x,y]='NICHE'
    for x in(0,5,11,17,21): [occ.__setitem__((x,y),'COLONNE_MURALE_CARREE') for y in range(H-1)] if x in(0,21) else 0
    for x in range(L):
        for y in range(H):
            o=occ.get((x,y))
            if o=='VITRE':
                i=x-fx-1
                if y<4: w.p('VITRAIL_LANCETTE',x,y,-1,BO)
                elif i<2: w.p('VITRAIL_ROSACE',x,y,-1,BO)
                else: w.p('VITRAIL_LANCETTE',x,y,-1,BO)
            elif o: w.p(o,x,y,-1,('t_p','papier_ovale_vert' if y>1 else 'v_cadre','ore','x') if 'COLONNE' in o else CR_ if o=='NICHE' else BO,0,15,0,0,0,0)
            elif y==H-1: w.p('CORNICHE',x,y,-1,B,0,15)
            elif y<2: w.p('LAMBRIS',x,y,-1,B,0,15)
            else: mur(x,y)
    for z in range(Z):
        for x,t in((-1,3),(L,1)):
            for y in range(H):
                if y==H-1: w.p('CORNICHE',x,y,z,B,t,15)
                elif y<2: w.p('LAMBRIS',x,y,z,B,t,15)
                else: w.bloc(x,y,z,x+1,y+1,z+1,'papier_ovale_vert')
    for x in range(1,5):
        for y in range(7): w.p('PLACARD' if y==0 else 'CORNICHE' if y==6 else 'BIBLIOTHEQUE_OBJET' if (x,y) in((2,3),(4,5),(3,1)) else 'BIBLIOTHEQUE',x,y,0,B if y else BO,0,1 if y<6 else 15,0,0,(x+y)%3)
    for y in range(6): w.p('RIDEAU_RETENU' if y<2 else 'RIDEAU',fx,y,0,B,0,1);w.p('RIDEAU_RETENU' if y<2 else 'RIDEAU',fx+4,y,0,B,0,1,1)
    for i in range(5): w.p('LAMBREQUIN',fx+i,6,0,BO,0,1)
    c=12
    for x in(c,c+4): [w.p(p,x,y,0,RB,0,15) for y,p in enumerate(('CHEMINEE_PIED','CHEMINEE_JAMBAGE','CHEMINEE_TETE'))]
    for i in(1,2,3): w.p('CHEMINEE_CLE' if i==2 else 'CHEMINEE_LINTEAU',c+i,2,0,RB,0,15);[w.p('TRUMEAU',c+i,y,0,BO,0,1) for y in(4,5,6)]
    for i in(1,2,3):
        for y in(0,1): w.m[f'{c+i} {y} -1']=RB;w.l=[l for l in w.l if not l.startswith(f'P LAMBRIS {c+i} {y} -1 ')];w.p('FOYER',c+i,y,-1,RB,0,15)
    for i in range(5): w.p('CHEMINEE_TABLETTE',c+i,3,0,RB)
    w.p('SOCLE',19,0,0,RB,0,15)
    for x in range(5,17):
        for z in range(3,8): w.p('TAPIS_MOTIF' if x in(10,11) and z in(5,6) else 'TAPIS',x,0,z,B)
    for x in range(L):
        for z in range(Z): w.p('PLAFOND_SOLIVES',x,H,z,B)
    w.rendu(out,(11,3.3,14.6),(11,3.8,0),52,1800,900,sun=(0,1,0),sI=0,amb=1.16,aod=.7,ss=2)
def kits(out):
    w=Nv();x=0;P_=[('ARCHE_MONTANT',1,1),('ARCHE_ANGLE',1,1),('ARCHE_ANGLE_HAUT',1,2),('ARCHE_ANGLE_LARGE',2,1),('ARCHE_ANGLE_GRAND',2,2),('ARCHE_ANGLE_TRES_LARGE',3,2),('ARCHE_OGIVE',2,2),('ARCHE_LOBES',2,2),('ARCHE_CONTRE_COURBE',1,1),('ARCHE_LINTEAU',1,1),('ARCHE_CLE',1,1),('ARCHE_POINTE',2,2)]
    P2=[('ARCHE_PLEIN',1,1),('ARCHE_RETOMBEE',2,1),('ARCHE_OEIL',2,2),('ARCHE_AJOURE',1,1),('ARCHE_RAMPANT',1,2),('ARCHE_PENDENTIF',1,1),('ARCHE_CONSOLE',1,1),('ARCHE_TABLETTE',1,1),('COLONNE_CARREE',1,3),('CONSOLE_GALERIE',1,1),('CHEMINEE_TABLETTE',1,1),('SOCLE',1,1)]
    P3=[('TRONCON_MONTANT',1,1),('TRONCON_DEPART',1,2),('TRONCON_RAIDE',1,2),('TRONCON_COUDE_HAUT',2,3),('TRONCON_DIAGONALE',1,1),('TRONCON_COUDE_BAS',3,2),('TRONCON_DOUCE',2,1),('TRONCON_ARRIVEE',2,1),('TRONCON_LINTEAU',1,1)]
    for r,l in enumerate((P_,P2,P3)):
        x=0
        for p,a,b in l:
            if p in('COLONNE_CARREE','CONSOLE_GALERIE','CHEMINEE_TABLETTE','SOCLE'): [w.p(p,x,8-r*4+j,0,T) for j in range(b)]
            else: w.kit(p,a,b,x,8-r*4,0,T)
            x+=a+1
    w.rendu(out,(15,7.5,32),(14.3,5.5,0),28,1900,850,sun=(-.5,.45,.7),sI=.5,amb=.88,aod=.8,ss=2)
def goth(out):
    w=Nv();sol(w,-1,0,16,5)
    for x in range(15):
        for y in range(4): w.p('GOTHIQUE' if 3<=x<8 else 'LAMBRIS' if x<11 else 'GOTHIQUE',x,y if x<11 or y<2 else 6,-1,B if x<11 else BO,0,15)
    w.rendu(out,(6,2.2,8.5),(6,1.95,0),64,1500,680,sun=(-.5,.45,.7),sI=.45,amb=.88,aod=.8,ss=2)
def plaf(out):
    from PIL import Image
    W=Image.new('RGB',(1800,1000));N=('GRANDS','PETITS','SOLIVES','VOLIGES','LOSANGES','PLATRE')
    for k,n in enumerate(N):
        w=Nv()
        for x in range(9):
            for z in range(6): w.p('PLAFOND_'+n,x,4,z,B if n!='PLATRE' else ('creme','creme','ore','x'),1 if n=='SOLIVES' else 0)
            for y in range(4): w.bloc(x,y,-1,x+1,y+1,0,'papier_ovale_vert')
        w.rendu('pl.png',(4.5,1,9.6),(4.5,3.4,2.6),64,600,500,sun=(0,1,0),sI=0,amb=1.15,aod=.9,ss=2);W.paste(Image.open('pl.png'),(k%3*600,k//3*500))
    W.save(out)
if __name__=='__main__':
    for q in sys.argv[1:]: globals()[q](f'nv-{q}.png')
