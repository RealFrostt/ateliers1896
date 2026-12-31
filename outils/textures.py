"""Dessine toutes les textures du mod. Rien n'est repris d'un autre projet : tout est calcule ici."""
import numpy as np
N=256
T={}
def save(n,a): T[n]=np.clip(a,0,255).astype(np.uint8)

from bruit import fbm,noise,hx
def warp(a,dx,dy):
    y,x=np.mgrid[:N,:N];return a[(y+np.round(dy).astype(int))%N,(x+np.round(dx).astype(int))%N]
def nrm(a): 
    r=a.ravel().argsort().argsort().reshape(a.shape);return r/(a.size-1)
def ramp(v,cs):
    c=np.array([hx(s) for s in cs]);return c[np.clip((v*len(cs)).astype(int),0,len(cs)-1)]
# ---- marbre de Campan vert : amandes vertes etirees, reseau creme et rose
wx=(fbm(200,3,3)-.5)*58;wy=(fbm(210,3,3)-.5)*46
b=warp(fbm(220,4,9,4),wx,wy);n2=warp(fbm(230,2,8,4),wy*.8,wx*.8);n3=warp(fbm(240,2,5,3),wx,wy)
b2=warp(fbm(270,7,26,3),wx,wy);g=.55+(nrm(b)-.5)*.30+(nrm(b2)-.5)*.50+(noise(250,64,64)-.5)*.10
im=ramp(np.clip(g,0,.999),['#414d42','#4c5a4c','#586858','#657565','#728170','#808d7b','#8f9a87'])
def ligne(n,l):  # veines d'epaisseur constante
    c=n-np.median(n);gx=(np.roll(c,-1,1)-np.roll(c,1,1))/2;gy=(np.roll(c,-1,0)-np.roll(c,1,0))/2
    return abs(c)/(np.hypot(gx,gy)+.006)
