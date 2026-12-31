"""Compile les meubles (meubles/modeles, pris tels quels) et les petits decors dessines (mj.py, dc.py) pour le mod. A relancer a la main ; ses sorties sont dans src/main/resources.
Une image par partie, en nuances neutres : la couleur d'une matiere est donnee par le code a l'affichage. Aucune image de plus par couleur."""
import json,struct,gzip,sys,pathlib,hashlib
import numpy as np
from math import *
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).parent))
EMPILE=set('livres_pile livres_pile_1 livres_pile_2 livres_pile_3 livre_noir livre_cuir livre_vert livre_rouge livres_travers journal lettres livre_ouvert coffret_bijoux valise livre_ferme registre manuels coffret_losanges grimoire grimoire_jade'.split())
import dc,mj,pd,boucher,raccords,de,oeil,lf,bl,po,lu,lv
from mj import *
R=pathlib.Path(__file__).resolve().parents[2];S=R/'src/main/resources';REC=R/'meubles/modeles'
OG=['Sièges et lits','Tables et bureaux','Rangements','Objets et décors','Luminaires','Petits objets à combiner']
# id : nom, onglet, largeur, profondeur, sorte. sorte : module (un bloc de large, s'allonge : _seul _gauche _milieu _droite), centre (3 de large, centre au milieu), mur, objet (sans collision)
D={}
for l in '''archives_gothiques|Archives gothiques|2|1|1
armoire_fuseau|Armoire à fuseaux|2|1|1
armille_bronze|Armille de bronze|3
globe_atlas|Globe atlas|3
globe_cabinet|Petit globe de cabinet|3
coffre_ferme|Coffre bombé|2
livre_debout|Livre debout|3
livre_ferme|Livre fermé|3
livres_alignes|Livres alignés|3|1|1
livres_pile|Tour de livres|3|1|1|pile
perroquet|Porte-manteau perroquet|2
vitrine_ogivale|Vitrine ogivale|2|1|1
banc_chevrons|Banc à chevrons|0|1|1
coffret_losanges|Coffret à losanges|3
coiffeuse|Coiffeuse|1|1|1
meuble_bas|Meuble bas|2|1|1
applique_crosse|Applique à crosse|4|1|1|mur
applique_crosse_eteinte|Applique à crosse, éteinte|4|1|1|mur
dressoir_torsade|Dressoir à torsades|2|1|1
encrier|Encrier|3|1|1|objet
encrier_double|Encrier à deux plumes|3|1|1|objet
encrier_ivoire|Encrier à plume claire|3|1|1|objet
lettre|Lettre cachetée|3|1|1|objet
manuels|Pile de manuels|3
plume|Plume posée|3|1|1|objet
registre|Registre fermé|3
globe_emeraude|Globe émeraude|3
bahut_infirmerie|Bahut d'infirmerie|2|1|1
balance_medicale|Balance médicale|3
desserte_soins|Desserte de soins|1
lit_infirmerie|Lit d'infirmerie|0|1|2
banc_lecture|Banc de lecture|0|1|1
table_lecture|Table de lecture|1|1|1
lampe_opaline|Lampe de lecture en opaline|4|1|1|objet
lampe_opaline_eteinte|Lampe de lecture, éteinte|4|1|1|objet
lingere|Lingère|2|1|1
porte_serviettes|Porte-serviettes|3
lit_lancettes|Lit à lancettes|0|1|2
grimoire_jade|Grimoire de jade fermé|3
lutrin_chapelle|Lutrin de chapelle|3
lutrin_jade|Lutrin au grimoire de jade|3
malle_cuir|Malle de cuir|2
malle_haute|Malle haute|2
bocal_graines|Bocal de graines|3
bocal_herbier|Bocal d'herbier|3
buffet_officine|Buffet d'officine|2|1|1
ecrin_officine|Écrin d'officine|3
pharmacie_voyage|Pharmacie de voyage|3
pot_emeraude|Pot émeraude|3
potiche_grue|Potiche à la grue|3
potiche_vagues|Potiche aux vagues|3
urne_ivoire|Urne d'ivoire|3
vase_volutes|Vase à volutes|3
chariot_livres|Chariot à livres|2|1|1
fauteuil_fleurettes|Fauteuil à fleurettes|0|1|1
sellette|Sellette|1|1|1
vase_patine|Vase patiné|3
banc_ogives|Banc à ogives|0|3|1|centre
fauteuil_club|Fauteuil club|0|1|1
fauteuil_club_haut|Fauteuil club haut|0|1|1
fauteuil_oreilles|Fauteuil à oreilles|0|1|1
fauteuil_balustres|Fauteuil à balustres|0|1|1
fauteuil_bureau|Fauteuil de bureau|0|1|1
chaise_velours|Chaise en velours|0|1|1
chaise_cuir|Chaise en cuir|0|1|1
chaise_bois|Chaise en bois|0|1|1
chaise_barreaux|Chaise à barreaux|0|1|1
canape_sculpte|Canapé sculpté|0|1|1
canape_chesterfield|Canapé Chesterfield|0|1|1
banquette|Banquette|0|1|1
banc_gothique|Banc gothique|0|1|1
banc_ecole|Banc d'école|0|1|1
pouf|Pouf à franges|0|1|1
tabouret|Tabouret|0
tabouret_simple|Tabouret simple|0
tabouret_haut|Tabouret haut|0
lit_baldaquin|Lit à baldaquin|0|1|2
lit_simple|Lit simple|0|1|2
table_ecole|Table d'école|1|1|1
table_ronde|Table ronde|1|1|1
table_basse|Table basse|1|1|1
table_echecs|Table d'échecs|1|1|1
echiquier|Échiquier|3
table_chevet|Table de chevet|1|1|1
gueridon|Guéridon|1|1|1
console|Console|1|1|1
bureau_ministre|Bureau ministre|1|1|1
bureau_cuir|Bureau à gradin|1|1|1
bureau_simple|Bureau simple|1|1|1
bureau_arcades|Bureau à arcades|1|1|1
bureau_gothique|Bureau gothique|1|1|1
lutrin|Lutrin|1
armoire_gothique|Armoire gothique|2|1|1
armoire_simple|Armoire simple|2|1|1
buffet_gothique|Buffet gothique|2|1|1
cabinet_gothique|Cabinet gothique|2|1|1
commode|Commode|2|1|1
commode_simple|Commode simple|2|1|1
vitrine|Vitrine|2|1|1
vitrine_plate|Vitrine plate|2|1|1
etagere_murale|Étagère murale|2|1|1|mur
coffre|Coffre|2
malle|Malle|2
valises|Valises|2
caisse|Caisse|2
tonneau|Tonneau|2
boites_chapeau|Boîtes à chapeau|2
tableau_noir|Tableau noir|3
tableau_haut|Tableau noir haut|3
tableau_large|Grand tableau noir|3|1|1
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
# vitrines sans la planche du milieu : memes modeles, moins les tablettes
SANS={'vitrine_haute':('vitrine',('etagere','etagere_c','etagere_p')),'vitrine_ogivale_haute':('vitrine_ogivale',('tablette',))}
MODULES={p.name for p in REC.iterdir() if (p/f'{p.name}_milieu.json').exists() or (p/f'{p.name}_milieu_bas.json').exists()}-{'livres_pile'}
REFAITS={'livre_debout','livre_ferme','livres_alignes','livres_pile','registre'}      # livres redessines par lv.py : le modele recu n'est plus lu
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
for v in lu.RAMPES.values():
    for c in v:
        while tuple(int(x) for x in c) in CODE: c[2]+=1
lf.RAMPES.update(lu.RAMPES);lf.NOMS.update(lu.NOMS)
for k,v in lf.RAMPES.items():                                  # metaux et abat-jour des lampes ; cire, flammes et verre allume restent fixes
    HAUT[k]=np.asarray(v[-1],float).round();q=(np.asarray(v,float)[2:5]/HAUT[k]).mean(0);CORR[k]=[round(float(x),3) for x in (q@[.3,.59,.11])/q];NOM_MAT[k]=lf.NOMS[k]
    for i,c in enumerate(np.asarray(v).round().astype(int)): c=tuple(int(x) for x in c);assert c not in CODE,(k,c,CODE[c]);CODE[c]=(k,i)
for v in(lf.FEU,lf.CIR,*lu.FIXES):                                       # une couleur deja prise par une matiere : on la decale d'un rien, elle doit rester fixe
    for c in v:
        while tuple(int(x) for x in c) in CODE: c[2]+=1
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
    """L : [(image RGBA)] -> [(planche, x, y)], un pixel de bord repete ; chaque image descend au plus bas qu'elle peut"""
    from numpy.lib.stride_tricks import sliding_window_view as fen
    o=[None]*len(L);ciel=[]
    for i in sorted(range(len(L)),key=lambda i:(-L[i].shape[0],-L[i].shape[1])):
        h,w=L[i].shape[0]+2,L[i].shape[1]+2
        for p in range(len(ciel)+1):
            if p==len(ciel): planches.append(np.zeros((COTE,COTE,4),'uint8'));ciel.append(np.zeros(COTE,int))
            m=fen(ciel[p],w).max(1);x=int(m.argmin());y=int(m[x])
            if y+h<=COTE: break
        planches[p][y:y+h,x:x+w]=np.pad(L[i],((1,1),(1,1),(0,0)),mode='edge');ciel[p][x:x+w]=y+h;o[i]=(p,x+1,y+1)
    return o
MODELES=[];FILE=[];CONT={}
def ilot(px):
    k=hashlib.md5(px.tobytes()+str(px.shape).encode()).hexdigest()
    if k not in CONT: CONT[k]=len(FILE);FILE.append(px)
    return CONT[k]
stat=dict(faces=0,couches=0)
# lampes : flamme, globe et abat-jour brillent dans la nuit (une face claire en moyenne)
ECLAIRE='lampe_opaline applique_crosse applique_bras applique_tulipe lampadaire chandelle chandelier_cinq lampe_plissee lampe_vitrail lanterne_potence lanterne_suspendue lanterne_posee bougies_trois bougies_deux bougeoir chandelier lampe_abatjour lampe_banquier reverbere lustre_fer candelabre lanterne_hexa lustre_cage'.split()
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
        rvb=im[y0:y1,x0:x1,:3][A]/255.;eclat=any(im is b for b in lu.BRILLE) if any(nom==q or nom.startswith(q+'_') for q in (*lu.OBJETS,*lu.MUR,'bougie_murale')) else any(nom==q or nom.startswith(q+'_') for q in ECLAIRE) and 'eteint' not in nom and (rvb@[.2126,.7152,.0722]).mean()>.58
        # la matiere la plus etendue d'abord, les autres par-dessus, sur la meme face
        for r,i in enumerate(o):
            px=np.dstack([N,np.where(A if r==0 else A&(M_==i),255,0)]).astype('uint8')
            if r: px[px[...,3]==0]=0
            Q.append((v,ilot(px),(uv*[w,h]-[x0,y0]),mats.setdefault(noms[i],len(mats)),(1 if dbl==1 else 0)|(2 if omb else 0)|(4 if dbl==2 else 0)|(8 if eclat else 0)));stat['couches']+=r>0
        stat['faces']+=1
    MODELES.append((nom,Q,mats));return Q
def lire_json(f,tx):
    """tx : nom de texture -> image"""
    j=json.load(open(f));o=[]
    for e in j['elements']:
        (x0,y0,z0),(x1,y1,z1)=e['from'],e['to']
        F=dict(north=[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],south=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],west=[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],east=[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
        for k,f_ in e['faces'].items():
            u0,v0,u1,v1=[q/16 for q in f_['uv']];uv=np.roll(np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),-(f_.get('rotation',0)//90),0);v=np.array(F[k],float)
            if 'rotation' in e: v=rot(v,e['rotation'])
            o.append((v/16,tx(j['textures'][f_['texture'].lstrip('#')].split('/')[-1]),uv,0,True))
    return o
def dessine(m):
    """decor de mj.py ou dc.py : avant vers nous, centre -> avant au nord, dans le bloc"""
    return [((v*[-1,1,-1]+[8,0,8])/16,im,np.asarray(uv,float),d in(1,5),d in(0,1)) for v,im,uv,d in m.f]
DET=[];SORTIE=[];bilan=dict(lisses=0,remises=0,dos=0,ecartees=0,retirees=0);RESTE={}
def finir(L,mur=False):
    """garde en memoire sur le disque : seul un meuble modifie est recalcule"""
    import pickle;h=hashlib.md5((VERSION_FINIR+str(mur)).encode())
    for n,o,q,c in L:
        h.update(n.encode()+np.asarray(o,float).tobytes())
        for x in (*q,None,*c):
            if x is not None: h.update(np.round(x[0],6).tobytes()+np.round(np.asarray(x[2],float),6).tobytes()+np.asarray(x[1]).tobytes()[:4096]+str(np.asarray(x[1]).shape).encode()+bytes([int(x[3]),int(bool(x[4]))]))
            else: h.update(b'/')
    d=pathlib.Path('/tmp/finir');d.mkdir(exist_ok=True);f=d/h.hexdigest()
    if f.exists(): return pickle.loads(f.read_bytes())
    r=finir_(L,mur);f.write_bytes(pickle.dumps(r));return r
VERSION_FINIR='3'
def finir_(L,mur=False):
    """L : [(nom, decalage en blocs, faces, faces candidates)], places comme en jeu. On remet les faces dont l'absence laisse voir au travers, puis l'envers de celles qu'on voit encore de dos, et on retire ce qu'aucun joueur ne voit."""
    N=len(L);G=[list(x[2]) for x in L];of=[np.array(x[1],float) for x in L];base,src=[],[]
    for a in range(N):
        G[a],k=boucher.ecarter(G[a]);bilan['ecartees']+=k
        for b,x in enumerate(G[a]): base.append((x[0]+of[a],*x[1:]));src.append((a,b))
    cd=[(a,x) for a in range(N) for x in L[a][3]];n0=len(base);V=list(oeil.Oeil(base).points(mur,9));W=280
    if any('+' in x[0] for x in L):                            # une rangee : on fait aussi le tour de chaque meuble, de pres, sans entrer dans le voisin
        T_=oeil.Oeil(base);l=(T_.hi[0]-T_.lo[0])/3
        for k in range(3):
            z=[x for x in base if x[0][:,0].mean()>=T_.lo[0]+k*l-.2 and x[0][:,0].mean()<=T_.lo[0]+(k+1)*l+.2]
            if z: V+=[(E,c) for E,c in oeil.Oeil(z).points(mur,7) if not ((E>T_.lo-.12)&(E<T_.hi+.12)).all()]
    av0=[oeil.Oeil(base).voir(E,c,65,W)[0] for E,c in V] if cd else []
    for _ in range(6):
        if not cd: break
        o=oeil.Oeil(base+[(x[0]+of[a],*x[1:]) for a,x in cd]);bon=np.zeros(len(cd),int);mal=bon.copy();mx=bon.copy()
        for (E,c),i in zip(V,av0): k=o.voir(E,c,65,W)[0];q=k>n0;b=np.bincount(k[q&(i<0)]-1-n0,minlength=len(cd));bon+=b;mx=np.maximum(mx,b);mal+=np.bincount(k[q&(i>0)]-1-n0,minlength=len(cd))
        g=[z for z in range(len(cd)) if mal[z]<=.08*bon[z]+4 and mx[z]>=12];fin=len(g)==len(cd);cd=[cd[z] for z in g]
        if fin: break
    for a,x in cd: G[a].append(x);base.append((x[0]+of[a],*x[1:]));src.append((a,len(G[a])-1));bilan['remises']+=1
    o=oeil.Oeil(base);av=np.zeros(o.n,int);t=av.copy()
    for E,c in V: i=o.voir(E,c,65,W)[0];av+=np.bincount(i[i>0]-1,minlength=o.n);t=np.maximum(t,np.bincount(-i[i<0]-1,minlength=o.n))
    S=[[] for _ in range(N)];nd=0
    for z,(a,b) in enumerate(src):
        x=G[a][b]
        if x[3]==1: S[a].append(x);continue
        if av[z]>=1: S[a].append(x)
        else: bilan['retirees']+=1
        if t[z]>=36: x0,y0,x1,y1=raccords.region(np.asarray(x[1]),x[2]);plein=(np.asarray(x[1])[y0:y1,x0:x1,3]>0).mean()>.9;S[a].append((x[0][::-1].copy(),x[1],x[2][::-1].copy(),2 if plein else 0,x[4]));nd+=1
    bilan['dos']+=nd;return S
DALLE='fauteuil_ chaise_ canape_ banquette banc_ pouf tabouret lit_ table_basse'.split();BLOC='table_ gueridon console bureau_ armoire_ buffet_ cabinet_ vitrine horloge commode lutrin tabouret_haut'.split()
DESSUS=dict(table_lecture=15.57,meuble_bas=14.8,desserte_soins=12,coiffeuse=13.9,table_basse=8.1,table_chevet=12.5,coffre=9.6);POSE='livre_debout livre_ferme livres_alignes livres_pile coffret_losanges armille_bronze globe_cabinet globe_emeraude encrier encrier_double encrier_ivoire lettre manuels plume registre balance_medicale lampe_opaline lampe_opaline_eteinte grimoire_jade bocal_graines bocal_herbier ecrin_officine pharmacie_voyage pot_emeraude potiche_grue potiche_vagues urne_ivoire vase_volutes vase_patine echiquier boites_chapeau valises service_the encrier_parchemins pile_livres pile_livres_haute livres_rangee grimoire fioles sablier pendule vase_bleu bouquet coupe_argent coupe_couverte coupe_torsadee cloche_papillon casque_plume feuilles_eparses livre_noir livre_debout_vert livre_debout_rouge livre_debout_bleu livres_pile_1 livres_pile_2 livres_pile_3'.split()
# dessus de la boite d'un siege : un pixel sous l'assise, pour s'asseoir sans flotter
SIEGE=dict(lit_baldaquin=11,table_basse=8,chaise_cuir=9,chaise_bois=9,chaise_barreaux=9)
SEUL1={'casque_plume','coupe_couverte','vase_bleu'}   # un seul bloc : petits objets, meme s'ils depassent en haut
ANCIEN=dict(casque_plume=2,coupe_couverte=2,vase_bleu=2,fauteuil_club_haut=2,fauteuil_oreilles=2,fauteuil_balustres=2,fauteuil_bureau=2,chaise_cuir=2,chaise_barreaux=2,lit_baldaquin=6,console=2,bureau_ministre=2,bureau_cuir=4,bureau_simple=2,bureau_arcades=2,bureau_gothique=6,armoire_gothique=6,buffet_gothique=6,cabinet_gothique=6,commode=2,vitrine=6,vitrine_plate=2,tableau_large=6)   # cases dans une version precedente
AVANCE=dict(bureau_gothique=3,bureau_cuir=2)   # le plateau devant le gradin : un objet pose dessus avance
def simple(i,d,P,c):
    """une seule boite par case : une dalle pour s'asseoir, un bloc pour une table, sinon une boite autour de l'objet"""
    if any(i.startswith(x) for x in DALLE) and i!='tabouret_haut': return [[0,0,0,16,SIEGE.get(i,9.5),16]] if c[1]==0 else []
    haut=min(16,max(1,round((P[:,1].max()-c[1])*16)))
    if any(i.startswith(x) for x in BLOC): return [[0,0,0,16,16 if c[1]==0 else haut,16]]
    lo,hi=(P.min(0)-c)*16,(P.max(0)-c)*16;x0,z0=[int(min(7,max(0,round(lo[k]))))for k in(0,2)];x1,z1=[int(max(9,min(16,round(hi[k])))) for k in(0,2)];return [[x0,0,z0,x1,haut,z1]]
def ajouter(i,d,modeles,lumiere=0,mou=0,recu=0,**plus):
    """modeles : [(nom, case, faces)]. Un meuble recu est pris tel quel ; un petit decor dessine ici perd les faces que personne ne voit."""
    mur=d['sorte']=='mur';mats={};joint=int(i in MODULES)
    if recu:
        for a,(n,c,q) in enumerate(modeles): q,k=boucher.ecarter(q);bilan['ecartees']+=k;modeles[a]=(n,c,q)
    else: modeles=[(n,c,q) for (n,c,_),q in zip(modeles,finir([(n,c,q,[]) for n,c,q in modeles],mur))]
    DET.append((d['nom'],sum(len(m[2]) for m in modeles)))
    for nom,case,q in modeles: modele(nom,q,mats)
    P=np.concatenate([v.reshape(-1,3)+np.array(c) for n,c,q in modeles if not joint or '_seul' in n for v,*_ in q]);h=max(1,int((P[:,1].max()*16+10)//16)) if d['sorte']!='objet' and not i.startswith('bureau_') and (i=='tabouret_haut' or not any(i.startswith(x) for x in DALLE)) else 1
    if i in SEUL1: h=1
    cases=[[x,y,z] for y in range(h) for z in range(d['d']) for x in (range(-1,2) if d['sorte']=='centre' else range(d['l']))];cases.sort(key=lambda c:(c!=[0,0,0]))
    vol={f'p{n}':simple(i,d,P,c) for n,c in enumerate(cases)}
    if d['sorte']=='pile': vol=dict(seul=[[3,0,3,13,6,13]],droite=[[3,0,3,13,16,13]],milieu=[[3,0,3,13,16,13]],gauche=[[3,0,3,13,8,13]])
    if d['sorte']=='objet' or mou: vol={a:[[1,1,14.5,15,15,16]] if d['sorte']=='mur' else [] for a in vol};mou=1
    else: mou=0
    lo,hi=P.min(0),P.max(0);SORTIE.append(dict(id=i,nom=d['nom'],onglet=d['onglet'],sorte=d['sorte'],cases=cases,modeles=[dict(nom=n,case=c) for n,c,_ in modeles],matieres=list(mats),noms=[NOM_MAT.get(m,'Matière') if m!='fixe' else '' for m in mats],hauts=['%02x%02x%02x'%tuple(int(x) for x in HAUT[m]) for m in mats],corrections=[CORR[m] for m in mats],volumes=vol,mou=mou,boite=[float(x) for x in(*lo,*hi)],lumiere=lumiere,dessus=DESSUS.get(i,0),avance=AVANCE.get(i,0),ancien=ANCIEN.get(i,0),joint=joint,pose=int(i in POSE),**plus))
LUM=dict(poele=12,lampe_opaline=15,applique_crosse=14);PLACE_PILE=dict(bas='droite',haut='gauche')
def mise(i,n,q):
    """un lit centre sur son bloc recule d'un demi-bloc : il occupe deux blocs justes"""
    return q
def nom_pile(i,n): return f'{i}_{PLACE_PILE.get(n[len(i)+1:],n[len(i)+1:])}' if D[i]['sorte']=='pile' else n
def image(f,cache):
    def g(t):
        if t not in cache:
            a=np.asarray(Image.open(f/f'{t}.png').convert('RGBA')).copy()
            if t.endswith('_feu'):                             # une flamme ne se teint pas : ses couleurs sortent des matieres
                for c in np.unique(a[a[...,3]>0][:,:3],axis=0):
                    n=[int(x) for x in c]
                    while tuple(n) in CODE: n[2]=n[2]+1 if n[2]<255 else 0
                    a[(a[...,:3]==c).all(-1),:3]=n
            cache[t]=a
        return cache[t]
    return g
for i,d in ({k:v for k,v in D.items() if k in SEULS} if (SEULS:=[a for a in sys.argv[1:] if a!="sans"]) else D).items():
    if i in REFAITS: continue
    f=REC/i;tx=image(f,{});ajouter(i,d,[(nom_pile(i,n),(0,int(n!=i and n.endswith('_haut') and (f/f'{n[:-5]}_bas.json').exists()),0),mise(i,n,lire_json(f/f'{n}.json',tx))) for n in sorted(p.stem for p in f.glob('*.json'))],LUM.get(i,0),recu=1)
for i,(o,moins) in SANS.items():
    f=REC/o;tx=image(f,{})
    def lu_(n,f=f,tx=tx,moins=moins):
        j=json.load(open(f/f'{n}.json'));j['elements']=[e for e in j['elements'] if e.get('name') not in moins];t=pathlib.Path('/tmp/sans.json');json.dump(j,open(t,'w'));return lire_json(t,tx)
    MODULES.add(i);ajouter(i,dict(D[o],nom=D[o]['nom']+' sans tablette'),[(n.replace(o,i),(0,int(n.endswith('_haut')),0),lu_(n)) for n in sorted(p.stem for p in f.glob('*.json'))],recu=1)
# ------------------------------------------------ livres (lv.py)
def livres(i,nom,M_,**k): ajouter(i,dict(nom=nom,onglet=3,l=1,d=1,sorte=''),[(n,(0,0,0),dessine(m)) for n,m in M_],recu=1,**k)
livres('livres_alignes','Rangée de livres',[(f'livres_alignes_{n}',lv.rangee3(k)) for k,n in enumerate(('seul','gauche','milieu','droite'))],variantes=4)
for k in range(1,5): livres('livres_pile'+(f'_{k}' if k<4 else ''),'Pile de livres',[(f'livres_pile_{k}_v{g}',lv.tour(4*k,10*k+g)) for g in range(3)],variantes=3,niveau=k)
for i,nom,c,s_,mo,de_ in(('livre_ferme','Livre bleu','bleu',1,3,0),('registre','Livre de parchemin','parch',2,0,0),('livre_noir','Livre noir','noir',1,0,0),('livre_debout','Livre brun debout','cognac',0,0,1),('livre_debout_vert','Livre vert debout','vert',0,0,1),('livre_debout_rouge','Livre rouge debout','rouge',1,1,1),('livre_debout_bleu','Livre bleu debout','bleu',1,3,1)): livres(i,nom,[(i,lv.seul(c,s_,mo,de_))])
# ------------------------------------------------ petits decors valides
def bouquet_seul():
    """fleurs sans vase : les tiges descendent, liees d'un ruban"""
    m=dc.bouquet2(vase=False);return m
def decor(i,nom,m,sorte='',mou=0,**k):
    ajouter(i,dict(nom=nom,onglet=3,l=1,d=1,sorte=sorte),[(i,(0,0,0),dessine(m))],mou=mou,**k)
decor('livres_rangee','Rangée de livres',lv.rangee3(0));decor('grimoire','Grimoire ouvert',dc.grimoire2());decor('fioles','Fioles',mj.fioles());decor('sablier','Sablier',dc.sablier2());decor('pendule','Pendule',mj.pendule());decor('buches','Bûches',mj.buches())
decor('herbes_sechees','Herbes séchées',mj.herbes(),'objet');decor('feuilles_eparses','Feuilles éparses',mj.feuilles(),'objet')
decor('vase_bleu','Vase bleu et blanc',dc.vase2(),vase=11);decor('bouquet','Bouquet',bouquet_seul(),'objet',fleurs=1)
# papiers au mur (planche 4) : une seule face chacun, sans collision
def papier(i,nom,k):
    m=dict(de.CAT4)[k]();P=np.concatenate([np.asarray(v,float) for v,*_ in m.f]);dy=8-(P[:,1].min()+P[:,1].max())/2;dx=-(P[:,0].min()+P[:,0].max())/2;m.f=[(np.asarray(v,float)+[dx,dy,-8],im,uv,3) for v,im,uv,_ in m.f];decor(i,nom,m,'mur',1)
for i,nom,k in(('papier_lettre','Lettre et ticket','Lettre et ticket'),('papier_affiche','Affiche','Affiche'),('papiers_meles','Papiers mêlés','Papiers mêlés'),('papier_double','Double page','Double page'),('papier_enveloppes','Enveloppes','Enveloppes'),('papier_ruban','Feuille au ruban','Feuille au ruban'),('papier_note','Note cornée','Note cornée')): papier(i,nom,k)
# ------------------------------------------------ luminaires (lf.py) : trois dimensions tres legeres, metaux a peindre
for i,nom,og,sorte,f,mod,k in [(*c[:4],lu.MUR.get(c[0],c[4]),*c[5:]) for c in bl.CAT]:                          # bibliotheque : lampes a petrole et mobilier de lecture (bl.py)
    if mod: MODULES.add(i)
    if sorte=='objet': POSE.append(i)
    ajouter(i,dict(nom=nom,onglet=og,l=1,d=1,sorte=sorte),[(i+'_'+p,(0,0,0),dessine(f(p))) for p in bl.MODS] if mod else [(i,(0,0,0),dessine(f()))],recu=1,**k)
LIVRES=dict(livre_cuir=lambda:lv.seul('cognac',0,0),livre_vert=lambda:lv.seul('vert',1,1),livre_rouge=lambda:lv.seul('rouge',0,2),livres_travers=lv.travers)
def objet_recu(i):
    if i in lu.OBJETS: return dessine(lu.OBJETS[i]())
    if i in LIVRES: return dessine(LIVRES[i]())
    f=R/'meubles/objets'/i;return lire_json(f/f'{i}.json',image(f,{}))
for i,nom,lum in po.CAT:                                      # petits objets a combiner (po.py)
    POSE.append(i);ajouter(i,dict(nom=nom,onglet=5,l=1,d=1,sorte='objet'),[(i,(0,0,0),objet_recu(i))],lum,recu=1)
GA={}
for i in po.GARNI: modele(i,boucher.ecarter(objet_recu(i))[0],GA)            # contenu des meubles garnis : sans objet a poser
lf.CAT=[(*c[:3],lu.MUR[c[0]],*c[4:]) if c[0] in lu.MUR else c for c in lf.CAT]+[(i,n,'mur',f,l,dict(bas=v,haut=v)['bas']) for i,n,f,l,v in lu.NEUF]
bl.PEND=[(*c[:3],lu.MUR[c[0]],*c[4:]) if c[0] in lu.MUR else c for c in bl.PEND]
for c in lf.CAT+bl.PEND:
    i,nom,sorte,_f,lum,vol=c[:6];mats={};MD=[(n,dessine(m)) for n,m in lf.modeles(c)]
    for n,q in MD: modele(n,q,mats)
    P=np.concatenate([v for v,*_ in MD[0][1]]);lo,hi=P.min(0),P.max(0);V=dict(seul=vol['bas'],droite=vol['bas'],milieu=vol.get('milieu',vol['haut']),gauche=vol['haut']) if len(MD)>1 else dict(p0=vol)
    if sorte=='objet': POSE.append(i)
    SORTIE.append(dict(id=i,nom=nom,onglet=4,sorte=sorte,cases=[[0,0,0]],modeles=[dict(nom=n,case=[0,0,0]) for n,_ in MD],matieres=list(mats),noms=[NOM_MAT[m] if m!='fixe' else '' for m in mats],hauts=['%02x%02x%02x'%tuple(int(x) for x in HAUT[m]) for m in mats],corrections=[CORR[m] for m in mats],volumes={k:[[float(x) for x in b] for b in v] for k,v in V.items()},mou=dict(pile=0,pend=2).get(sorte,1),boite=[float(x) for x in(*lo,*hi)],lumiere=lum,dessus=0,avance=0,ancien=0,joint=0,pose=int(sorte=='objet'),quatre=int(sorte=='pend')))
# ------------------------------------------------ rayons des meubles ouverts : le vide derriere la facade, avec une planche dessous
def rayons(Q,ouvert=0):
    """[(x0,x1,y0,hauteur,z avant,z fond)] en pixels ; mesure en regardant le modele de face, au demi-pixel"""
    P=np.concatenate([v for v,*_ in Q])*16;zf=np.quantile(P[:,2],.06);H=int(P[:,1].max()*2)+2;Z=np.full((H,32),99.);Z0=np.full((H,32),99.);sol=np.zeros((H+2,32),bool)
    for v,im,uv,*_ in Q:
        v=v*16;a=v[1]-v[0];b=v[3]-v[0];n=[max(2,int(np.linalg.norm(w)*3)) for w in(a,b)];s,t=np.meshgrid((np.arange(n[0])+.5)/n[0],(np.arange(n[1])+.5)/n[1]);s,t=s.ravel()[:,None],t.ravel()[:,None]
        X=v[0]*(1-s)*(1-t)+v[1]*s*(1-t)+v[2]*s*t+v[3]*(1-s)*t;U=uv[0]*(1-s)*(1-t)+uv[1]*s*(1-t)+uv[2]*s*t+uv[3]*(1-s)*t;h,w=im.shape[:2];X=X[im[np.clip((U[:,1]*h).astype(int),0,h-1),np.clip((U[:,0]*w).astype(int),0,w-1),3]>0]
        i,j=(X[:,1]*2+1e-3).astype(int),(X[:,0]*2).astype(int);k=(i>=0)&(i<H)&(j>=0)&(j<32);i,j,z=i[k],j[k],X[k,2]
        np.minimum.at(Z0,(i,j),z);g=z>zf+2.4;np.minimum.at(Z,(i[g],j[g]),z[g])
        if abs(a[1])<.02 and abs(b[1])<.02 and abs(np.cross(a,b)[1])>8: g=(z>zf+2)&(z<zf+9);sol[i[g],j[g]]=1
    vide=(Z-zf>6.5)&((Z<90)|(ouvert>0));o=[]
    from scipy import ndimage as nd
    vide=nd.binary_closing(np.pad(vide,((0,0),(4,4)),mode='edge'),np.ones((1,5)))[:,4:-4]
    while 1:
        best=(0,)
        ht=np.zeros(32,int)
        for y in range(H-1,-1,-1):
            ht=np.where(vide[y],ht+1,0)
            for x0 in range(32):
                m_=999
                for x1 in range(x0,32):
                    m_=min(m_,ht[x1])
                    if m_<9: break
                    ar=(x1-x0+1)*m_
                    if ar>best[0] and x1-x0>=9 and sol[max(0,y-2):y+1,x0:x1+1].any(0).mean()>.6: best=(ar,x0,x1+1,y,m_)
        if best[0]<100: break
        _,x0,x1,y,h=best;d=Z[y:y+h,x0:x1]
        if (Z0[y:y+h,x0:x1]-zf>6).mean()<.3: vide[y:y+h,x0:x1]=0;continue        # une porte pleine devant
        zb=float(np.quantile(d[d<90],.3)) if (d<90).any() else zf+12;o.append([x0/2,x1/2,y/2,h/2,float(zf),zb]);vide[y:y+h,x0:x1]=0
    return [[round(float(v),2) for v in r] for r in o]
GARNISSABLES=set('vitrine_haute vitrine_ogivale_haute vitrine vitrine_ogivale archives_gothiques buffet_officine lingere chariot_livres etagere_murale dressoir_torsade cabinet_gothique meuble_bas desserte_soins vitrine_plate buffet_gothique'.split())
# meubles que la mesure ne sait pas lire : dit a la main
DIT={'dressoir_torsade_seul_haut':[[.5,15.5,.4,16.5,2.,11.5]],'desserte_soins':[[1.5,14.5,2.2,4.4,4.2,11.8],[1.5,14.5,6.9,4.4,4.2,11.8]]}
for k in 'seul gauche milieu droite'.split(): DIT[f'etagere_murale_{k}']=[[8.9,14.7,3.75,6.7,8.75,15.2],[.6,15.4,11.25,8,8.75,15.2]]
for k in 'gauche milieu droite'.split(): DIT[f'dressoir_torsade_{k}_haut']=DIT['dressoir_torsade_seul_haut']
# trois meubles a tablettes : mesures prises sur les tablettes elles-memes, plus le dessus du corps du bas
for i,sol,haut in(('archives_gothiques',-4.8,7.4),('vitrine_ogivale',-4.3,8.3),('lingere',-2.7,6.)):
    for k in 'seul gauche milieu droite'.split():
        T_=sorted(((e['from'],e['to']) for e in json.load(open(REC/i/f'{i}_{k}_haut.json'))['elements'] if e.get('name')=='tablette'),key=lambda e:e[0][1]);B_=[sol]+[t[1] for _,t in T_];P_=[f[1] for f,_ in T_]+[B_[-1]+haut]
        DIT[f'{i}_{k}_haut']=[[round(T_[0][0][0]+.1,2),round(T_[0][1][0]-.1,2),y,round(q-y,2),1.9,12.8] for y,q in zip(B_,P_)]
for k in 'seul gauche milieu droite'.split():
    DIT[f'vitrine_ogivale_haute_{k}_haut']=[[1.75,14.25,-4.3,22.9,1.9,12.8]];DIT[f'vitrine_haute_{k}_bas']=[[dict(milieu=.4,gauche=.4).get(k,3.),dict(milieu=15.6,droite=15.6).get(k,13.),11.5,20.,2.6,15.1]]
for m in SORTIE:
    if m['id'] not in GARNISSABLES: continue
    tx=image(REC/SANS.get(m['id'],(m['id'],))[0],{});nb=0
    for a in m['modeles']: a['rayons']=DIT.get(a['nom']) or [] if m['id'] in SANS else DIT.get(a['nom']) or rayons(lire_json(REC/m['id']/f"{a['nom']}.json",tx),m['id'] in('chariot_livres',));nb+=len(a['rayons'])
    m['garni']=int(nb>0);print('rayons',m['id'],{a['nom'][len(m['id'])+1:]:a['rayons'] for a in m['modeles'] if 'seul' in a['nom'] or len(m['modeles'])==1})
# ------------------------------------------------ vraies vitres : une face transparente (drapeau 16), le regard et la main passent au travers
def carreau(w,h):
    """verre ancien : a peine teinte, un bord, deux reflets en biais"""
    w,h=max(3,round(w*2)),max(3,round(h*2));y,x=np.mgrid[:h,:w];a=np.zeros((h,w,4),'uint8');a[...,:3]=(196,214,204);a[...,3]=20;q=(x+y*.62)%23;a[(q<3.2)&(x+y*.62<23*2)]=(226,236,228,58);a[(q>4.6)&(q<5.6)&(x+y*.62<23*2)]=(226,236,228,46)
    a[0]=a[:,0]=(222,232,224,74);a[-1]=a[:,-1]=(120,140,130,74);return a
def vitre(nom,P,w,h):
    if nom not in {n for n,*_ in MODELES}: return
    n,Q,mats=next(m for m in MODELES if m[0]==nom);im=carreau(w,h);S_=next(m for m in SORTIE if any(a['nom']==nom for a in m['modeles']))
    if 'fixe' not in mats: mats['fixe']=len(mats)
    while len(S_['matieres'])<len(mats): S_['matieres'].append('fixe');S_['noms'].append('');S_['hauts'].append('ffffff');S_['corrections'].append([1,1,1])
    H_,W_=im.shape[:2];Q.append((np.array(P,float)/16,ilot(im),np.array([(0,H_),(W_,H_),(W_,0),(0,0)],float),mats['fixe'],17))
def pan(nom,a,b,y0,y1): vitre(nom,[(b[0],y0,b[1]),(a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1])],hypot(b[0]-a[0],b[1]-a[1]),y1-y0)
for i in('vitrine','vitrine_haute'):
    A,B,C_,D_=(1.6,5.9),(5.,2.5),(11.,2.5),(14.4,5.9)
    for k,L in dict(seul=((A,B),(B,C_),(C_,D_)),gauche=(((0,2.5),C_),(C_,D_)),droite=((A,B),(B,(16,2.5))),milieu=(((0,2.5),(16,2.5)),)).items():
        for a,b in L: pan(f'{i}_{k}_bas',a,b,12.,31.2)
for i in('vitrine_ogivale','vitrine_ogivale_haute'):
    for k in 'seul gauche milieu droite'.split(): pan(f'{i}_{k}_haut',(1.7,3.),(14.3,3.),-4.3,19.4)
for k in 'seul gauche milieu droite'.split():
    x0,x1=(0 if k in('gauche','milieu') else .9),(16 if k in('droite','milieu') else 15.1);n=f'vitrine_plate_{k}';pan(n,(x0,3.1),(x1,3.1),11.,14.2);vitre(n,[(x1,15.,3.3),(x0,15.,3.3),(x0,18.5,11.3),(x1,18.5,11.3)],x1-x0,8.8)
    for x,o in((1.05,x0>0),(14.95,x1<16)):
        if o: vitre(n,[(x,11.,3.1),(x,11.,13.7),(x,18.,13.7),(x,14.5,3.1)],10.6,6)
# ------------------------------------------------ tri : ce qui ne se propose plus reste dans les mondes ; l'equerre passe d'un modele a l'autre
GROUPES=['livres_pile_1 livres_pile_2 livres_pile_3 livres_pile','livre_cuir livre_vert livre_rouge livre_ferme registre livre_noir livre_debout livre_debout_vert livre_debout_rouge livre_debout_bleu','plume_encrier encrier_double encrier_ivoire encrier','potiche_vagues potiche_grue','lutrin_chapelle lutrin_jade','tableau_noir tableau_haut tableau_large','vitrine vitrine_haute','vitrine_ogivale vitrine_ogivale_haute']
CACHES=set('livres_rangee manuels pile_livres pile_livres_haute globe_cabinet globe_sur_pied armille_bronze encrier_parchemins fioles chouette mineral livres_pile_2 livres_pile_3 livres_pile'.split())|{i for g in GROUPES for i in g.split()[1:] if not i.startswith('vitrine')}
for m in SORTIE: m['cache']=int(m['id'] in CACHES)
assert all(any(m['id']==i for m in SORTIE) for g in GROUPES for i in g.split()) and all(any(m['id']==i for m in SORTIE) for i in CACHES)
TAILLE={n:(lambda P:[round(float(P[:,0].max()-P[:,0].min()),2),round(float(P[:,1].max()),2),round(float(P[:,2].max()-P[:,2].min()),2)])(np.concatenate([v for v,*_ in Q])*16) for n,Q,_ in MODELES if Q}
MATS={m['id']:m for m in SORTIE}
def plein(n):
    """un contenu : son modele, sa taille et ses couleurs d'origine"""
    ma=GA if n.startswith('ga_') else MATS[n]['matieres'];return dict(nom=n,taille=TAILLE[n],teintes=['%02x%02x%02x'%tuple(int(x) for x in HAUT[k]) for k in ma])
for m in SORTIE: m['empile']=int(m['id'] in EMPILE)
CONTENUS=[dict(nom=a,objets=[plein(n) for n in b.split()]) for a,b in po.SETS]
# ------------------------------------------------ ecriture
pos=ranger(FILE);(S/'assets/ateliers1896/textures/block/meubles').mkdir(parents=True,exist_ok=True)
for p in (S/'assets/ateliers1896/textures/block/meubles').glob('*.png'): p.unlink()
# ombre au sol : bords doux, ouverte d'un ou de deux cotes entre deux modules
for n in range(4):
    t=(np.arange(32)+.5)/32;f=lambda x:(lambda z:z*z*(3-2*z))(np.clip(x/.24,0,1));g,d_=f(t),f(1-t);u=g*d_ if n==0 else g if n==1 else np.ones(32);a=np.zeros((32,32,4),'uint8');a[...,:3]=8;a[...,3]=np.round(255*((g*d_)[:,None]*u[None] if n<3 else f((1-np.hypot(*np.meshgrid(2*t-1,2*t-1)))*.6)));Image.fromarray(a).save(S/f'assets/ateliers1896/textures/block/meubles/ombre_{n}.png')
a=np.zeros((32,32,4),'uint8');a[...,:3]=255;t=(np.arange(32)+.5)/16-1;a[...,3]=np.round(255*np.clip(1-np.hypot(*np.meshgrid(t,t)),0,1)**1.6);Image.fromarray(a).save(S/'assets/ateliers1896/textures/block/meubles/ombre_4.png')   # lueur d'une lampe, coloree a l'affichage
for k,p in enumerate(planches): Image.fromarray(p).save(S/f'assets/ateliers1896/textures/block/meubles/planche_{k}.png',optimize=True)
o=bytearray(struct.pack('>i',len(MODELES)))
for nom,Q,_ in MODELES:
    b=nom.encode();o+=struct.pack('>H',len(b))+b+struct.pack('>i',len(Q))
    for v,il,uv,mt,fl in Q:
        p,x,y=pos[il];o+=struct.pack('>BBB12f8f',mt,p,fl,*v.ravel(),*((uv+[x,y])/COTE).ravel())
(S/'ateliers1896/meubles.bin').write_bytes(gzip.compress(bytes(o),9,mtime=0));(S/'ateliers1896/meubles.json').write_text(json.dumps(dict(onglets=OG,groupes=[g.split() for g in GROUPES],contenus=CONTENUS,planches=len(planches),meubles=SORTIE),ensure_ascii=False,separators=(',',':')),'utf8')
print(sorted(DET,key=lambda x:-x[1])[:12]);print(bilan);print(len(SORTIE),'meubles',len(MODELES),'modeles',stat,len(FILE),'ilots',len(planches),'planches, dernieres lignes',int(np.argwhere(planches[-1][...,3].any(1)).max()),'max matieres',max(len(m['matieres']) for m in SORTIE),'cases max',max(len(m['cases']) for m in SORTIE),'boites max',max(len(v) for m in SORTIE for v in m['volumes'].values()))
# ------------------------------------------------ icones
if 'sans' not in sys.argv:
    I=S/'assets/ateliers1896/textures/item/meubles';I.mkdir(parents=True,exist_ok=True)
    for p in I.glob('*.png'): p.unlink()
    for m in SORTIE:
        t=M();L=[[q['nom'],q['case']] for q in m['modeles'] if not m['joint'] or '_seul' in q['nom']];L=L[:1] if m.get('variantes') else L
        if m['sorte'] in('pile','pend'): L=[[m['id']+'_seul',(0,0,0)]]
        for n,c in L:
            for v,il,uv,mt,fl in next(q for a,q,_ in MODELES if a==n):
                px=FILE[il].astype(float).copy();px[...,:3]*=np.array([int(m['hauts'][mt][z:z+2],16) for z in(0,2,4)])/255;t.f.append(((v+np.array(c)-[.5,0,.5])*[-16,16,-16],px.astype('uint8'),uv/[px.shape[1],px.shape[0]],(1 if fl&1 else 0) if fl&2 else 5 if fl&1 else 3))
                if fl&16: t.f.pop();continue
                if fl&4: q_=t.f[-1];g=q_[1].copy();g[...,:3]=(g[...,:3]*.42).astype('uint8');t.f[-1]=(q_[0],g,q_[2],3)
        plat=m['id'].startswith('feuilles');mb.rendu(t,192,192,lac=28,tan_=55 if plat else 22,zoom=1.12,sol=False).resize((64,64),Image.BOX).save(I/f"{m['id']}.png")
