"""Produit tout ce qui est repetitif a partir de materiaux/*.json. Ne jamais modifier a la main src/main/generated.
  python outils/generer.py            genere et controle le registre
  python outils/generer.py --publier  ajoute les identifiants actuels au registre, pour toujours"""
import json,sys,shutil,pathlib
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import formes as F
ID='ateliers1896';R=pathlib.Path(__file__).resolve().parent.parent;G=R/'src/main/generated'
import numpy as np
from PIL import Image
fiches=[]
for f in sorted((R/'materiaux').glob('*.json')): fiches+=json.loads(f.read_text('utf8'))['fiches']
import textures
for f in fiches:                                  # une gamme de nuances devient autant de declinaisons
    o=[]
    for d in f['declinaisons']:
        for k,c in enumerate(d.get('nuances',())): o.append({**d,'id':f"{d['id']}_{k+1}",'nom':f"{d['nom']}, teinte {k+1}",'teinte':c})
        if 'nuances' not in d: o.append(d)
    for d in o:
        if 'teinte' in d:
            c=[int(d['teinte'][k:k+2],16) for k in(1,3,5)];b=textures.niveau(set(d['textures'].values()),c);d['clarte']=b
            d['textures']={k:textures.dessiner(t,b) for k,t in d['textures'].items()}
    for d in o: d['textures']={**{k:t for k,t in F.GLOBAUX.items() if any(b[6]==k for x in f['formes'] for bs in F.M.get(x,{}).values() for b in bs)},**d['textures']}
    f['declinaisons']=o
# fut cannele des colonnes de matiere : le meme dessin que les colonnes a chapiteau, sur leur propre pierre
_c=np.array(Image.open(R/'src/main/resources/assets/ateliers1896/toiles/fut_cannele.png').convert('RGBA'))[...,0]/100.
for f in fiches:
    if 'colonne' in f['formes']:
        for d in f['declinaisons']:
            t=d['textures'].get('f') or d['textures'].get('m') or d['textures']['p'];n=t+'_fut'
            if n not in textures.T: b=np.asarray(textures.T[t],float)[:32,:32,:3];b=b-b.mean(1,keepdims=True)+b.mean((0,1));textures.save(n,np.clip(b,0,255)*_c[...,None])  # sans les joints horizontaux
            d['textures']['f']=n
ORDRE=['pierre','brique','ardoise','marbre','cadre','verre','enduit','metal','dallage','bois','parquet','papier','teint','meuble'];fiches.sort(key=lambda f:ORDRE.index(f['famille']) if f['famille'] in ORDRE else 99)
blocs=[];fr={};total=0;par_forme={}
for f in fiches:
    for d in f['declinaisons']:
        for s in f['formes']:
            i=d['id']+('' if s in('plein','vitre') or f.get('modeles') else '_'+s)
            n=d['nom'] if s in('plein','vitre') or f.get('modeles') else f"{F.NOMS[s]} : {d['nom'][0].lower()+d['nom'][1:]}"
            blocs.append((i,s,f,d,n));total+=F.NOMBRE[s];par_forme[s]=par_forme.get(s,0)+F.NOMBRE[s]
ids=[b[0] for b in blocs];assert len(ids)==len(set(ids)),'identifiant en double'
# --- registre : un identifiant publie ne disparait jamais
reg=R/'registre.txt';pub=[l.strip() for l in reg.read_text('utf8').splitlines() if l.strip() and l[0]!='#'] if reg.exists() else []
manque=[p for p in pub if p not in ids]
if manque: sys.exit('ERREUR : identifiants publies mais absents : '+', '.join(manque[:20]))
if '--publier' in sys.argv:
    reg.write_text('# Identifiants publies. Ne jamais retirer une ligne.\n'+'\n'.join(pub+[i for i in ids if i not in pub])+'\n','utf8')
if G.exists(): shutil.rmtree(G)
def ecrire(p,o):
    p=G/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')),'utf8')
