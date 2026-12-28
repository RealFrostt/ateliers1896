"""Compile les meubles recus (meubles/recus) et les petits decors dessines (mj.py, dc.py) pour le mod. A relancer a la main ; ses sorties sont dans src/main/resources.
Une image par partie, en nuances neutres : la couleur d'une matiere est donnee par le code a l'affichage. Aucune image de plus par couleur."""
import json,struct,gzip,sys,pathlib,hashlib
import numpy as np
from math import *
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import dc,mj,pd,boucher,raccords,de
from mj import *
R=pathlib.Path(__file__).resolve().parents[2];S=R/'src/main/resources';REC=R/'meubles/recus'
OG=['Sièges et lits','Tables et bureaux','Rangements','Objets et décors']
# id : nom, onglet, largeur, profondeur, sorte. sorte : bout (s'allonge), centre (3 de large, centre au milieu), mur, objet (sans collision)
D={}
for l in '''fauteuil_club|Fauteuil club|0
fauteuil_club_haut|Fauteuil club haut|0
fauteuil_oreilles|Fauteuil à oreilles|0
fauteuil_balustres|Fauteuil à balustres|0
fauteuil_bureau|Fauteuil de bureau|0
chaise_velours|Chaise en velours|0
chaise_cuir|Chaise en cuir|0
chaise_bois|Chaise en bois|0
chaise_barreaux|Chaise à barreaux|0
canape_sculpte|Canapé sculpté|0|1|1|bout
canape_chesterfield|Canapé Chesterfield|0|1|1|bout
banquette|Banquette|0|1|1|bout
banc_gothique|Banc gothique|0|1|1|bout
banc_ecole|Banc d'école|0|1|1|bout
pouf|Pouf à franges|0
tabouret|Tabouret|0
tabouret_simple|Tabouret simple|0
tabouret_haut|Tabouret haut|0
lit_baldaquin|Lit à baldaquin|0|2|2
lit_simple|Lit simple|0|1|2
table_ecole|Table d'école|1|1|1|bout
table_ronde|Table ronde|1
table_basse|Table basse|1
table_echecs|Table d'échecs|1
table_chevet|Table de chevet|1
gueridon|Guéridon|1
console|Console|1|2|1
bureau_ministre|Bureau ministre|1|2|1
bureau_cuir|Bureau à gradin|1|2|1
bureau_simple|Bureau simple|1|2|1
bureau_arcades|Bureau à arcades|1|2|1
bureau_gothique|Bureau gothique|1|2|1
lutrin|Lutrin|1
armoire_gothique|Armoire gothique|2|2|1
armoire_simple|Armoire simple|2
buffet_gothique|Buffet gothique|2|2|1
cabinet_gothique|Cabinet gothique|2|2|1
commode|Commode|2|2|1
commode_simple|Commode simple|2
vitrine|Vitrine|2|2|1
vitrine_plate|Vitrine plate|2|2|1
etagere_murale|Étagère murale|2|1|1|mur
coffre|Coffre|2
malle|Malle|2
valises|Valises|2
caisse|Caisse|2
tonneau|Tonneau|2
boites_chapeau|Boîtes à chapeau|2
tableau_noir|Tableau noir|3
tableau_haut|Tableau noir haut|3
tableau_large|Grand tableau noir|3|3|1|centre
tableau_triple|Tableau noir triple|3|3|1|centre
globe_sur_pied|Globe sur pied|3
sphere_armillaire|Sphère armillaire|3
telescope|Télescope|3
horloge|Horloge comtoise|3
poele|Poêle|3
chaudron|Chaudron|3
chaudrons_empiles|Chaudrons empilés|3
armure_elfe_lance|Armure à la lance|3
armure_elfe_plateau|Armure au plateau|3
casque_plume|Casque à plumes|3
obelisque|Obélisque|3
cloche_papillon|Papillon sous cloche|3
coupe_argent|Coupe en argent|3
coupe_couverte|Coupe couverte|3
coupe_torsadee|Coupe torsadée|3
plaque_murale|Plaque murale|3|1|1|mur
gravure_murale|Gravure murale|3|1|1|mur
service_the|Service à thé|3
encrier_parchemins|Encrier et parchemins|3
pile_livres|Pile de livres|3
pile_livres_haute|Haute pile de livres|3'''.split('\n'):
    p=l.split('|');D[p[0]]=dict(nom=p[1],onglet=int(p[2]),l=int(p[3]) if len(p)>3 else 1,d=int(p[4]) if len(p)>4 else 1,sorte=p[5] if len(p)>5 else '')
