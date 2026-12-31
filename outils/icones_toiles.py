"""Icones d'inventaire des toiles : la piece vue de face, dans sa matiere. Appele par generer.py."""
import pathlib,numpy as np
from PIL import Image
D=pathlib.Path(__file__).resolve().parent.parent/'src/main/resources/assets/ateliers1896/toiles';_c={}
def lire(n):
    if n in _c: return _c[n]
    if (D/f'{n}.png').exists(): _c[n]=np.array(Image.open(D/f'{n}.png').convert('RGBA'));return _c[n]
    # fenetre : carreaux ranges dans une planche, voir toiles.txt
    _,_,pl,l=next(x.split() for x in (D.parents[2]/'ateliers1896/toiles.txt').read_text().splitlines() if x.startswith(f'n {n} '));a=lire(pl);w=int(n.split('_')[1]);l=[int(i) for i in l.split(',')]
    _c[n]=np.concatenate([np.concatenate([a[i//16*32:i//16*32+32,i%16*32:i%16*32+32] for i in l[y:y+w]],1) for y in range(0,len(l),w)])
    return _c[n]
def poser(n,mats,moy=False,cols=None):
    """mats : quatre couples (texture, teinte 0-1)"""
    a=lire(n);h,w=a.shape[:2];y,x=np.mgrid[:h,:w];o=np.zeros((h,w,4));k=a[...,0]/100.
    for i,(t,c) in enumerate(mats[:3]):
        m=(a[...,1]&3)==i;q=np.asarray(t,float)[...,:3]*c;b=np.broadcast_to(q.mean((0,1)),(h,w,3)) if moy else q[y%q.shape[0],x%q.shape[1]];o[m,:3]=(b*k[...,None])[m]
    o[...,3]=a[...,3];return np.clip(o,0,255)
def verre(n,mats):
    a=lire(n).astype(float);t,c=mats[3];m=(np.asarray(t,float)[...,:3]*c).mean((0,1));z=a[...,3]==254;a[z,:3]=m*(a[z,0:1]/100);a[a[...,3]>0,3]=255;return np.clip(a,0,255)
def icone(p,mats):
    if p=='SOL_HONGRIE':
        a=poser('sol_hongrie',mats,True);bon=[m for m in range(256) if all(not m>>(4+d)&1 or (m>>d&1 and m>>((d+1)%4)&1) for d in range(4))];r=np.zeros((64,64,4))
        for j in range(2):
            for i in range(2):
                m=(1 if i==0 else 4)|(2 if j==0 else 8);m|={(0,0):16,(1,0):32,(1,1):64,(0,1):128}[(i,j)];n=bon.index(m)*8+j*2+i;b,c=n//24*32,n%24*32;r[j*32:j*32+32,i*32:i*32+32]=a[b:b+32,c:c+32]
    elif p=='FENETRE_GOTHIQUE': c=poser('fenetre_3_5',mats);v=verre('fenetre_3_5_verre',mats);r=np.where(c[...,3:]>0,c,v)
    elif p=='CORNICHE_LEGERE': c=poser('corniche_denticules',mats);r=np.concatenate([c,c],1)
    elif p=='CADRE_PERLES':
        c=poser('cadre_perles',mats);r=np.zeros((56,56,4))
        for (y,x,h,w),(v,u) in {(0,0,12,12):(0,0),(0,44,12,12):(0,20),(44,0,12,12):(20,0),(44,44,12,12):(20,20),(0,12,12,32):(0,32),(44,12,12,32):(20,32),(12,0,32,12):(0,64),(12,44,32,12):(0,84)}.items(): r[y:y+h,x:x+w]=c[v:v+h,u:u+w]
    else: r=poser('arche_3',mats)
    h,w=r.shape[:2];n=max(h,w);q=np.zeros((n,n,4));q[(n-h)//2:(n-h)//2+h,(n-w)//2:(n-w)//2+w]=r;i=Image.fromarray(q.astype('uint8'));return i.resize((64,64),Image.BOX if n>64 else Image.NEAREST)
# ------------------------------------------------ lot 2
import functools
@functools.lru_cache(None)
def _lignes():
    r={}
    for f in('toiles.txt','toiles2.txt','toiles3.txt'):
        for l in (D.parents[2]/'ateliers1896'/f).read_text().splitlines(): m=l.split(' ');r.setdefault((m[0],m[1]),m[2:])
    return r
def ensemble(nom,w):
    """image complete d'un ensemble range par carreaux ; -1 : carreau vide"""
    if ('n',nom) not in _lignes(): return lire(nom)
    pl,l=_lignes()[('n',nom)];a=lire(pl);l=[int(i) for i in l.split(',')];v=np.zeros((32,32,4),'uint8');c=[v if i<0 else a[i//16*32:i//16*32+32,i%16*32:i%16*32+32] for i in l];return np.concatenate([np.concatenate(c[y:y+w],1) for y in range(0,len(c),w)])
def peindre(a,mats,moy=False):
    h,w=a.shape[:2];y,x=np.mgrid[:h,:w];o=np.zeros((h,w,4));k=a[...,0]/100.;hz=(a[...,1]&16)>0
    for i,(t,c) in enumerate(mats[:3]): m=(a[...,1]&3)==i;q=np.asarray(t,float)[...,:3]*c;b=np.broadcast_to(q.mean((0,1)),(h,w,3)) if moy else np.where(hz[...,None],q[x%q.shape[0],y%q.shape[1]],q[y%q.shape[0],x%q.shape[1]]);o[m,:3]=(b*k[...,None])[m]
    o[...,3]=a[...,3];return np.clip(o,0,255)
def sur(b,h): return np.where(h[...,3:]>0,h,b)
def _pave(o,x0,y0,x1,y1,mat,k=1.):
    q=np.asarray(mat[0],float)[...,:3]*mat[1]*k;y,x=np.mgrid[y0:y1,x0:x1];o[y0:y1,x0:x1,:3]=np.clip(q[y%q.shape[0],x%q.shape[1]],0,255);o[y0:y1,x0:x1,3]=255;o[y0,x0:x1,:3]=np.minimum(o[y0,x0:x1,:3]*1.25,255);o[y1-1,x0:x1,:3]*=.6
def _taille(n,w,h,mats,moy=False): return peindre(ensemble(f'{n}_{w}_{h}',w),mats,moy)
def lot2(p,mats):
    n=p.lower().replace('sol_leger_','sol_').replace('miroir_l_','miroir_').replace('arche_t_','arche_');L=_lignes()
    if n.startswith('sol_'):
        px,pz=map(int,L[('q',n)]);a=ensemble(n,px);z=a[46*pz*32:46*pz*32+64,:64];return peindre(z,mats,n!='sol_carrelage')
    if n.startswith('plafond_'): n=n.replace('plafond_leger_','plafond_');px,pz=map(int,L[('q',n)]);a=peindre(ensemble(n,px),mats);k=max(2,min(3,max(px,pz)));return np.tile(a,(3,3,1))[:k*32,:k*32]
    if n.startswith('corniche_'): c=peindre(lire(n),mats);return np.concatenate([c,c],1)
    if n.startswith('arche_'): a=peindre(ensemble(n+'_3',3),mats);return a
    if n.startswith('cadre_') and ('e',n) in L:
        e=int(L[('e',n)][0]);c=peindre(lire(n),mats);g=e+32;f=32-e;r=np.zeros((g+e,g+e,4))
        for (y,x,h,w),(v,u) in {(0,0,e,e):(0,0),(0,g,e,e):(0,f),(g,0,e,e):(f,0),(g,g,e,e):(f,f),(0,e,e,32):(0,32),(g,e,e,32):(f,32),(e,0,32,e):(0,64),(e,g,32,e):(0,64+f)}.items(): r[y:y+h,x:x+w]=c[v:v+h,u:u+w]
        return r
    if n.startswith('miroir_'): n=n.replace('miroir_','cadre_');n=n.replace('_simple','');return sur(ensemble(n+'_glace_2_3',2),_taille(n,2,3,mats))
    if n.startswith('cadre_'): return _taille(n,2,3,mats)
    if n.startswith('biblio'):
        x='_x' if 'parchemins' in n else '';b=np.zeros((96,64,4));_pave(b,0,0,64,96,mats[1],.3);l=np.tile(lire('rouleaux'),(2,2,1)) if x else lire('livres_mele' if 'mele' in n else 'livres_cuir').reshape(-1,512,4)
        if not x: l=ensemble('livres_mele' if 'mele' in n else 'livres_cuir',8)[-64:,:64]
        b[:64]=sur(b[:64],l);return sur(b,_taille('biblio'+x,2,3,mats))
    if n.startswith('cheminee_k_'):
        a=peindre(ensemble('cheminee_5',5),mats);t=n[11:]
        if t=='foyer': r=np.zeros((32,32,4));r[:]=(24,20,18,255);_pave(r,0,26,32,32,mats[2]);return r
        if t=='tablette': r=np.zeros((32,64,4));_pave(r,0,8,64,13,mats[0]);_pave(r,3,13,61,18,mats[0]);_pave(r,5,18,59,22,mats[0]);return r
        x,y={'pied':(0,2),'jambage':(0,1),'tete':(0,0),'linteau':(1,0),'milieu':(2,0)}[t];return a[y*32:y*32+32,x*32:x*32+32]
    if n.startswith('rampant_'):
        q=peindre(ensemble(n,1),mats) if ('n',n) in L else None;a=np.concatenate([q[64:96],q[32:64]]) if q is not None else np.concatenate([np.zeros((16,32,4)),peindre(lire(n),mats),np.zeros((16,32,4))]);a=np.concatenate([a,a],1);r=np.zeros((112,64,4))
        for x in range(64): r[48-x*3//4:112-x*3//4,x]=a[:,x]                # la pente
        return r
    if n.startswith('plat_'): a=peindre(ensemble(n+('_1_2' if 'claire' in n else '_1_1'),1),mats);return np.concatenate([a,a],1)
    if n.startswith('cheminee'): a=peindre(ensemble('cheminee_4',4),mats);a[32:,32:96]=(24,20,18,255);return a
    if n.startswith('rideau_'):
        if 'feston' in n: return _taille('rideau_feston',2,1,mats,True)
        a=_taille(n.replace('_leger',''),2,3,mats,True);return sur(_taille('rideau_portiere_doublure',2,3,mats,True),a) if 'portiere' in n else a
    if n.startswith('tapis_rond_'):
        pal=[[int(q[i:i+2],16) for i in(0,2,4)] for q in L[('c',n.split('_')[2])][0].split(',')];a=ensemble('tapis_rond_3',3);o=np.zeros(a.shape,'uint8');o[...,:3]=np.clip(np.array(pal)[a[...,1]]*(a[...,0:1]/100.),0,255);o[...,3]=a[...,3];return o
    if n.startswith('tapis_'):
        c=n.replace('_plein','').split('_')[1];pal=[[int(q[i:i+2],16) for i in(0,2,4)] for q in L[('c',c)][0].split(',')];f=ensemble('tapis_champ_1_1',6);b=ensemble('tapis_bord',3);o=np.zeros((128,128,4),'uint8');o[32:96,32:96]=f[64:128,64:128];t=b[:,:32];a=b[:,32:64]
        for r in range(4): o[:32,32:64]=t;o[:32,64:96]=t;o[:32,:32]=a;o=np.rot90(o).copy()
        q=np.array(pal,float)[np.minimum(o[...,1],13)]*(o[...,0:1]/100);r=np.concatenate([np.clip(q,0,255),np.full((128,128,1),255.)],-1)
        if 'plein' in n: _pave(r,0,118,128,128,mats[0])
        return r
    r=np.zeros((64,64,4))
    if n.startswith('balustre_') or n.startswith('balustrade_'):
        q=lire('balustre_'+n.split('_',1)[1]);a=peindre(q,mats);r=np.zeros((32,64,4))
        for k in range(2):
            if a[:,0,3].any() or 'fer' in n or 'arcades' in n or 'entrelacs' in n: r[:,k*32:k*32+32]=a
            else:
                for c in range(3): x=int(k*32+(c+.5)*32/3-8);r[:,max(0,x):x+16]=sur(r[:,max(0,x):x+16],a[:,8+max(0,-x):24][:,:r[:,max(0,x):x+16].shape[1]])
        _pave(r,0,0,64,4,mats[0]);_pave(r,0,4,64,6,mats[2]);_pave(r,0,28,64,32,mats[0]);return r
    if n=='poteau_leger': a=peindre(lire('poteau'),mats);r=np.zeros((44,32,4));r[8:36,5:27]=a[2:30,5:27];_pave(r,3,3,29,8,mats[0]);_pave(r,3,36,29,42,mats[0]);return r
    if n in('tete_boule','tete_fleuron','tete_vase'): return peindre(lire(n),mats)
    if n.startswith('tete_'):
        r=np.zeros((32,32,4));g=peindre(lire('godrons'),mats)
        if 'gradins' in n: _pave(r,5,26,27,30,mats[0]);_pave(r,8,22,24,26,mats[2]);_pave(r,11,18,21,22,mats[0])
        elif 'tablette' in n: _pave(r,6,26,26,29,mats[2]);_pave(r,4,20,28,26,mats[0])
        elif 'coussin' in n: _pave(r,6,28,26,30,mats[2]);r[20:28,6:26]=g[20:28,6:26]
        else:
            y,x=np.mgrid[:32,:32];m=np.hypot(x-15.5,y-20)<9;r[m]=g[m]
        return r
    if n.startswith('colonne_'):
        t=n.split('_')[2];r=np.zeros((96,40,4));f=peindre(lire('fut_'+t),mats)
        for y in range(24,72,32): h=min(32,72-y);r[y:y+h,11:29]=f[:h,7:25]
        _pave(r,2,84,38,96,mats[0]);_pave(r,6,78,34,84,mats[2]);_pave(r,9,70,31,78,mats[0]);c=peindre(lire('corbeille_godrons'),mats);r[7:27,7:33]=c[11:31,3:29];_pave(r,9,25,31,28,mats[2]);_pave(r,3,0,37,5,mats[0]);_pave(r,5,5,35,7,mats[2]);return r
    if n.startswith('echelle'):
        r=np.zeros((64,40,4))
        for y in(6,18,30,42,54): _pave(r,5,y,35,y+3,mats[0])
        _pave(r,4,0,8,64,mats[0]);_pave(r,32,0,36,64,mats[0]);return r
    raise KeyError(p)
# panneaux de mur a plat
MURS=dict(PANNEAU='panneau',INCRUSTE='incruste',GOTHIQUE='gothique',PLINTHE='plinthe',CIMAISE='cimaise',LAMBRIS='lambris',ENCADRE='encadre')
def mur(n,i,mats): a=lire('boiserie_'+n);return peindre(a[:32,i*32:i*32+32],mats)
_icone=icone
def icone(p,mats):
    if p in('SOL_HONGRIE','FENETRE_GOTHIQUE','CORNICHE_LEGERE','CADRE_PERLES','ARCHE_CINTRE'): return _icone(p,mats)
    r=mur(MURS[p],0,mats) if p in MURS else lot2(p,mats);h,w=r.shape[:2];n=max(h,w);q=np.zeros((n,n,4));q[(n-h)//2:(n-h)//2+h,(n-w)//2:(n-w)//2+w]=r;i=Image.fromarray(q.astype('uint8'));return i.resize((64,64),Image.BOX if n>64 else Image.NEAREST)