A=f'assets/{ID}/';D=f'data/{ID}/'
# --- textures, le premier carreau de 32 pixels, et la grande image etalee sur plusieurs blocs
utiles={t for *_,d,_ in blocs for t in d['textures'].values()}
for t in sorted(utiles):
    a=textures.T[t];px=textures.FINESSE.get(t,32);c=a.shape[0]//px;im=Image.fromarray(a)
    if t=='verre': im.putalpha(95)
    elif t in textures.ALPHA: im.putalpha(Image.fromarray(textures.ALPHA[t]))
    else: im=im.quantize(256,dither=0) if len(im.getcolors(65536) or range(999))<=256 else im
    b=G/A/'textures/block';(b/'grand').mkdir(parents=True,exist_ok=True);im.crop((0,0,px,px)).save(b/f'{t}.png')
    if c>1: im.save(b/f'grand/{t}.png')                                          # etalee sur c blocs par Etalage.java
# --- modeles communs a tous les materiaux
FACES={'north':(2,0),'south':(5,16),'west':(0,0),'east':(3,16),'down':(1,0),'up':(4,16)}
for s,sous in F.M.items():
    for n,bs in sous.items():
        el=[]
        for b in bs:
            fa={}
            for c,(k,v) in FACES.items():
                if b[7] and c not in b[7]: continue
                bord=c if b[k]==v else b[8]                 # tintindex : sans effet si le bloc n'a pas de teinte
                fa[c]={'texture':'#'+b[6],**({} if b[6] in F.GLOBAUX else {'tintindex':0}),**({'cullface':bord} if bord else {})}
            el.append({'from':list(b[:3]),'to':list(b[3:6]),'faces':fa})
        ecrire(f'{A}models/forme/{s}_{n}.json',{'parent':'minecraft:block/block',**({'display':{'gui':{'rotation':[30,135,0],'translation':[0,0,0],'scale':[.625]*3}}} if s=='escalier' else {}),'elements':el})
def teinte(d):
    """la texture est dessinee a une clarte reduite : on compense, sans changer la couleur"""
    c=[int(d['teinte'][k:k+2],16)/d['clarte'] for k in(1,3,5)];q=min(1,255/max(c));r,g,b=(round(x*q) for x in c);return 255<<24|r<<16|g<<8|b
def repli(d,k):
    t=d['textures'];return t.get(k) or t.get({'ph':'p','mh':'m','arete_h':'arete','c':'p','ch':'ph','pi':'p','f':'p'}.get(k,'p')) or t['p']
modeles=0;loot=lambda i,s:{'type':'minecraft:block','pools':[{'rolls':1,'entries':[{'type':'minecraft:item','name':f'{ID}:{i}'}],'conditions':[{'condition':'minecraft:survives_explosion'}]}]}
tags={'pioche':'pickaxe','hache':'axe'};T={'pickaxe':[],'axe':[],'stairs':[],'slabs':[],'fences':[]};liste=[]
for i,s,f,d,n in blocs:
    base=f"{ID}:block/{d['id']}/"
    def faire(nom,d=d):
        global modeles
        c=f"{A}models/block/{d['id']}/{nom}.json"
        if (G/c).exists(): return
        if f.get('modeles'):
            src=R/'meubles'/f['modeles'];ecrire(c,json.loads((src/f'{nom}.json').read_text('utf8')));modeles+=1
            for q in src.glob('*.png'): shutil.copy(q,G/A/'textures/block'/q.name)
            return
        if nom in F.VANILLA: p,k=F.VANILLA[nom];o={'parent':'minecraft:block/'+p,'textures':{x:f"{ID}:block/{d['textures']['p']}" for x in k}}
        else:
            s_=next(x for x in sorted(F.M,key=len,reverse=True) if nom.startswith(x+'_') and nom[len(x)+1:] in F.M[x]);u={b[6] for b in F.M[s_][nom[len(s_)+1:]]}
            o={'parent':f'{ID}:forme/{nom}','textures':{**{k:f'{ID}:block/{repli(d,k)}' for k in sorted(u)},'particle':f"{ID}:block/{d['textures']['p']}"}}
        ecrire(c,o);modeles+=1
    vus=set()
    e,inv=F.etats(s,lambda nom:(vus.add(nom),base+nom)[1])
    for v in vus: faire(v)
    ecrire(f'{A}blockstates/{i}.json',e);ecrire(f'{A}items/{i}.json',{'model':{'type':'minecraft:model','model':inv,**({'tints':[{'type':'minecraft:constant','value':teinte(d)-(1<<32)}]} if 'teinte' in d else {})}})
    ecrire(f'{D}loot_table/blocks/{i}.json',loot(i,s));fr[f'block.{ID}.{i}']=n
    if f['outil']: T[tags[f['outil']]].append(f'{ID}:{i}')
    if s in('escalier','dalle','barriere'): T[{'escalier':'stairs','dalle':'slabs','barriere':'fences'}[s]].append(f'{ID}:{i}')
    liste.append({'id':i,'forme':s,'materiau':d['id'],'suite':f.get('suite',f['famille']),'groupe':f['groupe'],'son':f['son'],'durete':f['durete'],**({'teinte':teinte(d)-(1<<32)} if 'teinte' in d else {})})