assert set(D)=={p.name for p in REC.iterdir() if p.is_dir()},set(D)^{p.name for p in REC.iterdir() if p.is_dir()}
FIXES={'verre','encre','noir','flamme','papier','sable','pambre','pvert','pviolet','ivoire','mer'}
RAMPES={n:mj.R13[i] for i,n in enumerate(pd.NOMS)}
RAMPES.update({k:v.astype(float) for k,v in TE.items()})
ALIAS={'or_':'or','cognac':'cuir','ocre2':'ocre'}
MAT,CODE=[],{}
for k,v in list(TE.items())+[(k,v) for k,v in RAMPES.items()]:
    k=ALIAS.get(k,k)
    if k in FIXES: continue
    for i,c in enumerate(np.asarray(v).round().astype(int)):
        c=tuple(int(x) for x in c)
        if c not in CODE: CODE[c]=(k,i)
NOM_MAT=dict(bois='Bois',chene='Bois',cuir='Cuir',fer='Fer',fonte='Fonte',argent='Argent',terre='Terre cuite',feuille='Feuillage',lavande='Fleurs',rose='Fleurs',lin='Tissu clair',parch='Papier',vert='Tissu',rouge='Tissu',bleu='Tissu',ocre='Tissu',cuivre='Cuivre',sauge='Tissu');NOM_MAT['or']='Dorure'
HAUT={}
for k,v in RAMPES.items():
    if ALIAS.get(k,k) not in HAUT: HAUT[ALIAS.get(k,k)]=np.asarray(v[12],float).round()
HAUT['fixe']=np.array([255,255,255.])
CORR={'fixe':[1,1,1]}   # une teinture doit rester de sa couleur dans les tons moyens, quelle que soit la matiere d'origine
for k,v in RAMPES.items():
    k=ALIAS.get(k,k)
    if k not in CORR: q=(np.asarray(v,float)[4:9]/HAUT[k]).mean(0);CORR[k]=[round(float(x),3) for x in (q@[.3,.59,.11])/q]
_an={}
def analyser(im):
    """image -> (matiere par pixel, couleur neutre, alpha)"""
    k=id(im)
    if k in _an: return _an[k][1]
    a=np.asarray(im).astype(int);h,w=a.shape[:2];noms=['fixe'];m=np.zeros((h,w),int);n=a[...,:3].astype(float);cl=(a[...,0]<<16)|(a[...,1]<<8)|a[...,2]
    for c in np.unique(cl[a[...,3]>0]):
        q=CODE.get((int(c>>16),int(c>>8&255),int(c&255)))
        if q is None: continue
        if q[0] not in noms: noms.append(q[0])
        K=cl==c;m[K]=noms.index(q[0]);n[K]=np.minimum(255,np.array([c>>16,c>>8&255,c&255])/HAUT[q[0]]*255)
    _an[k]=(im,(noms,m,n.round().astype(int),a[...,3]>0));return _an[k][1]
# ------------------------------------------------ planches
COTE=1024;planches=[];ilots={}
def ranger(L):
    """L : [(image RGBA)] -> [(planche, x, y)], rangement par etageres, un pixel de bord repete"""
    o=[None]*len(L);y=x=hh=0;p=-1
    for i in sorted(range(len(L)),key=lambda i:(-L[i].shape[0],-L[i].shape[1])):
        h,w=L[i].shape[0]+2,L[i].shape[1]+2
        if p<0 or (x+w>COTE and y+hh+h>COTE): planches.append(np.zeros((COTE,COTE,4),'uint8'));p+=1;x=y=hh=0
        if x+w>COTE: x=0;y+=hh;hh=0
        if hh==0: hh=h
        q=np.pad(L[i],((1,1),(1,1),(0,0)),mode='edge');planches[p][y:y+h,x:x+w]=q;o[i]=(p,x+1,y+1);x+=w
    return o
