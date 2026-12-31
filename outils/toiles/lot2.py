"""Toiles du lot 2 (0.13) : meme format que faire.py, ecrit dans toiles2.txt. Usage : python3 lot2.py partie... (sans rien : tout)
  en plus : z piece largeur_max hauteur_max | e cadre epaisseur | r arche largeur rangees | q sol periode_x periode_z | p corniche bandes | d corniche bas haut saillie
  mode p : vert = numero de couleur, rouge = clarte x 100 ; c <nom> <couleurs> donne une palette"""
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).parent));ICI=pathlib.Path(__file__).resolve().parent
R=ICI.parents[1]/'src/main/resources';S=R/'assets/ateliers1896/toiles';T=[];TMP=pathlib.Path('/tmp/lot2');TMP.mkdir(exist_ok=True)
import numpy as np
from math import *
from PIL import Image
A3=[np.array(c,float) for c in((100,0,0),(0,100,0),(0,0,100))]
def neutres(tex):
    y,x=np.mgrid[:256,:256]
    for i,c in enumerate(A3):
        for pre in('u','b_u'): tex(f'{pre}{i}',np.ones((256,256,3))*c)
        tex(f'b_v{i}',np.ones((256,256,3))*c*np.where(x%2==0,1,.5)[...,None])
from tons import RT,accorde
def kp(im): im=np.asarray(im,float)[...,:3];return im.max(-1)/100,im.argmax(-1)
def couche(f):
    """f(materiaux) -> image ; renvoie clarte, partie, +16 ou le fil est couche"""
    k,p=kp(f(('b_u0','b_u1','b_u2')));k2,_=kp(f(('b_v0','b_v1','b_v2')));y,x=np.mgrid[:k.shape[0],:k.shape[1]];r=np.where(k>0,k2/np.maximum(k,1e-6),1);dem=r<.75
    # la ou x et y n'ont pas la meme parite, on sait dans quel sens va le fil ; ailleurs on copie le voisin
    su=(x+y)%2==1;h=su&(dem==(y%2==1));h2=h|np.roll(h,1,1)&~su;return k,p+16*h2
def bande(k,p,al,c=False,v=None):
    a=np.zeros(k.shape+(4,),'uint8');a[...,0]=np.clip(np.round(k*100),0,255);a[...,1]=p;a[...,3]=np.where(al,255,0);a[~al]=0;return a