for t,v in T.items():
    ecrire(f"data/minecraft/tags/block/{'mineable/' if t in('pickaxe','axe') else ''}{t}.json",{'values':v})
    if t in('stairs','slabs','fences'): ecrire(f'data/minecraft/tags/item/{t}.json',{'values':v})
groupes=list(dict.fromkeys(f['groupe'] for f in fiches))
for k,g in enumerate(groupes): fr[f'itemGroup.{ID}.{k}']='Ateliers 1896 : '+g
fr[f'item.{ID}.equerre']='Équerre de bâtisseur';fr[f'item.{ID}.equerre.aide']='Clic droit : forme suivante. Accroupi : matériau suivant. Sur un petit objet, un tableau, un lutrin ou une vitrine : modèle suivant. Sur une colonne : contre le mur, ou grosse colonne si quatre se touchent en carré.'
ecrire(f'{A}lang/fr_fr.json',fr);ecrire(f'{A}lang/en_us.json',fr)
im=Image.new('RGBA',(16,16));[im.putpixel((x,y),(184,150,84,255)) for x in range(2,14) for y in range(2,14) if x<5 or y>10];(G/A/'textures/item').mkdir(parents=True,exist_ok=True);im.save(G/A/'textures/item/equerre.png')
ecrire(f'{A}models/item/equerre.json',{'parent':'minecraft:item/handheld','textures':{'layer0':f'{ID}:item/equerre'}});ecrire(f'{A}items/equerre.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/equerre'}})
fr[f'item.{ID}.pincette']='Pincette (flèches : déplacer ; accroupi : hauteur, tourner)'
im=Image.new('RGBA',(16,16))
for t in range(12):
    e=1 if t<2 else 2 if t<9 else 1
    for s_,c in((-e,(196,164,96,255)),(e,(140,110,58,255))): im.putpixel((8+s_,14-t),c)
for x in(7,8,9): im.putpixel((x,2),(214,184,120,255));im.putpixel((x,1),(160,128,70,255))
im.putpixel((8,14),(110,86,46,255));im.save(G/A/'textures/item/pincette.png');ecrire(f'{A}models/item/pincette.json',{'parent':'minecraft:item/handheld','textures':{'layer0':f'{ID}:item/pincette'}});ecrire(f'{A}items/pincette.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/pincette'}})
fr[f'item.{ID}.compas']='Compas'
im=Image.new('RGBA',(16,16))
for t in range(12):
    for x,c in((7-t*5//11,(184,150,84,255)),(8+t*5//11,(150,118,62,255))): im.putpixel((x,2+t),c);im.putpixel((min(15,x+1),2+t),c)
for x in(7,8): im.putpixel((x,1),(214,184,120,255));im.putpixel((x,2),(214,184,120,255))
im.save(G/A/'textures/item/compas.png');ecrire(f'{A}models/item/compas.json',{'parent':'minecraft:item/handheld','textures':{'layer0':f'{ID}:item/compas'}});ecrire(f'{A}items/compas.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/compas'}})
ecrire(f'{A}blockstates/voute.json',{'variants':{'':{'fabric:type':f'{ID}:voute','attente':{'model':f'{ID}:block/pierre_unie_9/plein_cube'}}}});fr[f'block.{ID}.voute']='Ouvrage du compas'
shutil.copytree(R/'outils/icones',G/A/'textures/gui/compas')
# --- pieces a poser : les dessins sont dans Piece.java, les matieres et les onglets dans finitions.json
import re
PIECES={c:(i,n) for c,i,n in re.findall(r'(\w+)\("([a-z_0-9]+)", "([^"]+)", Genre',(R/'src/main/java/fr/ateliers1896/forme/Piece.java').read_text('utf8'))};assert len(PIECES)>30 and not {i for i,_ in PIECES.values()}&set(ids)
FI=json.loads((R/'finitions.json').read_text('utf8'));_v={p for o in FI['onglets'] for p in o['pieces']}|{'LAMBRIS','ENCADRE'};ANCIENNES=[p for p in PIECES if p not in _v];PIECES={k:v for k,v in PIECES.items() if k in _v};FINIT={f['id']:f for f in FI['finitions']};PLEINS={i:d for i,s,f,d,n in blocs if s in('plein','vitre')};objets=[];CLES=('principale','fond','filet','vitre')
for f,s,q in((f,s,f"{d['id']}") for i,s,f,d,n in blocs if s in('lambris','cadre') for d in(d,)):       # les anciens panneaux, chacun dans sa matiere
    d=next(x for x in f['declinaisons'] if x['id']==q);base=re.sub('_(dore|clair)$','',q) if s=='cadre' else q
    FINIT[q+'_'+s]={'id':q,'nom':d['nom'][0].lower()+d['nom'][1:],'ancien':s,**(dict(zip(CLES,(base+'_montant',base+'_champ',base+'_champ','verre_ambre'))) if s=='lambris' else dict(zip(CLES,(base,base,'dorure' if q.endswith('_dore') else 'pierre_unie_10','verre_ambre'))))}