MODELES=[];FILE=[];CONT={}
def ilot(px):
    k=hashlib.md5(px.tobytes()+str(px.shape).encode()).hexdigest()
    if k not in CONT: CONT[k]=len(FILE);FILE.append(px)
    return CONT[k]
stat=dict(faces=0,couches=0)
def modele(nom,quads,mats):
    """quads : (points en blocs, image, uv 0-1, deux cotes, ombre du jeu)"""
    Q=[]
    for v,im,uv,dbl,omb in quads:
        noms,m,n,a=analyser(im);h,w=a.shape;u0,v0=uv.min(0);u1,v1=uv.max(0)
        x0,x1=max(0,floor(u0*w+1e-4)),min(w,max(floor(u0*w+1e-4)+1,ceil(u1*w-1e-4)));y0,y1=max(0,floor(v0*h+1e-4)),min(h,max(floor(v0*h+1e-4)+1,ceil(v1*h-1e-4)))
        if x0>=w: x0,x1=w-1,w
        if y0>=h: y0,y1=h-1,h
        A=a[y0:y1,x0:x1]
        if not A.any(): continue
        M_=m[y0:y1,x0:x1];N=n[y0:y1,x0:x1];c=np.bincount(M_[A],minlength=len(noms));o=[i for i in np.argsort(-c,kind='stable') if c[i]]
        # la matiere la plus etendue d'abord, les autres par-dessus, sur la meme face
        for r,i in enumerate(o):
            px=np.dstack([N,np.where(A if r==0 else A&(M_==i),255,0)]).astype('uint8')
            if r: px[px[...,3]==0]=0
            Q.append((v,ilot(px),(uv*[w,h]-[x0,y0]),mats.setdefault(noms[i],len(mats)),(1 if dbl==1 else 0)|(2 if omb else 0)|(4 if dbl==2 else 0)));stat['couches']+=r>0
        stat['faces']+=1
    MODELES.append((nom,Q,mats));return Q
OPP=dict(north='south',south='north',east='west',west='east',up='down',down='up')
def decaler(px,d):
    """plus clair ou plus sombre de d tons, dans la meme matiere"""
    o=px.copy()
    for c in np.unique(px[px[...,3]>0][:,:3],axis=0):
        q=CODE.get(tuple(int(x) for x in c))
        if q: n=min(12,max(0,q[1]+d));K=(px[...,:3]==c).all(-1);o[K,:3]=np.asarray(RAMPES.get(q[0],RAMPES.get({'or':'or_','cuir':'cognac'}.get(q[0]))) [n]).round()
    return o