def couleur(v,al): a=np.zeros(al.shape+(4,),'uint8');a[...,:3]=np.clip(v,0,255);a[...,3]=np.where(al,255,0);a[~al]=0;return a
class Planche:
    def __init__(s,nom,mode='k 0'): s.nom,s.mode,s.d,s.l=nom,mode,{},[]
    def range(s,a,nom=None):
        N=[]
        for y in range(0,a.shape[0],32):
            for x in range(0,a.shape[1],32):
                c=a[y:y+32,x:x+32]
                if not c[...,3].any(): N.append(-1);continue
                b=c.tobytes()
                if b not in s.d: s.d[b]=len(s.l);s.l.append(c.copy())
                N.append(s.d[b])
        if nom: T.append(f"n {nom} {s.nom} "+','.join(map(str,N)))
        return N
    def fin(s,alias=()):
        n=len(s.l);h=max(1,ceil(n/16));g=np.zeros((h*32,512,4),'uint8')
        for i,c in enumerate(s.l): g[i//16*32:i//16*32+32,i%16*32:i%16*32+32]=c
        Image.fromarray(g).save(S/f'{s.nom}.png');T.append(f't {s.nom} 16 {h} {s.mode}')
        for a,m in alias: T.append(f't {a} 16 {h} {m} {s.nom}')
        print(s.nom,n,'carreaux',flush=True)
def direct(nom,a,mode='k 0'): Image.fromarray(a).save(S/f'{nom}.png');T.append(f't {nom} {a.shape[1]//32} {a.shape[0]//32} {mode}')
def periode(a):
    H,W=a.shape[0]//32,a.shape[1]//32
    f=lambda b,n:next((p for p in range(1,13) if (np.abs(b[p*32:].astype(int)-b[:-p*32]).max(-1)>6).mean()<.012),n);return f(a.transpose(1,0,2),W),f(a,H)
# ------------------------------------------------ sols
def sols():
    import so;from scipy.ndimage import distance_transform_cdt as cdt
    bon=[m for m in range(256) if all(not m>>(4+d)&1 or (m>>d&1 and m>>((d+1)%4)&1) for d in range(4))]
    V=[(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]
    def grille(m):
        G=np.zeros((3,3),bool);G[1,1]=True
        for d in range(8): G[1+V[d][1],1+V[d][0]]=m>>d&1
        return G
    moy=so.T_('parquet').mean((0,1))
    for st,px,pz in(('batons',4,4),('versailles',4,4),('panneaux',3,3),('planches',4,8)):
        P=Planche('sol_'+st,'k 1');N=[]
        for m in bon:
            G=grille(m)
            for z in range(pz):
                for x in range(px):
                    im=so.sol(st,G,x*32+96*8-32,z*32+128*6-32) if px!=3 else so.sol(st,G,x*32+96*4-32,z*32+96*4-32);o,_=so.bordure(im,G,'bois');e=o[32:64,32:64];ch=np.abs(e-im[32:64,32:64]).max(-1)>.5;l=e.mean(-1)/moy.mean();or_=(e[...,1]/np.maximum(e[...,0],1)>.80);p=np.where(or_,2,np.where(ch,1,0));l=np.where(p==2,e.mean(-1)/158.,np.where(p==1,l/.72,l));N+=P.range(bande(l,p,np.ones((32,32),bool)))
        T.append(f"n sol_{st} sol_{st} "+','.join(map(str,N)));T.append(f'q sol_{st} {px} {pz}');P.fin()
    # carrelage a cabochons : quatre par bloc
    P=Planche('sol_carrelage');N=[];rg=np.random.default_rng(3);va=rg.integers(-4,5,(8,8));vc=rg.integers(-3,4,(8,8))
    for m in bon:
        G=grille(m);O=np.kron(G,np.ones((32,32),bool));d=cdt(np.pad(O,1),'chessboard')[1:-1,1:-1]-1
        for z in range(4):
            for x in range(4):
                yy,xx=np.mgrid[:96,:96];X_,Y_=xx+x*32-32+128,yy+z*32-32+128;a,b=X_%16-7.5,Y_%16-7.5;ca=(8-np.abs(a))+(8-np.abs(b))<4.6;ci,cj=(X_+8)//16,(Y_+8)//16;id_=np.where(ca,1000+ci%8*8+cj%8,X_//16%8*8+Y_//16%8)
                k=np.where(ca,1+.03*vc[cj%8,ci%8],1+.018*va[Y_//16%8,X_//16%8]);p=np.where(ca,1+(ci+cj)%2,0);L=(id_!=np.roll(id_,1,0))|(id_!=np.roll(id_,1,1));h=~L&(np.roll(L,1,0)|np.roll(L,1,1));bs=~L&(np.roll(L,-1,0)|np.roll(L,-1,1));k=np.where(h,k*1.10,np.where(bs,k*.88,k));k=np.where(L,.42,k);p=np.where(L,0,p)
                B=d<10;k=np.where(B,np.select([d==0,d<3,d==3,d<7,d==7,d<9],[.8,1.,.5,1.04,.5,1.],.5),k);p=np.where(B,np.where((d<3)|(d>=8)&(d<9),1,0),p);N+=P.range(bande(k,p,np.ones(k.shape,bool))[32:64,32:64])
    T.append("n sol_carrelage sol_carrelage "+','.join(map(str,N)));T.append('q sol_carrelage 4 4');P.fin()
# ------------------------------------------------ plafonds
def plafonds():
    import pf;neutres(pf.tex)
    for st in('grands','petits','solives','voliges','losanges','octogones','etoiles8','hexagones','chevrons','peints'):
        k,p=couche(lambda m:pf.plafond(st,24,24,m)[0]);a=bande(accorde(k,.75),p,np.ones(k.shape,bool));px,pz=periode(a);P=Planche('plafond_'+st);P.range(a[:pz*32,:px*32],'plafond_'+st);T.append(f'q plafond_{st} {px} {pz}');P.fin();print(px,pz)
# ------------------------------------------------ corniches
def corniches():
    import co2
    for n,(nom,B) in zip('moulure denticules modillons oves feuilles panneaux cannelee gothique'.split(),co2.C2.items()):
        if n=='denticules': continue
        k=np.ones((32,32));p=np.full((32,32),16);mv=None
        for a,b,s,mo in B:
            q,r=co2.motif(mo,b-a);k[32-b:32-a]=q;p[32-b:32-a]=np.minimum(r,2)+16
            if mo not in('uni','tore','gorge') and (mv is None or b-a>mv[1]-mv[0]): mv=(a,b,s)
        direct('corniche_'+n,bande(k,p,np.ones((32,32),bool)));T.append(f'p corniche_{n} '+' '.join(f'{a},{b},{s}' for a,b,s,_ in B))
        if mv: T.append(f'd corniche_{n} {mv[0]-1} {mv[1]+1} {mv[2]+2.5}')
# ------------------------------------------------ arches
AR=dict(surbaisse=('surbaisse','claveaux','plein'),anse=('anse','moulure','plein'),ogive=('ogive','dents','rond'),accolade=('accolade','moulure','rond'),trilobe=('trilobe','perles','plein'),polylobe=('polylobe','moulure','rond'),fer=('fer','claveaux','plein'),tudor=('tudor','moulure','rond'),epaule=('epaule','moulure','plein'),cintreajoure=('cintre','perles','ajoure'),ogiveajoure=('ogive','moulure','ajoure'))
def arches():
    import ar,cv2,warnings;warnings.simplefilter('ignore');neutres(ar.tex);RA={'cintre':1.,'surbaisse':.36,'anse':.55,'ogive':1.45,'accolade':1.25,'trilobe':1.12,'polylobe':1.0,'fer':1.55,'tudor':.55,'epaule':.40}
    for nom,(f,de,ec) in AR.items():
        P=Planche('arche_'+nom)
        for w in range(2,17):
            b={'claveaux':12,'moulure':9,'perles':10,'dents':11}[de]+(2 if w>5 else 0);b=8 if w<3 else b;a=w*16-b;rg=max(1,ceil((a*RA[f]+b+10)/32));h=rg+1
            im,M,_=ar.arche(f,w,h,de,ec,('u0','u1','u2'));k,p=kp(im);n=f'arche_{nom}_{w}';H,W=k.shape;P.range(bande(k,p,M),n);T.append(f'r {n} {rg}')
            O=~M;Z=4;big=np.repeat(np.repeat(np.pad(O,((0,0),(1,1))).astype('uint8'),Z,0),Z,1);cs,_=cv2.findContours(big,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);sg={}
            for c in cs:
                if len(c)<12*Z: continue
                q=cv2.approxPolyDP(c,Z*.95,True)[:,0].astype(float);q=(q+.5)/Z-[1,0];q[:,1]=H-q[:,1]
                for (x0,y0),(x1,y1) in zip(q,np.roll(q,-1,0)):
                    if (y0<.6 and y1<.6) or hypot(x1-x0,y1-y0)<.3: continue
                    mx,my=(x0+x1)/2,(y0+y1)/2;l=hypot(x1-x0,y1-y0);nx,ny=-(y1-y0)/l,(x1-x0)/l;g=lambda s:O[int(np.clip(H-(my+ny*s),0,H-1)),int(np.clip(mx+nx*s,0,W-1))]
                    if not g(1.6): x0,y0,x1,y1=x1,y1,x0,y0
                    for i in range(int(max(0,min(x0,x1)//32)),int(min(w-1,max(x0,x1)//32))+1):
                        for j in range(int(max(0,min(y0,y1)//32)),int(min(h-1,max(y0,y1)//32))+1):
                            X0,Y0=i*32,j*32;t0,t1=0.,1.
                            for d,o,lo in((x1-x0,x0,X0),(y1-y0,y0,Y0)):
                                for s,c_ in((-d,o-lo),(d,lo+32-o)):
                                    if abs(s)<1e-9:
                                        if c_<0:t0=2
                                    elif s<0:t0=max(t0,c_/s)
                                    else:t1=min(t1,c_/s)
                            if t1-t0>1e-4: sg.setdefault((h-1-j)*w+i,set()).add(','.join(f'{v:.2f}' for v in(x0+(x1-x0)*t0-X0,y0+(y1-y0)*t0-Y0,x0+(x1-x0)*t1-X0,y0+(y1-y0)*t1-Y0)))
            for t,l in sg.items(): T.append(f's {n} {t} '+' '.join(sorted(l)))
            for t in range(w*h):
                y,x=t//w*32,t%w*32;c=M[y:y+32,x:x+32];su=.5 if any(c[4*r:4*r+4,4*q_:4*q_+4].mean()>.5 for r in range(8) for q_ in range(8)) else 0;T.append(f'b {n} {t} '+f"{int(''.join('1' if c[4*r:4*r+4,4*q_:4*q_+4].mean()>su else '0' for r in range(8) for q_ in range(8)),2):x}")
        P.fin()
# ------------------------------------------------ cadres et miroirs
def cadres():
    """meme dessin que le cadre d'origine, trace deux fois trop grand puis reduit de moitie : la moulure est deux fois plus fine"""
    import ca;neutres(ca.tex);U=('u0','u1','u2');ab=ca.abscisse;NV=np.array([.40,.54,.68,.82,.95,1.08,1.24,1.42])
    ca.abscisse=lambda t,W,H:ab(t,W,H) if t=='ovale' else ab(t,W,H)+(H-W)%8/2+800
    def fin(t,w,h,st,cont=None):
        """w, h : taille hors tout, en blocs. Renvoie clarte, partie, moulure, contenu, vide"""
        e=ca.EP_[st];im,F,v,I=ca.cadre(t,2*w-2*e/32,2*h-2*e/32,st,U,cont);k,p=kp(im);H,W=k.shape;c=lambda a:a.reshape(H//2,2,W//2,2);n=c(F*1.).sum((1,3));G=n>=2
        q=np.stack([c((p==i)&F).sum((1,3)) for i in range(3)]).argmax(0);k=c(np.where(F,k,0)).sum((1,3))/np.maximum(n,1);k=1+(k-1)*1.25;k=NV[np.abs(k[...,None]-NV).argmin(-1)]
        J=c(I*1.).sum((1,3))>=1;return k,q,G,c(np.asarray(v,float).max(-1)).mean((1,3))*0 if not cont else np.stack([c(np.asarray(v,float)[...,i])[:,0,:,0] for i in range(3)],-1),J
    ca_=lambda e,g,f:{(0,0,e,e):(0,0),(0,g,e,e):(0,f),(g,0,e,e):(f,0),(g,g,e,e):(f,f),(0,e,e,32):(0,32),(g,e,e,32):(f,32),(e,0,32,e):(0,64),(e,g,32,e):(0,64+f)}
    for st in('perles','simple','laurier','torsade','rinceaux'):
        e=ca.EP_[st]//2;k,p,F,_,_=fin('droit',1+e/16,1+e/16,st);f=32-e;A=np.ones((32,96));Q=np.zeros((32,96),int);M=np.zeros((32,96),bool)
        for (y,x,h,w),(v,u) in ca_(e,e+32,f).items(): A[v:v+h,u:u+w]=k[y:y+h,x:x+w];Q[v:v+h,u:u+w]=p[y:y+h,x:x+w];M[v:v+h,u:u+w]=F[y:y+h,x:x+w]
        a=bande(A,Q,M)
        if st=='perles': Image.fromarray(a).save(S/'cadre_perles.png')           # sa ligne « t » est dans toiles.txt
        else: direct('cadre_'+st,a)
        T.append(f'e cadre_{st} {e}')
    TA=6
    for n,t,st,gl in(('cadre_ovale','ovale','perles',1),('cadre_ovale_rinceaux','ovale','rinceaux',0),('cadre_cintre','cintre','laurier',1),('cadre_droit','droit','rinceaux',1)):
        P=Planche(n);V=Planche(n+'_glace','c 0') if gl else None
        for w in range(1,TA+1):
            for h in range(1,TA+1):
                k,p,F,v,I=fin(t,w,h,st if min(w,h)>1 else 'perles','miroir' if gl else None);P.range(bande(k,p,F),f'{n}_{w}_{h}')
                if gl: V.range(couleur(v,I),f'{n}_glace_{w}_{h}')
        T.append(f'z {n} {TA} {TA}');P.fin();V and V.fin()
    ca.abscisse=ab
# ------------------------------------------------ bibliotheque
def biblio():
    import bi;P=Planche('biblio')
    for w in range(1,9):
        for h in range(2,9):
            for x in(0,1):
                k,p,pl,hz,scr,bd=bi.meuble(w,h,{(i,j):'X' for i in range(w) for j in range(1,h)} if x else {});P.range(bande(k,np.minimum(p,2)+16*hz,pl),f"biblio{'_x' if x else ''}_{w}_{h}")
    T.append('z biblio 8 8');P.fin()
    for q in('mele','cuir'):
        L,A=bi.rayons(q,graine=7);P=Planche('livres_'+q,'c 0');P.range(couleur(L,A),'livres_'+q);P.fin()
    r,a=bi.rouleaux(32,32);direct('rouleaux',couleur(r,np.ones((32,32),bool)),'c 0')
def cheminees():
    import ch;P=Planche('cheminee')
    for n in range(1,6):
        k,p=ch.dessine(n);h,w=k.shape;y,x=np.mgrid[:h,:w];hz=(p==0)&((y>=84)|((x>=32)&(x<w-32))|(y<4)|((y>31)&(y<37)));P.range(bande(accorde(k),p+16*hz,np.ones(k.shape,bool)),f'cheminee_{n+2}')
    # cannelures sans fin, pour un jambage de plusieurs blocs
    k,p=ch.dessine(1);r=k[96-46,:32];q=np.repeat(r[None],32,0);P.range(bande(accorde(q),np.zeros((32,32),int),np.ones((32,32),bool)),'cheminee_milieu');P.fin()
def rideaux():
    import ri;ri.TI['u']=tuple(A3)
    G=[('portiere',lambda w,h:ri.portiere(w,h,'u') if w>1 else ri.droit(w,h,'u','chevrons'),8,9),('droit',lambda w,h:ri.droit(w,h,'u','damas'),8,9),('feston',lambda w,h:ri.feston(w,'u'),8,1)]
    for n,f,W,H in G:
        P=Planche('rideau_'+n,'k 1')
        for w in range(1,W+1):
            for h in range(1,H+1):
                L=f(w,h)
                for i in range(2 if n=='portiere' else 1):
                    if i<len(L): im,al,_=L[i];al=al.copy()
                    else: im,al=np.zeros((h*32,w*32,3)),np.zeros((h*32,w*32),bool)
                    if im.shape[0]%32: im=np.pad(im,((0,16),(0,0),(0,0)));al=np.pad(al,((0,16),(0,0)))
                    k,p=kp(im);P.range(bande(np.minimum(k,1.5),p,al),f"rideau_{n}{'_doublure' if i else ''}_{w}_{h}")
        T.append(f'z rideau_{n} {W} {H}');P.fin()
# ------------------------------------------------ colonnes et balustrades : dessins repris de outils/rendu/co.py
def adoucir(k):
    """cannelure : le creux s'arrondit au lieu d'etre une bande noire"""
    o=k.copy();s=k<.7;W=k.shape[1]
    for x in range(W):
        a=~s[:,x-1] if x else s[:,x]&False;b=~s[:,x+1] if x<W-1 else s[:,x]&False;o[:,x]=np.where(s[:,x],np.where(a,.70,np.where(b,.92,.78)),k[:,x])
    return o
def moulures():
    """fronts des socles, tailloirs et corniches de meuble : rangees de tons, fil couche. Lu par Lot2.MOULURES"""
    L=[(7,6,5,5,5,5,5,5,4,2),(7,6,5,4,2),(7,6,4,2),(5,4,2),(6,6,5,5,4,4,3),(6,4,2)];Q=[0,0,2,2,0,0]
    k=np.concatenate([[RT[t] for t in l] for l in L])[:,None]*np.ones((1,32));p=np.concatenate([[q]*len(l) for l,q in zip(L,Q)])[:,None]*np.ones((1,32),int);direct('moulures',bande(k,p+16,np.ones((32,32),bool)))
def tournes():
    import ch;ref=ch.TX if hasattr(ch,'TX') else {};sys.path.insert(0,str(ICI.parent));import peintre
    E=dict(np=np,n=32,TX={'t_p':np.ones((256,256,3))*A3[0],'t_d':np.ones((256,256,3))*A3[1],'ore':np.ones((256,256,3))*A3[2]},nom=lambda a:np.clip(a,0,255),bzz=peintre.bez,C=[0],P=lambda *a:a);exec('from math import *',E)
    def morceau(f,noms):
        s=(ICI.parent/'rendu'/f).read_text()
        for x in noms:
            m=re.search(rf'^(def {x}\b.*?|class {x}\b.*?|{x}=.*?)(?=^\S)',s,re.S|re.M);exec(m[1],E)
    morceau('pl.py',['Pan']);morceau('eq.py',['BAL','cannel']);morceau('co.py',['ombre','base_','fut','feuillage','volute','panneauT','PR','balu','plein_','tete_'])
    for g in('cannele','faisceau','torse'):
        k,p=kp(E['fut']('t_p',g));k=1+(k-1)*.72;k=adoucir(k) if g=='cannele' else k;direct('fut_'+g,bande(k,p,np.ones((32,32),bool)))
        if g!='torse': # le meme dessin sur toute la largeur, pour les grosses colonnes
            m=([1.,.64,.64,.64,1.14] if g=='cannele' else [1.19,1.19,1.01,1.01,.78,.54]);n=len(m);r=np.array([m[(x-16+n//2)%n] for x in range(32)]);r=adoucir(r[None])[0] if g=='cannele' else r;direct('fut_gros_'+g,bande(np.repeat(r[None],32,0),np.zeros((32,32),int),np.ones((32,32),bool)))
    for g in('godrons','entrelacs','palmes'): k,p=kp(E['feuillage']('t_d',21,g));direct('corbeille_'+g,bande(accorde(k,.75),p,np.ones((32,32),bool)))
    k,p=kp(E['feuillage']('t_d',9,'palmes'));direct('corbeille_cloches',bande(accorde(k,.75),p,np.ones((32,32),bool)));k,p=kp(E['panneauT']('t_p'));direct('panneau_socle',bande(accorde(k),p,np.ones((32,32),bool)))
    im,m=E['volute']('t_d');k,p=kp(im);direct('volute',bande(accorde(k,.75),p,m));moulures()
    for g in('Poire','Double poire','Toupie','Quille','Torsadée','Arcades','Fer forgé','Entrelacs'):
        q=g.lower().replace(' ','_').replace('é','e');im,m=(E['plein_'](g,'t_d') if g in('Arcades','Fer forgé','Entrelacs') else E['balu'](g,'t_d'))
        if im.shape[1]<32: im=np.pad(im,((0,0),(8,8),(0,0)));m=np.pad(m,((0,0),(8,8)))
        k,p=kp(im);direct('balustre_'+q,bande(k,p,m))
    for g,q in(('Boule ciselée','boule'),('Fleuron','fleuron'),('Vase couvert','vase')): im,m=E['tete_'](g,'t_d');k,p=kp(im);direct('tete_'+q,bande(k,p,m))
    y,x=np.mgrid[:32,:32];X_,Y_=x+.5-16,32-(y+.5);e=np.minimum(16-np.abs(X_),np.minimum(Y_,29-Y_));k=np.where(e<5,1.,np.where(e<6.2,.45,np.where(e<7.4,1.22,1.)));p=np.where(e>=6.2,1,0);o=Y_>29;k=np.where(o,np.where(Y_>31,.7,1.),k);p=np.where(o,2,p);direct('poteau',bande(k,p,np.ones((32,32),bool)))
    u=(x%4)-1.5;gk=np.where(np.abs(u)>1.35,.68,np.where(u<-.3,1.10,np.where(u<.7,1.,.88)));direct('godrons',bande(gk,np.ones((32,32),int),np.ones((32,32),bool)))
# ------------------------------------------------ tapis
def tapis():
    sys.path.insert(0,str(ICI.parent/'rendu'));import tc,tb,cv2
    C0='Bordeaux et noir';c=tb.hx(tb.COUL[C0]);k8=tb.K;n=32*k8
    def pal(c): P=np.array(c,float);CH,CP,NO,BO,CR,OR,BR,RO,RS=range(9);return np.concatenate([P,[(P[CR]+P[OR])/2,(P[OR]+P[BR])/2,(P[CH]*1.35),(P[CH]+P[RO])/2,(P[BO]+P[BR])/2]])
    P0=pal(c);R=np.random.default_rng(3);NO_=R.normal(0,.055,(256,256));AB=np.repeat(R.normal(0,.03,64),4)[:,None]
    def index(A):
        """image fine -> numero de couleur et clarte, un pixel par noeud"""
        h,w=A.shape[0]//k8,A.shape[1]//k8;r=cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA).astype(float);f=cv2.GaussianBlur(r,(0,0),.9,borderType=cv2.BORDER_REPLICATE);r=r+(r-f)*.55;d=((r[:,:,None]-P0[None,None])**2*np.array([.8,1.2,.7])).sum(-1);y,x=np.mgrid[:h,:w];kk=1+NO_[y%192,x%192]+.03*np.where((x+y)%2,1,-1)+AB[y%192,0];return bande(kk,d.argmin(-1),np.ones((h,w),bool))
    P=Planche('tapis','p0 0');tu=tc.champ_tuile(c,3,4)
    for px in(0,1):
        for py in(0,1):
            F=tc.champ_libre(tu,192+32,192+32,-px*16-16,-py*16-16);P.range(index(F)[16:-16,16:-16],f'tapis_champ_{px}_{py}')     # le bord droit et le bas ferment la boucle
    b,a=tb.bandeau(c);yy,xx=np.mgrid[:n,:n];ren=np.where((xx<yy)[...,None],b[yy,xx],b.transpose(1,0,2)[yy,xx]);P.range(np.concatenate([index(q) for q in(b,a,ren)],1),'tapis_bord')
    def decoupe(f,Wq,Hq):
        """dessine un quart sur deux fonds : ce qui ne change pas est opaque"""
        L=[]
        for fond in((255,0,255),(0,255,0)): g=tb.T(Wq+20,Hq+20,c,tb.CH,20,20);g.a[:]=fond;f(g);L.append(g.a[20*k8:,20*k8:].copy())
        s=lambda q:np.concatenate([np.concatenate([q[:,::-1],q],1)[::-1],np.concatenate([q[:,::-1],q],1)],0);return L,s
    for w in range(3,11):
        wi=w-2;ty=[('carre',wi),('long',round(wi*1.6)),('couloir',wi*4)]
        for t,hi in ty:
            rx,ry,pas,nb,ex,ey=tc.plan(wi,hi)
            for py in(0,1):
                def f(g):
                    if rx<14: tb.fleur(g,0,0,12.5,8,tb.NO,tb.NO);tb.fleur(g,0,0,11,8,tb.CR,tb.RO)
                    else: tb.medaillon(g,rx,ry,nb==1 and ry*1.8<hi*16 and rx>26)
                mx,my=min(wi/2,ceil((rx*1.35+6)/32-(wi%2)/2)+(wi%2)/2),ceil((ry*2.0+6)/32-py/2)+py/2;mx=max(mx,.5 if wi%2 else 1);my=max(my,.5 if py else 1)
                L,s=decoupe(f,int(mx*32),int(my*32));A,B=[s(q) for q in L];al=np.abs(A.astype(int)-B).max(-1)<12;ch_=np.array(c[tb.CH],'uint8');A2=np.where(al[...,None],A,ch_).astype('uint8');I=index(A2);m=cv2.resize(al.astype('float32'),(I.shape[1],I.shape[0]),interpolation=cv2.INTER_AREA)>.5
                ys=np.where(m.any(1))[0];co=0
                while (I.shape[0]//32-2*co)>2 and not m[:(co+1)*32].any() and not m[-(co+1)*32:].any(): co+=1
                if co: I,m=I[co*32:-co*32],m[co*32:-co*32]
                I[~m]=0;nm=f'tapis_{t}_{wi}_{py}';P.range(I,nm);T.append(f'm {nm} {I.shape[1]//32} {I.shape[0]//32}')
        if wi>=4:
            ex=wi*32*.30;ey=wi*32*.38;W2,H2=ceil(ex/32+.4)*32,ceil(ey/32+.4)*32;L,_=decoupe(lambda g:tb.ecoin(g,W2,H2,ex,ey,tb.CR),W2,H2);A,B=L;al=np.abs(A.astype(int)-B).max(-1)<12;A2=np.where(al[...,None],A,np.array(c[tb.CH],'uint8')).astype('uint8');I=index(A2);m=cv2.resize(al.astype('float32'),(W2,H2),interpolation=cv2.INTER_AREA)>.5;I[~m]=0;P.range(I,f'tapis_coin_{wi}');T.append(f'm tapis_coin_{wi} {W2//32} {H2//32}')
    # tapis ronds, de 1 a 11 blocs : le meme bandeau, le meme champ et le meme medaillon, en cercle
    for D in range(1,12):
        N=D*32;H=N*k8;F=tc.champ_libre(tu,N,N,0,0)[:H,:H].astype('uint8');yy,xx=np.mgrid[:H,:H];X,Y=(xx+.5)/k8-N/2,(yy+.5)/k8-N/2;r=np.hypot(X,Y);an=np.arctan2(Y,X)%(2*pi);e={1:4,2:11,3:19,4:24}.get(D,29);R=N/2-1;rx=min(118,(R-e)*.62)
        def f(g):
            if D==1: tb.fleur(g,0,0,10,8,tb.NO,tb.NO);tb.fleur(g,0,0,8.6,8,tb.CR,tb.RO)
            elif rx<14: tb.fleur(g,0,0,12.5,8,tb.NO,tb.NO);tb.fleur(g,0,0,11,8,tb.CR,tb.RO)
            else: tb.medaillon(g,rx,rx,False)
        W=ceil(N/2);L,s=decoupe(f,W,W);A,B=[s(q)[:H,:H] for q in L];al=np.abs(A.astype(int)-B).max(-1)<12;F[al]=A[al]
        Z=r>R-e;n_=b.shape[0]
        if D==1: F[Z]=c[tb.OR]
        else: rep=max(6,round(2*pi*(R-e/2)/e));F[Z]=b[np.clip((R-r)/e*n_,0,n_-1).astype(int),(an/(2*pi)*rep%1*n_).astype(int)%n_][Z]
        F[(r>R-e-1.1)&(r<=R-e)]=c[tb.OR];F[r>R]=c[tb.CR];I=index(F);y,x=np.mgrid[:N,:N]+.5-N/2;q=np.hypot(x,y);I[(q>R+1)|((q>R)&(np.floor(np.arctan2(y,x)*N/1.5)%2==0))]=0;P.range(I,f'tapis_rond_{D}')
    ids='bordeaux sapin nuit tabac ivoire sarcelle'.split();P.fin([(f'tapis_{i}',f'p{j} 0') for j,i in enumerate(ids)])
    for i,q in zip(ids,tb.COUL.values()): T.append('c '+i+' '+','.join('%02x%02x%02x'%tuple(int(min(255,v)) for v in z) for z in pal(tb.hx(q))))
# ------------------------------------------------ murs d'escalier, panneaux plats, rideau ferme
def rampants():
    import pf;from pf import rel
    y,x=np.mgrid[:32,:32];u=x+.5;v=31.5-y;T1=np.ones((32,32),bool)
    def boite(k,p,z,creux=1,part=None):
        k=rel(k,~z,1.24,.60,.44,.66) if creux else rel(k,z,1.28,.62,.46,.70)
        if part is not None: p[z]=part
        return k
    for n in('panneau','incruste','gothique','lames'):
        P=Planche('rampant_'+n);N=[]
        for v_ in range(4):
            bas,haut=v_&1,v_>>1;k=np.ones((32,32));p=np.zeros((32,32),int);a=9 if bas else 0;b=27 if haut else 32
            if n in('panneau','incruste'):
                R=lambda e:(u>4+e)&(u<28-e)&(v>a+3+e)&(v<b-3-e);k=boite(k,p,R(0),1,0);k=boite(k,p,R(3),1,1);f=R(1.6)&~R(3);p[f]=2;k=np.where(f&(k>.9)&(k<1.1),1.12,k)
                if n=='incruste':
                    cx,cy=16,(a+b)/2;q=np.abs(u-cx)+np.abs(v-cy);z=q<5.6;k=np.where((q<7)&~z,.52,k);k=np.where(z,np.where(v-cy>np.abs(u-cx),1.36,np.where(u-cx<-np.abs(v-cy),1.14,np.where(cy-v>=np.abs(u-cx),.62,.84))),k);p[z]=2
            elif n=='gothique':
                c=np.abs((u%16)-8);h=b-2;ok=(v>a+1)&(c<5.8)
                if haut: ok&=(v<h-9)|((np.hypot(c+4.4,v-(h-9))<10.2))
                k=boite(k,p,ok,1,1)
                if haut: t=ok&(np.hypot(c-5.4,v-(h-9))<2.4);k=np.where(t,1.06,k);p[t]=0;o=np.hypot((u+8)%16-8,v-(h-3))<2;k=boite(k,p,o,0,2)
            else:
                q=x%8;k=np.where(q==0,.50,np.where(q==1,1.20,np.where(q==7,.82,1.)));l=(x//8)*7%5;k*=1+(l-2)*.02
            if bas:
                z=v<a;k=np.where(z,1.,k);p[z]=0
                for q,w in((8.5,1.30),(7.5,1.06),(6.5,.58),(5.5,1.16),(.5,.6)): k=np.where(np.abs(v-q)<.4,w,k)
            if haut:
                z=v>b;k=np.where(z,1.,k);p[z]=0;p[(v>28)&(v<30)]=2
                for q,w in((31.5,1.30),(30.5,1.),(29.5,1.22),(28.5,.86),(27.5,.52)): k=np.where(np.abs(v-q)<.4,w,k)
            hz=((v<a)|(v>b))*16;N+=P.range(bande(k,p+hz,T1))
        T.append(f'n rampant_{n} rampant_{n} '+','.join(map(str,N)));P.fin()
    for n,lo,L in(('plinthe',0,[(11.5,1.32),(10.5,1.10),(9.5,.84),(8.5,.52),(7.5,1.20),(.5,.6)]),('cimaise',10,[(21.5,1.30),(20.5,.96),(19.5,.56),(18.5,1.18),(13.5,.90),(12.5,.54),(11.5,1.18),(10.5,.62)])):
        k=np.ones((32,32));hi=12 if n=='plinthe' else 22
        for q,w in L: k=np.where(np.abs(v-q)<.4,w,k)
        p=np.zeros((32,32),int)
        if n=='cimaise': c=np.abs((u%8)-4)+np.abs(v-16);z=c<2.4;k=np.where((v>14)&(v<18.2),.70,k);k=np.where(z,np.where(v-16>u%8-4,1.3,.86),k);p[z]=2
        else: p[(v>9)&(v<10)]=2
        direct('rampant_'+n,bande(k,p+16,(v>lo)&(v<hi)))
def plats():
    sys.path.insert(0,str(ICI.parent));import peintre
    E=dict(np=np,n=32,TX={'t_p':np.ones((256,256,3))*A3[0],'ore':np.ones((256,256,3))*A3[2]},bzz=peintre.bez);exec('from math import *',E);s=(ICI.parent/'rendu/pl.py').read_text()
    for x in('class Pan','def claire','EP','def pics','def crete','def frise'): exec(re.search(rf'^({x}\b.*?)(?=^\S)',s,re.S|re.M)[1].replace('    return p.fini()',{'def claire':'    p.boite(0,h-.075,w,h);return p.fini()','def pics':'    [p.tour(i,0,[(0,2.6),(9,2.6)]) for i in range(w+1)];p.boite(0,0,w,.075);return p.fini()'}.get(x,'    return p.fini()')).replace('p.boite(0,.02,w,.10);','')if x!='EP' else re.search(rf'^({x}=.*?)(?=^\S)',s,re.S|re.M)[1],E)
    P=Planche('plat')
    for h in range(1,7): im,m=E['claire'](1,h);k,p=kp(im);P.range(bande(k,p,m),f'plat_claire_1_{h}')
    # suite vers le bas : les montants seuls
    q=E['Pan'](1,1);[q.tour(i,0,[(0,2.6),(32,2.6)]) for i in(0,1)];im,m=q.fini();k,p=kp(im);P.range(bande(k,p,m),'plat_claire_suite')
    for f in('pics','crete','frise'): im,m=E[f](1);k,p=kp(im);P.range(bande(k,p,m),f'plat_{f}_1_1')
    q=E['Pan'](1,1);[q.tour(c,0,[(0,1.7),(32,1.7)]) for c in(.25,.75)];im,m=q.fini();k,p=kp(im);P.range(bande(k,p,m),'plat_pics_suite');P.fin()
def ferme():
    import ri;ri.TI['u']=tuple(A3);P=Planche('rideau_ferme','k 1')
    for w in range(1,9):
        for h in range(1,10): im,al,_=ri.droit(w,h,'u','damas',False)[0];k,p=kp(im);P.range(bande(np.minimum(k,1.5),p,al),f'rideau_ferme_{w}_{h}')
    T.append('z rideau_ferme 8 9');P.fin()
L=dict(sols=sols,plafonds=plafonds,corniches=corniches,arches=arches,cadres=cadres,biblio=biblio,cheminees=cheminees,rideaux=rideaux,tournes=tournes,tapis=tapis,rampants=rampants,plats=plats,ferme=ferme)
if __name__=='__main__':
    import time
    for q in sys.argv[1:] or L: t=time.time();T.clear();L[q]();(TMP/f'{q}.txt').write_text('\n'.join(T)+'\n');print('==',q,round(time.time()-t,1),'s',flush=True)
    if all((TMP/f'{q}.txt').exists() for q in L): (R/'ateliers1896/toiles2.txt').write_text(''.join((TMP/f'{q}.txt').read_text() for q in L))