onglets=list(dict.fromkeys(o['nom'] for o in FI['onglets']))
for i,n in PIECES.values(): ecrire(f'{A}blockstates/{i}.json',{'variants':{'':{'fabric:type':f'{ID}:piece','attente':{'model':f'{ID}:block/brun_cire/plein_cube'}}}});fr[f'block.{ID}.{i}']=n
TOURNE=FI['tourne'];CLARTES=(.30,.40,.52,.68,.84,1.,1.24)
for k,f in list(FINIT.items()): FINIT[k+'_tourne']={**f,**{c:TOURNE.get(f[c],f[c]) for c in CLES},'ancien':None}
for k,f in FINIT.items():
    for c in CLES: assert f[c] in PLEINS,(k,f[c])
    ecrire(f'{A}models/matieres/{k}.json',{'parent':'minecraft:block/block','textures':{**{x:f"{ID}:block/{PLEINS[f[c]]['textures']['p']}" for x,c in zip('pdfv',CLES)},'l':'minecraft:block/black_concrete','particle':f"{ID}:block/{PLEINS[f['principale']]['textures']['p']}"}})
import icones_toiles
TOILES={p for p in PIECES if p in icones_toiles.MURS}|{p for p,(i,n) in PIECES.items() if list(PIECES).index(p)>=list(PIECES).index('SOL_HONGRIE')}
def ton(b,k=1):
    t=teinte(PLEINS[b]) if 'teinte' in PLEINS[b] else 0xffffffff;return (255<<24|sum(min(255,int((t>>q&255)*k))<<q for q in(0,8,16)))-(1<<32)
def quatre(f):
    r=[]
    for c in CLES: x=PLEINS[f[c]];z=teinte(x) if 'teinte' in x else -1;r.append((textures.T[x['textures']['p']],[(z>>q&255)/255 for q in(16,8,0)]))
    return r
# boiserie et panneau encadre en bloc plein : dessines par MurModele ; ici l'objet, et l'image au loin
for k,f in FINIT.items():
    if not f.get('ancien'): continue
    m=quatre(f);im=Image.fromarray(icones_toiles.mur('encadre' if f['ancien']=='cadre' else 'lambris',0,m).astype('uint8')).convert('RGB');(G/A/'textures/block/plat').mkdir(parents=True,exist_ok=True);im.save(G/A/f'textures/block/plat/{k}.png')
    t,c=m[0];Image.fromarray(np.clip(np.asarray(t,float)[:32,:32,:3]*c,0,255).astype('uint8')).save(G/A/f'textures/block/plat/{k}_bout.png')
    ecrire(f'{A}models/block/plat/{k}.json',{'parent':'minecraft:block/cube_column','textures':{'side':f'{ID}:block/plat/{k}','end':f'{ID}:block/plat/{k}_bout'}});ecrire(f'{A}blockstates/{k}.json',{'variants':{'':{'model':f'{ID}:block/plat/{k}'}}});ecrire(f'{A}items/{k}.json',{'model':{'type':'minecraft:model','model':f'{ID}:block/plat/{k}'}})