def doux(a):
    for _ in range(2): a=(a*2+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/6
    return a
e=fbm(280,8,8,2);l1=ligne(doux(n2),1);l2=ligne(doux(warp(fbm(290,3,9,3),wx,wy)),1);l3=ligne(doux(n3),1)
im[(l1<1.35*e)]=hx('#a3a892');im[(l1<.95*e)&(e>.40)]=hx('#c9c3ad')
im[(l2<.6*e)&(e>.53)]=hx('#b9b7a1')
gate=fbm(260,3,3,2)>.5
im[(l3<1.25*e)&gate]=hx('#93796a');im[(l3<.6*e)&gate]=hx('#ae8d7c')
save('campan',im)

def bois(s,col=0,larg=None):
    a=fbm(s,24,2,3);f=noise(s+20,128,6);w=(fbm(s+30,3,3,2)-.5)*7
    m=warp(fbm(s+50,64,3,2),w,0);v=.52+(warp(a,w,0)-.5)*.42+(m-.5)*.55+(warp(f,w,0)-.5)*.34
    if larg:
        rr=np.random.default_rng(s)
        for i in range(N//larg):
            o=int(rr.integers(0,N));c=[0,int(rr.integers(100,156))]
            for j in range(2):
                yy=(o+np.arange(c[j],c[1] if j==0 else N))%N
                sl=v[yy][:,i*larg:(i+1)*larg]+rr.normal(0,.09);v[np.ix_(yy,range(i*larg,(i+1)*larg))]=sl
                v[yy[0],i*larg:(i+1)*larg]=.02
        v[:,::larg]=.02
    return v
save('parquet',ramp(np.clip(bois(340,larg=8)+.04,0,.999),['#3a2318','#472c1e','#543524','#613e2b','#6e4833','#7b533c']))
import pathlib,pierres,marbres,toits_sols as TS,papier_peint,cobble_roche as CR
from PIL import Image
# dessins en gris, en rapport de clarte (1 = moyenne) : le jeu pose la teinte
G={n:np.asarray(Image.open(pathlib.Path(__file__).parent/f'sources/{n}.png'),float)/150 for n in('pierre_lisse','pierre_patinee','pierre_usee','pierre_moulure')}   # moyenne exacte des pierres 0.1.0 et 0.2.0
_p=pierres.toutes()
for n in('grand_appareil','moellons_assises','moellons','tout_venant'): f=_p['pierre_'+n]/255/pierres.BASE;G['pierre_'+n]=1+(f-1)*1.35
G['pierre_moulure']=1+(G['pierre_moulure']-G['pierre_moulure'].mean())*1.7
G['pierre_unie']=_p['pierre_unie']/255/pierres.BASE
G['pierre_cobble']=CR.rapport(CR.cobble());G['pierre_roche']=CR.rapport(CR.roche())
for n,e in(('ardoise_droite',False),('ardoise_ecaille',True)): G[n]=TS.ardoise(e)/255/TS.BASE
import interieur as IN
G['enduit']=IN.enduit();G['enduit_filets']=IN.enduit_filets(G['enduit']);save('dorure',IN.dorure());save('bronze',IN.bronze())
save('cuivre_poli',IN.cuivre(3600,['#7d4129','#935036','#a86043','#ba7152','#c98463','#d89a78']))
save('cuivre_bruni',IN.cuivre(3700,['#40261b','#4f3022','#5f3b2a','#6f4733','#80543d','#926249'],1,'#241711'))
save('cuivre_rose',IN.cuivre(3800,['#8a5747','#9c6655','#ae7664','#be8774','#cd9986','#dbac9a']))
save('laiton',IN.cuivre(3900,['#73591f','#886b2b','#9d7e39','#b0914a','#c2a45d','#d3b874']))
save('laiton_vieilli',IN.cuivre(4000,['#4a3c1c','#5a4a25','#6a582f','#7b673a','#8c7646','#9d8754'],1,'#2e2515'))
save('filet_noir',G['pierre_moulure']*hx('#25231f'));save('peint_canard',G['enduit']*hx('#2f5a5c'));save('moulure_claire',G['pierre_moulure']*hx('#cbbd9f'))
def _velours():
    """velours ras : poil couche par plaques, tissage a peine visible ; gris, teinte par le jeu"""
    r=np.random.default_rng(31);y,x=np.mgrid[:128,:128];from cv2 import GaussianBlur as f
    def b(s,a): g=f(np.tile(r.normal(0,1,(128,128)),(3,3)),(0,0),s)[128:256,128:256];return a*g/g.std()
    k=.80+b(9,.035)+b(3,.022)+b(.7,.012)+.014*np.where((x+y)%2,1,-1);return np.repeat(np.clip(k,0,1)[...,None],3,2)
def _bois_peint():
    """planches peintes : fil du bois sous la peinture, joints, peinture usee aux aretes"""
    r=np.random.default_rng(32);n=256;y,x=np.mgrid[:n,:n];from cv2 import GaussianBlur as f
    def b(sx,sy,a): g=f(np.tile(r.normal(0,1,(n,n)),(3,3)),(0,0),sigmaX=sx,sigmaY=sy)[n:2*n,n:2*n];return a*g/g.std()
    p=x//16;t=r.normal(0,.022,n//16)[p];k=.80+t+b(.7,9,.028)+b(2.5,30,.018)+b(5,5,.012);u=x%16;k=np.where(u==0,k-.24,np.where(u==1,k+.07,np.where(u==15,k-.07,k)))
    j=(y+p*7*16)%128;k=np.where(j==0,k-.20,np.where(j==1,k+.05,k));return np.repeat(np.clip(k,0,1)[...,None],3,2)
G['velours']=_velours();G['bois_peint']=_bois_peint()
def niveau(noms,c):
    """clarte a laquelle dessiner la texture : assez basse pour garder les reflets, assez haute pour la teinte demandee"""
    haut=max(np.percentile(G[n].max(2),99.5) for n in noms);b=min(.97,round(1/haut,2));L=[b]+[x for x in(.86,.97) if x>b+.05]
    return next((x for x in L if x*255>=max(c)-1),L[-1])
def dessiner(n,b):
    t=f'{n}_n{round(b*100)}'
    if t not in T: save(t,G[n]*b*255)
    return t
for i in range(13): save(f'brique_{i+1}',TS.brique_ancienne(i))
for n,im in marbres.tous().items(): save(n,im)
save('languedoc',TS.languedoc());save('pourpre',TS.pourpre())

# bois des boiseries : le brun est celui des meubles (rampe « bois » de teintes.json), pour qu'une piece n'ait qu'un seul bois
# le grain est celui du parquet : murs, colonnes et sol parlent la meme langue. Cinq tons autour d'un ton moyen
VEINE={'brun_cire':['#472c1e','#543524','#613e2b','#6e4833','#7b533c'],'noyer_dore':['#5b3b28','#6b4731','#7b543a','#8b6246','#9b7053']}
def cl(cs,k): return ['#%02x%02x%02x'%tuple(int(min(255,q)) for q in hx(c)*k) for c in cs]
BOIS={'brun_cire':['#3a2419','#452c1f','#513526','#5d3e2d','#694836','#76533f'],'noyer_dore':['#4a2f1f','#593a28','#694631','#79533b','#896045','#996e51']}
def _lames():
    """ecarts de ton (-1 0 1) de chaque lame du parquet, sans ses joints"""
    P=np.array([hx(c) for c in('#3a2318','#472c1e','#543524','#613e2b','#6e4833','#7b533c')]);a=((T['parquet'][:,:,None].astype(float)-P)**2).sum(-1).argmin(-1);L=[]
    for c in range(0,a.shape[1],8):
        b=a[:,c+1:c+8];y=np.where((b==0).all(1))[0];s=[-1,*y,a.shape[0]]
        for u,v in zip(s,s[1:]):
            if v-u>41: z=b[u+1:v];L.append(np.clip(z-int(np.median(z)),-1,1))
    return L
def fil_parquet(s):
    """bois des boiseries, fil debout, raccord tous les quatre blocs"""
    r=np.random.default_rng(s);L=_lames();n=128;o=np.zeros((n,n),int)
    for x in range(0,n,7):
        y,d=0,int(r.integers(n))
        while y<n: f=L[r.integers(len(L))][:,::int(r.choice([-1,1]))];h=min(len(f),n-y);o[(np.arange(y,y+h)+d)%n,x:x+7]=f[:h,:min(7,n-x)];y+=h
    return np.tile(o,(2,2))+2
def lames_larges(s,larg,c):
    """bloc de planches : le bois des panneaux, coupe en lames ; un joint sombre, un ton d'ecart au plus d'une lame a l'autre"""
    r=np.random.default_rng(s);o=fil_parquet(s)[:128,:128];j=c[0]*.78;a=np.zeros((128,128,3))
    for i in range(128//larg):
        z=slice(i*larg,(i+1)*larg);y0=int(r.integers(16,112));d=r.permutation([0,1,-1])[:2] if i%3==0 else r.permutation([0,0,1,-1])[:2]
        k=np.concatenate([o[:y0,z]+d[0],o[y0:,z]+d[1]]);b=c[np.clip(k,0,4)].astype(float);b[y0]=j;b[0]=j;b[:,0]=j;b[1:,1]=np.maximum(b[1:,1],c[2]);a[:,z]=np.roll(b,int(r.integers(128)),0)
    return np.tile(a,(2,2,1))
def fil(s,douceur=1.0):
    w=(fbm(s+30,3,2,2)-.5)*5
    a=warp(fbm(s,24,1,2),w,0);m=warp(fbm(s+50,64,3,2),w,0);f=warp(noise(s+20,128,5),w,0)
    return .5+((a-.5)*.45+(m-.5)*.62+(f-.5)*.42)*douceur
def planches(s,larg):
    v=fil(s);rr=np.random.default_rng(s)
    for i in range(N//larg):
        o=int(rr.integers(0,N));c=[0,int(rr.integers(100,156))]
        for j in range(2):
            yy=(o+np.arange(c[j],c[1] if j==0 else N))%N;bl=np.ix_(yy,range(i*larg,(i+1)*larg))
            v[bl]=np.roll(v,int(rr.integers(0,N)),0)[bl]+rr.normal(0,.085);v[yy[0],i*larg:(i+1)*larg]=.0
    v[:,::larg]=.0;return v
for n,cs in BOIS.items():
    save(f'bois_{n}_cadre',np.array([hx(c) for c in VEINE[n]])[fil_parquet(830)]);T[f'bois_{n}_cadre_h']=T[f'bois_{n}_cadre'].transpose(1,0,2)
    save(f'bois_{n}',lames_larges(805,16,np.array([hx(c) for c in VEINE[n]])))
    save(f'bois_{n}_champ',np.array([hx(c) for c in VEINE[n]])[fil_parquet(840)])
for n,im in papier_peint.tous().items(): save(n,im)
from PIL import Image as _I
for f in sorted((pathlib.Path(__file__).resolve().parent/'ciels').glob('*.png')): save(f.stem,np.array(_I.open(f).convert('RGB')).astype(float))        # voir toiles/ciels2.py
# pixels par bloc quand ce n'est pas 32
FINESSE={}
BLEU=['#22314a','#273853','#2d3f5c','#334766','#3b5071']
save('menuiserie_bleue',ramp(np.clip(TS.peint(1200),0,.999),BLEU))
save('menuiserie_bleue_cadre',ramp(np.clip(TS.peint(1230,.6),0,.999),BLEU));T['menuiserie_bleue_cadre_h']=T['menuiserie_bleue_cadre'].transpose(1,0,2)
save('menuiserie_bleue_champ',ramp(np.clip(TS.peint(1240,.6)+.03,0,.999),cl(BLEU,1.08)))
# bois tourne, pour les colonnes et les arches : exactement le bois des panneaux, sinon il ressort ; dorure eteinte
for n in('bois_brun_cire','bois_noyer_dore','menuiserie_bleue'):
    for a,b,k in(('cadre','tourne',1.04),('champ','tourne_clair',1.)): q=T[f'{n}_{a}'].astype(float);m=q.reshape(-1,3).mean(0);save(f'{n}_{b}',m*k+(q-m)*.42 if 'bleue' in n else q)
q=T['dorure'].astype(float);save('dorure_patinee',(q*.80+q.mean(2,keepdims=True)*.20)*np.array([.86,.78,.70]))
# --- a partir d'ici, motifs plus petits (4 x 4 blocs)
N=128
fbm_=fbm
def fbm(s,fx,fy,o=4): return fbm_(s,fx,fy,o,128)
for n,cs in BOIS.items():
    save(f'bois_{n}_creux',ramp(np.clip(.4+(fbm(870,32,3,2)-.5)*.6,0,.999),cl(cs,.62)))
    ar=ramp(np.clip(.55+(fbm(890,40,3,2)-.5)*.7,0,.999),cl(cs,1.30));save(f'bois_{n}_arete',ar);T[f'bois_{n}_arete_h']=T[f'bois_{n}_arete'].transpose(1,0,2)
save('menuiserie_bleue_creux',ramp(np.clip(.45+(fbm(1270,24,4,2)-.5)*.5,0,.999),cl(BLEU,.66)))
ar=ramp(np.clip(.5+(fbm(1290,30,4,2)-.5)*.5,0,.999),cl(BLEU,1.25));save('menuiserie_bleue_arete',ar);T['menuiserie_bleue_arete_h']=T['menuiserie_bleue_arete'].transpose(1,0,2)
save('frise_or',ramp(np.clip(.5+(fbm(630,20,20,3)-.5)*1.2,0,.999),['#80652f','#947840','#a88b4c','#b89b5a']))
save('verre',ramp(np.clip(.5+(fbm(410,8,8,3)-.5)*.8,0,.99),['#b9cbc4','#c6d5cd','#d3dfd6']))
# --- vitres anciennes : verre ondule, uni, a losanges ou a petits carreaux sertis de plomb. 64 pixels = 2 blocs
ALPHA={};VITRES={'ambre':'#dda53f','canard':'#4f8f88','nuit':'#4a6a94','bouteille':'#6d8c52','prune':'#87608a','laiteux':'#d8d6c6'}
import bruit
yy,xx=np.mgrid[:64,:64]
onde=bruit.fbm(1700,4,6,3,64) if 'fbm' in dir(bruit) else np.zeros((64,64))+.5
plomb={'':np.zeros((64,64),bool),'_losanges':((xx+yy)%16==0)|((xx-yy)%16==0),'_carreaux':(xx%16==0)|(yy%16==0)}
for n,c in VITRES.items():
    for k,m in plomb.items():
        jet=np.random.default_rng(7).normal(0,.05,(4,4)).repeat(16,0).repeat(16,1) if k=='_carreaux' else 0
        v=np.clip(1+(onde-.5)*.35+jet,.6,1.25)[...,None]*np.array([int(c[i:i+2],16) for i in(1,3,5)])
        v=np.where(m[...,None],np.array([42,40,40])+(onde[...,None]-.5)*20,v)
        T[f'verre_{n}{k}']=np.clip(v,0,255).astype('uint8');ALPHA[f'verre_{n}{k}']=np.where(m,255,208+(onde-.5)*50).clip(0,255).astype('uint8')