def remettre(e,F,tx):
    """faces absentes d'une boite : elles prennent le dessin de la face d'en face, ou un morceau de la plus grande face"""
    D_=np.array(e['to'],float)-e['from']
    if min(D_)<.08 or len(e['faces'])==6 or not e['faces']: return []
    H,W=tx.shape[:2];reg={}
    for k,f in e['faces'].items():
        u=[q*W/16 for q in f['uv']];x0,x1=sorted((u[0],u[2]));y0,y1=sorted((u[1],u[3]));reg[k]=tx[int(floor(y0+1e-3)):max(int(floor(y0+1e-3))+1,int(ceil(y1-1e-3))),int(floor(x0+1e-3)):max(int(floor(x0+1e-3))+1,int(ceil(x1-1e-3)))]
        if reg[k].size==0 or (reg[k][...,3]==0).any(): return []          # decoupe : ce n'est pas une boite pleine
    o=[];g=max(reg,key=lambda k:reg[k].shape[0]*reg[k].shape[1])
    for k in OPP:
        if k in e['faces']: continue
        w,h={'n':(D_[0],D_[1]),'s':(D_[0],D_[1]),'e':(D_[2],D_[1]),'w':(D_[2],D_[1]),'u':(D_[0],D_[2]),'d':(D_[0],D_[2])}[k[0]];w,h=max(1,int(round(w*4))),max(1,int(round(h*4)))
        if OPP[k] in reg: px=reg[OPP[k]][:,::-1];t={'d':-3,'u':2}.get(k[0],0)
        else:
            s=reg[g];s=s.transpose(1,0,2) if (s.shape[1]>s.shape[0])!=(w>h) else s
            if k[0] in 'ud': s=s[:max(1,s.shape[0]*2//3)]
            px=s[np.arange(h)%s.shape[0]][:,np.arange(w)%s.shape[1]];t={'d':-3,'u':1}.get(k[0],0)
        px=decaler(px,t);v=np.array(F[k],float);n={'n':(0,0,1),'s':(0,0,-1),'e':(-1,0,0),'w':(1,0,0),'u':(0,-1,0),'d':(0,1,0)}[k[0]];v=v+np.array(n)*.015
        if 'rotation' in e: v=rot(v,e['rotation'])
        o.append((v/16,px,np.array([(0,1),(1,1),(1,0),(0,0)],float),0,e.get('shade',True)))
    return o
def lire_json(f,tx):
    j=json.load(open(f));o=[];cand=[]
    for e in j['elements']:
        (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']
        F=dict(north=[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],south=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],west=[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],east=[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
        for k,f_ in e['faces'].items():
            u0,v0,u1,v1=[q/16 for q in f_['uv']];uv=np.roll(np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),-(f_.get('rotation',0)//90),0);v=np.array(F[k],float)
            if 'rotation' in e: v=rot(v,e['rotation'])
            o.append((v/16,tx,uv,0,e.get('shade',True)))
        cand+=remettre(e,F,tx)
    b=[]
    for e in j['elements']:
        c=np.array([[e['from'][0] if i&1 else e['to'][0],e['from'][1] if i&2 else e['to'][1],e['from'][2] if i&4 else e['to'][2]] for i in range(8)],float)
        if 'rotation' in e: c=rot(c,e['rotation'])
        b.append((c.min(0)/16,c.max(0)/16))
    return o,b,cand
def dessine(m):
    """decor de mj.py ou dc.py : avant vers nous, centre -> avant au nord, dans le bloc"""
    return [((v*[-1,1,-1]+[8,0,8])/16,im,np.asarray(uv,float),d in(1,5),d in(0,1)) for v,im,uv,d in m.f]
def volume(boites,ch,cell):
    """boites simplifiees d'une case : grille de deux pixels, puis de quatre si c'est trop decoupe"""
    for n in(8,4,2):
        g=np.zeros((n,n,n),bool)
        for lo,hi in boites:
            a=np.clip(np.round((lo-cell)*n+.12),0,n).astype(int);b=np.clip(np.round((hi-cell)*n-.12),0,n).astype(int)
            if (hi<=np.array(cell)+.02).any() or (lo>=np.array(cell)+.98).any(): continue
            b=np.maximum(b,np.minimum(a+1,n));a=np.minimum(a,n-1);g[a[0]:b[0],a[1]:b[1],a[2]:b[2]]=True
        o=[];r=g.copy()
        while r.any():
            x,y,z=np.argwhere(r)[0];X=x+1;Y=y+1;Z_=z+1
            while Y<n and r[x,Y,z]: Y+=1
            while Z_<n and r[x,y:Y,Z_].all(): Z_+=1
            while X<n and r[X,y:Y,z:Z_].all(): X+=1
            r[x:X,y:Y,z:Z_]=False;o.append([float(q*16/n) for q in(x,y,z,X,Y,Z_)])
        if len(o)<=ch: return o
    return o
SEUIL=120;DET=[];SORTIE=[];bilan=dict(lisses=0,remises=0,dos=0,ecartees=0,retirees=0)
def reparer(d,modeles,cand):
    """contours nets, puis on enleve ce que personne ne voit, on remet les faces qui manquent vraiment, et l'envers des seules grandes ouvertures"""
    if d['sorte']=='bout':                                    # les morceaux se jugent assembles, comme en jeu
        N=[m[0].rsplit('_',1)[-1] for m in modeles];O={'droite':0,'milieu':1,'gauche':2};dec=[np.array((O[x],0,0.)) for x in N]
    else: dec=[np.array(m[1],float) for m in modeles]
    T=[(a,x) for a,(n,c,q) in enumerate(modeles) for x in q];Z,k=raccords.lisser([(x[0]+dec[a],*x[1:]) for a,x in T]);bilan['lisses']+=k;L=[[] for _ in modeles]
    for (a,_),x in zip(T,Z): L[a].append((x[0]-dec[a],*x[1:]))
    base,src=[],[]
    for a,(n,c,q) in enumerate(modeles):
        q,k=boucher.ecarter(L[a]);bilan['ecartees']+=k;modeles[a]=(n,c,q)
        for b,x in enumerate(q): base.append((x[0]+dec[a],*x[1:]));src.append((a,b))
    cd=[((x[0]+dec[a],*x[1:]),a,x) for a,l in enumerate(cand) for x in l];mur=d['sorte']=='mur'
    dbl=np.array([x[3] for x in base],bool)
    if cd:
        for _ in range(8):                                    # une face remise ne cache jamais ce qu'on voyait
            bon,mal=boucher.Scene(base+[x for x,_,_ in cd]).ajouts(len(base),dbl,mur);g=[i for i in range(len(cd)) if mal[i]<=.12*bon[i]+3];fin=len(g)==len(cd)
            if fin or not g: break
            cd=[cd[i] for i in g]
        g=[i for i in range(len(cd)) if fin and bon[i]>=120];bilan['remises']+=len(g)
        for i in g: a=cd[i][1];modeles[a][2].append(cd[i][2]);base.append(cd[i][0]);src.append((a,len(modeles[a][2])-1))
    dbl=np.array([x[3] for x in base],bool);av,t=boucher.Scene(base).vues(mur);vu=av+np.where(dbl,t,0)
    gar=[[] for _ in modeles];nd=0
    for i,(a,b) in enumerate(src):
        x=modeles[a][2][b]
        if vu[i]>=3: gar[a].append(x)
        else: bilan['retirees']+=1
        if t[i]>=SEUIL and not dbl[i]: gar[a].append((x[0][::-1].copy(),x[1],x[2][::-1].copy(),2,x[4]));nd+=1
    bilan['dos']+=nd;modeles=[(n,c,g) for (n,c,_),g in zip(modeles,gar)];DET.append((d['nom'],sum(len(m[2]) for m in modeles),nd));return modeles
DALLE='fauteuil_ chaise_ canape_ banquette banc_ pouf tabouret lit_ table_basse'.split();BLOC='table_ gueridon console bureau_ armoire_ buffet_ cabinet_ vitrine horloge commode lutrin tabouret_haut'.split()
DESSUS=dict(table_basse=8.1,table_chevet=12.5,coffre=9.6);POSE='boites_chapeau valises service_the encrier_parchemins pile_livres pile_livres_haute livres_rangee grimoire fioles sablier pendule vase_bleu bouquet coupe_argent coupe_couverte coupe_torsadee cloche_papillon casque_plume feuilles_eparses'.split()
TAILLE=dict(fauteuil_club=(1.12,1.08,1.1),fauteuil_club_haut=(1.16,1.08,1.12),fauteuil_oreilles=(1.16,1.08,1.12),fauteuil_balustres=(1.1,1.06,1.08),fauteuil_bureau=(1.28,1.1,1.25),chaise_velours=(1.2,1.12,1.18),chaise_cuir=(1.3,1.1,1.22),chaise_bois=(1.3,1.1,1.28),chaise_barreaux=(1.3,1.1,1.24),lit_simple=(1.3,1.1,1.1),lit_baldaquin=(1.27,1.06,1.0),tabouret=(1.12,1.0,1.12),tabouret_simple=(1.25,1.05,1.25),pouf=(1.08,1.05,1.08))
# meubles qui se rattachent : c = colles bord a bord, sinon (pied garde sous cette hauteur, longueur de pli) pour une table qui s'allonge
JOINT=dict(console='c',bureau_ministre='c',bureau_cuir='c',bureau_simple='c',bureau_arcades='c',bureau_gothique='c',armoire_gothique='c',armoire_simple='c',buffet_gothique='c',cabinet_gothique='c',commode='c',commode_simple='c',vitrine_plate='c',vitrine='c',etagere_murale='c',table_ronde=(.70,5/16),table_basse=(-1,5/16))
AVANCE=dict(bureau_gothique=4.5,bureau_cuir=2.5)   # le plateau devant le gradin : un objet pose dessus avance
def simple(i,d,P,c):
    """une seule boite par case : une dalle pour s'asseoir, un bloc pour une table, sinon une boite autour de l'objet"""
    if any(i.startswith(x) for x in DALLE) and i!='tabouret_haut': return [[0,0,0,16,10 if i=='lit_baldaquin' else 9 if i in TAILLE else 8,16]] if c[1]==0 else []
    haut=min(16,max(1,round((P[:,1].max()-c[1])*16)))
    if any(i.startswith(x) for x in BLOC): return [[0,0,0,16,16 if c[1]==0 else haut,16]]
    lo,hi=(P.min(0)-c)*16,(P.max(0)-c)*16;x0,z0=[int(min(7,max(0,round(lo[k]))))for k in(0,2)];x1,z1=[int(max(9,min(16,round(hi[k])))) for k in(0,2)];return [[x0,0,z0,x1,haut,z1]]
def ajouter(i,d,modeles,boites,lumiere=0,mou=0,cand=None,**k):
    """modeles : [(nom, case, faces)]"""
    if i in TAILLE:
        cx=.5 if i!='lit_baldaquin' else .5;cz=1. if i.startswith('lit_') else .5;f=lambda q:[(x[0]+([.5,0,.19] if i=='lit_baldaquin' else [0,0,0]),*x[1:]) for x in raccords.echelle(q,*TAILLE[i],(cx,cz))];modeles=[(n,c,f([(x[0]+np.array(c),*x[1:]) for x in q])) for n,c,q in modeles];modeles=[(n,c,[(x[0]-np.array(c),*x[1:]) for x in q]) for n,c,q in modeles]
        if cand: cand=[[(x[0]-np.array(c),*x[1:]) for x in f([(x[0]+np.array(c),*x[1:]) for x in l])] for l,(_,c,_) in zip(cand,modeles)]
    if i in('banquette','etagere_murale'): modeles=[(n,c,raccords.joues(q,i!='banquette')[0]) for n,c,q in modeles]
    if i=='lutrin':                                           # le haut des quatre consoles du pied etait ouvert
        n,c,q=modeles[0];r=max((x for x in q if x[0][:,1].max()-x[0][:,1].min()<1e-6 and x[0][0,1]<.12),key=lambda x:np.ptp(x[0][:,0])*np.ptp(x[0][:,2]));cap=lambda x0,x1,z0,z1:np.array([(x0,4.62,z1),(x1,4.62,z1),(x1,4.62,z0),(x0,4.62,z0)])/16
        modeles=[(n,c,q+[(cap(*b),r[1],np.roll(r[2],t,0),0,r[4]) for b,t in(((7.3,8.7,5.3,10.7),0),((5.3,10.7,7.3,8.7),1))])]
    mats={};modeles=reparer(d,modeles,cand or [[] for _ in modeles])
    for nom,case,q in modeles: modele(nom,q,mats)
    if i in JOINT:
        J=JOINT[i]
        for p,co in(('gauche',(-1,)),('droite',(1,)),('milieu',(-1,1))):
            for nom,case,q in modeles: modele(nom+'+'+p,raccords.coller(q,co,0,d['l']) if J=='c' else raccords.prolonger(q,co,*J),mats)
    P=np.concatenate([v.reshape(-1,3)+np.array(c) for _,c,q in modeles for v,*_ in q]);h=max(1,int((P[:,1].max()*16+10)//16)) if d['sorte'] not in('objet','bout') and not i.startswith(('lit_','bureau_')) else 1
    cases=[[x,y,z] for y in range(h) for z in range(d['d']) for x in (range(-1,2) if d['sorte']=='centre' else range(d['l']))];cases.sort(key=lambda c:(c!=[0,0,0]))
    if d['sorte']=='bout': vol={b:simple(i,d,P,(0,0,0)) for b in boites};cases=[[0,0,0]]
    else: vol={f'p{n}':simple(i,d,P,c) for n,c in enumerate(cases)}
    if d['sorte']=='objet' or mou: vol={a:[[1,1,14.5,15,15,16]] if d['sorte']=='mur' else [] for a in vol};mou=1
    else: mou=0
    lo,hi=P.min(0),P.max(0);SORTIE.append(dict(id=i,nom=d['nom'],onglet=d['onglet'],sorte=d['sorte'],cases=cases,modeles=[dict(nom=n,case=c) for n,c,_ in modeles],matieres=list(mats),noms=[NOM_MAT.get(m,'Matière') if m!='fixe' else '' for m in mats],hauts=['%02x%02x%02x'%tuple(int(x) for x in HAUT[m]) for m in mats],corrections=[CORR[m] for m in mats],volumes=vol,mou=mou,boite=[float(x) for x in(*lo,*hi)],lumiere=lumiere,dessus=DESSUS.get(i,0),avance=AVANCE.get(i,0),ancien=dict(bureau_cuir=4,bureau_gothique=6).get(i,0),joint=int(i in JOINT),pose=int(i in POSE),**k))
LUM=dict(poele=12)
for i,d in D.items():
    f=REC/i;js=sorted(p.stem for p in f.glob('*.json'));tx={};MO=[];BO=[];BB={};CD=[]
    for n in js:
        t=json.load(open(f/f'{n}.json'))['textures']['0'].split('/')[-1]
        if t not in tx: tx[t]=np.asarray(Image.open(f/f'{t}.png').convert('RGBA'))
        case=(0,1,0) if n.rsplit('_',1)[-1] in('haut','rideaux','ciel') and n!=i else (0,0,0)
        q,b,cd=lire_json(f/f'{n}.json',tx[t]);MO.append((n,case,q));CD.append(cd);BB[n.rsplit('_',1)[-1]]=b;BO+=[(lo+np.array(case),hi+np.array(case)) for lo,hi in b]
    if d['sorte']=='bout': BB['seul']=BB['gauche']+BB['droite'];ajouter(i,d,MO,{k:BB[k] for k in('seul','gauche','milieu','droite')},cand=CD)
    else: ajouter(i,d,MO,BO,LUM.get(i,0),cand=CD)
# ------------------------------------------------ petits decors valides
def bouquet_seul():
    """fleurs sans vase : les tiges descendent, liees d'un ruban"""
    m=dc.bouquet2(vase=False);return m
def decor(i,nom,m,sorte='',mou=0,**k):
    q=dessine(m);P=np.concatenate([v for v,*_ in q]);lo,hi=P.min(0),P.max(0);ajouter(i,dict(nom=nom,onglet=3,l=1,d=1,sorte=sorte),[(i,(0,0,0),q)],[(lo,hi)],mou=mou,**k)
decor('livres_rangee','Rangée de livres',dc.rangee2());decor('grimoire','Grimoire ouvert',dc.grimoire2());decor('fioles','Fioles',mj.fioles());decor('sablier','Sablier',dc.sablier2());decor('pendule','Pendule',mj.pendule());decor('buches','Bûches',mj.buches())
decor('herbes_sechees','Herbes séchées',mj.herbes(),'objet');decor('feuilles_eparses','Feuilles éparses',mj.feuilles(),'objet')
decor('vase_bleu','Vase bleu et blanc',dc.vase2(),vase=11);decor('bouquet','Bouquet',bouquet_seul(),'objet',fleurs=1)
# papiers au mur (planche 4) : une seule face chacun, sans collision
def papier(i,nom,k):
    m=dict(de.CAT4)[k]();P=np.concatenate([np.asarray(v,float) for v,*_ in m.f]);dy=8-(P[:,1].min()+P[:,1].max())/2;dx=-(P[:,0].min()+P[:,0].max())/2;m.f=[(np.asarray(v,float)+[dx,dy,-8],im,uv,3) for v,im,uv,_ in m.f];decor(i,nom,m,'mur',1)
for i,nom,k in(('papier_lettre','Lettre et ticket','Lettre et ticket'),('papier_affiche','Affiche','Affiche'),('papiers_meles','Papiers mêlés','Papiers mêlés'),('papier_double','Double page','Double page'),('papier_enveloppes','Enveloppes','Enveloppes'),('papier_ruban','Feuille au ruban','Feuille au ruban'),('papier_note','Note cornée','Note cornée')): papier(i,nom,k)
# ------------------------------------------------ ecriture
pos=ranger(FILE);(S/'assets/ateliers1896/textures/block/meubles').mkdir(parents=True,exist_ok=True)
for p in (S/'assets/ateliers1896/textures/block/meubles').glob('*.png'): p.unlink()
for k,p in enumerate(planches): Image.fromarray(p).save(S/f'assets/ateliers1896/textures/block/meubles/planche_{k}.png',optimize=True)
o=bytearray(struct.pack('>i',len(MODELES)))
for nom,Q,_ in MODELES:
    b=nom.encode();o+=struct.pack('>H',len(b))+b+struct.pack('>i',len(Q))
    for v,il,uv,mt,fl in Q:
        p,x,y=pos[il];o+=struct.pack('>BBB12f8f',mt,p,fl,*v.ravel(),*((uv+[x,y])/COTE).ravel())
(S/'ateliers1896/meubles.bin').write_bytes(gzip.compress(bytes(o),9,mtime=0));(S/'ateliers1896/meubles.json').write_text(json.dumps(dict(onglets=OG,planches=len(planches),meubles=SORTIE),ensure_ascii=False,separators=(',',':')),'utf8')
print(sorted(DET,key=lambda x:-x[2])[:45]);print(bilan);print(len(SORTIE),'meubles',len(MODELES),'modeles',stat,len(FILE),'ilots',len(planches),'planches, dernieres lignes',int(np.argwhere(planches[-1][...,3].any(1)).max()),'max matieres',max(len(m['matieres']) for m in SORTIE),'cases max',max(len(m['cases']) for m in SORTIE),'boites max',max(len(v) for m in SORTIE for v in m['volumes'].values()))
# ------------------------------------------------ icones
if 'sans' not in sys.argv:
    I=S/'assets/ateliers1896/textures/item/meubles';I.mkdir(parents=True,exist_ok=True)
    for p in I.glob('*.png'): p.unlink()
    for m in SORTIE:
        t=M();L=[[q['nom'],q['case']] for q in m['modeles']]
        if m['sorte']=='bout': L=[[m['id']+'_droite',(0,0,0)],[m['id']+'_gauche',(1,0,0)]]
        for n,c in L:
            for v,il,uv,mt,fl in next(q for a,q,_ in MODELES if a==n):
                px=FILE[il].astype(float).copy();px[...,:3]*=np.array([int(m['hauts'][mt][z:z+2],16) for z in(0,2,4)])/255;t.f.append(((v+np.array(c)-[.5,0,.5])*[-16,16,-16],px.astype('uint8'),uv/[px.shape[1],px.shape[0]],(1 if fl&1 else 0) if fl&2 else 5 if fl&1 else 3))
                if fl&4: q_=t.f[-1];g=q_[1].copy();g[...,:3]=(g[...,:3]*.42).astype('uint8');t.f[-1]=(q_[0],g,q_[2],3)
        plat=m['id'].startswith('feuilles');mb.rendu(t,192,192,lac=28,tan_=55 if plat else 22,zoom=1.12,sol=False).resize((64,64),Image.BOX).save(I/f"{m['id']}.png")