for o in FI['onglets']:
    inc=o.get('incline',False);liste_f=o.get('finitions') or [k for k,f in FINIT.items() if f.get('ancien')==o['anciens']]
    for p in o['pieces']:
        pi,pn=PIECES[p]
        for k in liste_f:
            if o.get('tourne'): k+='_tourne'
            f=FINIT[k]
            for v,vn in enumerate(o.get('variantes') or [None]):
                # une couleur remplace la matiere dans le nom, sauf s'il y a plusieurs matieres
                suite=f['id'] if vn is None else vn if len(liste_f)==1 else f"{vn}_{f['id']}";nom=f['nom'] if vn is None else vn if len(liste_f)==1 else f"{vn}, {f['nom']}"
                i=f"{pi}{'_incline' if inc else ''}_{suite}";assert i not in ids and all(x['id']!=i for x in objets),i
                objets.append({'id':i,'piece':p,'incline':inc,'variante':v,'matieres':['marbre_use_brun' if p=='CHEMINEE_K_FOYER' and k_==2 and f[CLES[0]].startswith(('brun','noyer')) else f[c] for k_,c in enumerate(CLES)],'onglet':o['nom']});fr[f'item.{ID}.{i}']=f"{pn}{' incliné' if inc and p!='CORNICHE' else ' inclinée' if inc else ''} : {nom}"
                if p in TOILES:
                    ecrire(f'{A}models/item/{i}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'{ID}:item/{i}'}});ecrire(f'{A}items/{i}.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/{i}'}});matieres=[]
                    for c in CLES:
                        x=PLEINS[f[c]];z=teinte(x) if 'teinte' in x else -1;matieres.append((textures.T[x['textures']['p']],[(z>>q&255)/255 for q in(16,8,0)]))
                    icones_toiles.icone(p,matieres).save(G/A/f'textures/item/{i}.png');continue
                ecrire(f'{A}models/item/{i}.json',{'fabric:type':f'{ID}:piece','piece':p,'incline':inc,'variante':v,'parent':f'{ID}:matieres/{k}'})
                ecrire(f'{A}items/{i}.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/{i}','tints':[{'type':'minecraft:constant','value':x} for x in(*(ton(f[c]) for c in CLES),-1,-1,*(ton(f[c],q) for c in CLES[:3] for q in CLARTES))]}})
# --- carreaux peints : rectangles pour le code Java, images pour les couleurs fixes
import peintre
(G/'ateliers1896').mkdir(parents=True,exist_ok=True);(G/'ateliers1896/peintures.txt').write_text(peintre.fichier(),'utf8');(G/A/'textures/block/peint').mkdir(parents=True,exist_ok=True)
for n,(a,m) in peintre.IMAGES.items():
    if not n.startswith('vitrail'): continue                                     # le reste sert aux pieces retirees, voir Piece.retiree
    Image.fromarray(a if m else a[...,:3]).save(G/A/f'textures/block/peint/{n}.png')
for k in range(7): Image.new('RGBA',(1024,1024)).save(G/A/f'textures/block/peint/reserve_{k}.png')          # places ou le jeu compose les toiles, voir Composeur.java
ME=json.loads((R/'src/main/resources/ateliers1896/meubles.json').read_text('utf8'))
for m in ME['meubles']:
    i=m['id'];assert i not in ids and all(x['id']!=i for x in objets) and i not in {q for q,_ in PIECES.values()},i
    ecrire(f'{A}blockstates/{i}.json',{'variants':{'':{'fabric:type':f'{ID}:meuble','attente':{'model':f'{ID}:block/brun_cire/plein_cube'}}}});ecrire(f'{A}models/item/{i}.json',{'parent':'minecraft:item/generated','textures':{'layer0':f'{ID}:item/meubles/{i}'}});ecrire(f'{A}items/{i}.json',{'model':{'type':'minecraft:model','model':f'{ID}:item/{i}'}});ecrire(f'{D}loot_table/blocks/{i}.json',loot(i,''));fr[f'block.{ID}.{i}']=m['nom'];T['axe'].append(f'{ID}:{i}')
