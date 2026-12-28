"""Compile les meubles recus (meubles/recus) et les petits decors dessines (mj.py, dc.py) pour le mod. A relancer a la main ; ses sorties sont dans src/main/resources.
Une image par partie, en nuances neutres : la couleur d'une matiere est donnee par le code a l'affichage. Aucune image de plus par couleur."""
import json,struct,gzip,sys,pathlib,hashlib
import numpy as np
from math import *
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import dc,mj,pd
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
lit_baldaquin|Lit à baldaquin|0|1|2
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
            Q.append((v,ilot(px),(uv*[w,h]-[x0,y0]),mats.setdefault(noms[i],len(mats)),(1 if dbl else 0)|(2 if omb else 0)));stat['couches']+=r>0
        stat['faces']+=1
    MODELES.append((nom,Q,mats));return Q
def lire_json(f,tx):
    j=json.load(open(f));o=[]
    for e in j['elements']:
        (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']
        F=dict(north=[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],south=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],west=[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],east=[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
        for k,f_ in e['faces'].items():
            u0,v0,u1,v1=[q/16 for q in f_['uv']];uv=np.roll(np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),-(f_.get('rotation',0)//90),0);v=np.array(F[k],float)
            if 'rotation' in e: v=rot(v,e['rotation'])
            o.append((v/16,tx,uv,0,e.get('shade',True)))
    b=[]
    for e in j['elements']:
        c=np.array([[e['from'][0] if i&1 else e['to'][0],e['from'][1] if i&2 else e['to'][1],e['from'][2] if i&4 else e['to'][2]] for i in range(8)],float)
        if 'rotation' in e: c=rot(c,e['rotation'])
        b.append((c.min(0)/16,c.max(0)/16))
    return o,b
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
SORTIE=[]
def ajouter(i,d,modeles,boites,lumiere=0,mou=0,**k):
    """modeles : [(nom, case, faces)]"""
    mats={}
    for nom,case,q in modeles: modele(nom,q,mats)
    P=np.concatenate([v.reshape(-1,3)+np.array(c) for _,c,q in modeles for v,*_ in q]);h=max(1,int((P[:,1].max()*16+10)//16)) if d['sorte']!='objet' else 1
    cases=[[x,y,z] for y in range(h) for z in range(d['d']) for x in (range(-1,2) if d['sorte']=='centre' else range(d['l']))];cases.sort(key=lambda c:(c!=[0,0,0]))
    if d['sorte']=='bout': vol={b:volume(boites[b],14,(0,0,0)) for b in boites};cases=[[0,0,0]]
    else: vol={f'p{n}':volume(boites,14,c) for n,c in enumerate(cases)}
    if d['sorte']=='objet' or mou: vol={a:[] for a in vol};mou=1
    else: mou=0
    lo,hi=P.min(0),P.max(0);SORTIE.append(dict(id=i,nom=d['nom'],onglet=d['onglet'],sorte=d['sorte'],cases=cases,modeles=[dict(nom=n,case=c) for n,c,_ in modeles],matieres=list(mats),noms=[NOM_MAT.get(m,'Matière') if m!='fixe' else '' for m in mats],hauts=['%02x%02x%02x'%tuple(int(x) for x in HAUT[m]) for m in mats],corrections=[CORR[m] for m in mats],volumes=vol,mou=mou,boite=[float(x) for x in(*lo,*hi)],lumiere=lumiere,**k))
LUM=dict(poele=12)
for i,d in D.items():
    f=REC/i;js=sorted(p.stem for p in f.glob('*.json'));tx={};MO=[];BO=[];BB={}
    for n in js:
        t=json.load(open(f/f'{n}.json'))['textures']['0'].split('/')[-1]
        if t not in tx: tx[t]=np.asarray(Image.open(f/f'{t}.png').convert('RGBA'))
        case=(0,1,0) if n.rsplit('_',1)[-1] in('haut','rideaux','ciel') and n!=i else (0,0,0)
        q,b=lire_json(f/f'{n}.json',tx[t]);MO.append((n,case,q));BB[n.rsplit('_',1)[-1]]=b;BO+=[(lo+np.array(case),hi+np.array(case)) for lo,hi in b]
    if d['sorte']=='bout': BB['seul']=BB['gauche']+BB['droite'];ajouter(i,d,MO,{k:BB[k] for k in('seul','gauche','milieu','droite')})
    else: ajouter(i,d,MO,BO,LUM.get(i,0))
# ------------------------------------------------ petits decors valides
def bouquet_seul():
    """fleurs sans vase : les tiges descendent, liees d'un ruban"""
    m=dc.bouquet2(vase=False);return m
def decor(i,nom,m,sorte='',mou=0,**k):
    q=dessine(m);P=np.concatenate([v for v,*_ in q]);lo,hi=P.min(0),P.max(0);ajouter(i,dict(nom=nom,onglet=3,l=1,d=1,sorte=sorte),[(i,(0,0,0),q)],[(lo,hi)],mou=mou,**k)
decor('livres_rangee','Rangée de livres',dc.rangee2());decor('grimoire','Grimoire ouvert',dc.grimoire2());decor('fioles','Fioles',mj.fioles());decor('sablier','Sablier',dc.sablier2());decor('pendule','Pendule',mj.pendule());decor('buches','Bûches',mj.buches())
decor('herbes_sechees','Herbes séchées',mj.herbes(),'objet');decor('feuilles_eparses','Feuilles éparses',mj.feuilles(),'objet')
decor('vase_bleu','Vase bleu et blanc',dc.vase2(),vase=11);decor('bouquet','Bouquet',bouquet_seul(),'objet',fleurs=1)
import tb
for q,(c,n) in zip('bordeaux sapin nuit tabac ivoire sarcelle'.split(),zip(tb.COUL,'bordeaux sapin nuit tabac ivoire sarcelle'.split())):
    for t in(3,5): decor(f'tapis_rond_{q}_{t}',f'Tapis rond {n}, {t} blocs',dc.tapis2(t,c),'objet')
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
print(len(SORTIE),'meubles',len(MODELES),'modeles',stat,len(FILE),'ilots',len(planches),'planches, dernieres lignes',int(np.argwhere(planches[-1][...,3].any(1)).max()),'max matieres',max(len(m['matieres']) for m in SORTIE),'cases max',max(len(m['cases']) for m in SORTIE),'boites max',max(len(v) for m in SORTIE for v in m['volumes'].values()))
# ------------------------------------------------ icones
if 'sans' not in sys.argv:
    I=S/'assets/ateliers1896/textures/item/meubles';I.mkdir(parents=True,exist_ok=True)
    for m in SORTIE:
        t=M();L=[[q['nom'],q['case']] for q in m['modeles']]
        if m['sorte']=='bout': L=[[m['id']+'_droite',(0,0,0)],[m['id']+'_gauche',(1,0,0)]]
        for n,c in L:
            for v,il,uv,mt,fl in next(q for a,q,_ in MODELES if a==n):
                px=FILE[il].astype(float).copy();px[...,:3]*=np.array([int(m['hauts'][mt][z:z+2],16) for z in(0,2,4)])/255;t.f.append(((v+np.array(c)-[.5,0,.5])*[-16,16,-16],px.astype('uint8'),uv/[px.shape[1],px.shape[0]],(1 if fl&1 else 0) if fl&2 else 5 if fl&1 else 3))
        plat=m['id'].startswith(('tapis','feuilles'));mb.rendu(t,192,192,lac=28,tan_=55 if plat else 22,zoom=1.12,sol=False).resize((64,64),Image.BOX).save(I/f"{m['id']}.png")