ecrire(f'{A}blockstates/composition.json',{'variants':{'':{'fabric:type':f'{ID}:composition','attente':{'model':f'{ID}:block/brun_cire/plein_cube'}}}});fr[f'block.{ID}.composition']='Petits objets';T['axe'].append(f'{ID}:composition')
for k,n in enumerate(ME['onglets']): fr[f'itemGroup.{ID}.meubles_{k}']='Ateliers 1896 : '+n
# --- couleurs : ordre des seize teintures du jeu
TEINTURES='white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split()
FAM=[dict(zip(TEINTURES,'creme ocre prune turquoise ocre vert rose gris gris turquoise prune bleu brun vert rouge noir'.split())),dict(zip(TEINTURES,'laiteux ambre prune canard ambre bouteille prune laiteux laiteux canard prune nuit ambre bouteille prune nuit'.split())),dict(zip(TEINTURES,'grise ocre prune bleue ocre verte rouge grise grise bleue prune bleue ocre verte rouge grise'.split())),{t:t for t in TEINTURES}]
MATS={d['id'] for f in fiches for d in f['declinaisons']};gammes={}
for a in MATS:
    for deb,fam in(('papier_ovale_',0),('papier_feuillage_',0),('verre_',1),('toit_',2),('velours_',3),('bois_peint_',3)):
        if not a.startswith(deb): continue
        r=a[len(deb):];v=next((x for x in sorted(set(FAM[fam].values()),key=len,reverse=True) if r==x or r.startswith(x+'_')),None)
        if v is None: continue
        q=r[len(v):];gammes[a]=[next((x for x in(deb+FAM[fam][t]+q,deb+FAM[fam][t]) if x in MATS),None) for t in TEINTURES]
moyennes={}
for i,x in PLEINS.items():
    z=teinte(x) if 'teinte' in x else -1;q=np.asarray(textures.T[x['textures']['p']],float)[...,:3].mean((0,1));moyennes[i]=sum(int(min(255,q[k]*(z>>(16-8*k)&255)/255))<<(16-8*k) for k in range(3))
for k,n in enumerate(onglets): fr[f'itemGroup.{ID}.pieces_{k}']='Ateliers 1896 : '+n
ecrire(f'{A}lang/fr_fr.json',fr);ecrire(f'{A}lang/en_us.json',fr);ecrire('data/minecraft/tags/block/mineable/pickaxe.json',{'values':T['pickaxe']+[f'{ID}:voute']});ecrire('data/minecraft/tags/block/mineable/axe.json',{'values':T['axe']+[f'{ID}:{i}' for i,_ in PIECES.values()]})
ecrire('ateliers1896/catalogue.json',{'gammes':gammes,'moyennes':moyennes,'panneaux':{k:[f[c] for c in CLES] for k,f in FINIT.items() if f.get('ancien')},'groupes':groupes,'blocs':liste,'onglets':onglets,'objets':objets,'formes':{s:{n:[list(b[:6]) for b in bs] for n,bs in v.items()} for s,v in {**F.M,**F.SOLIDES}.items()}})
# --- controles
err=[]
for p in (G/A/'blockstates').glob('*.json'):
    for m in set(__import__('re').findall(r'"model":"ateliers1896:([^"]+)"',p.read_text('utf8'))):
        if not (G/A/'models'/(m+'.json')).exists(): err.append((p.name,m))
assert not err,err[:5]
for s,sous in F.M.items():
    for n,bs in sous.items():
        for b in bs: assert all(0<=b[k]<b[k+3]<=16 for k in range(3)),(s,n,b)
nf=sum(1 for p in G.rglob('*') if p.is_file())
print(f'{len(blocs)} blocs, {total} etats, {modeles} modeles, {len(utiles)} textures, {sum((textures.T[t].shape[0]//textures.FINESSE.get(t,32))**2 for t in utiles)} carreaux, {nf} fichiers generes, {len(pub)} identifiants publies')
print(len(objets),'objets de pieces');print('Etats par forme :',par_forme)
