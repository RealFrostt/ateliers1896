"""Dessine les toiles de la 0.13 : une image par piece, lue ensuite par le mod. Lancer a la main (demande scipy), le resultat est versionne.
  mode k : rouge = clarte x 100, vert = partie (0 principale, 1 fond, 2 filet, +16 fil couche), alpha = decoupe
  mode c : couleur fixe ; alpha 254 = teinte de la vitre, rouge = clarte x 100
  toiles.txt : n fenetre planche numeros des carreaux (chaque carreau n'est garde qu'une fois) | t nom colonnes rangees mode moyenne | s nom tuile segments | b nom tuile grille 8 x 8"""
import sys,os,shutil,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
R=pathlib.Path(__file__).resolve().parents[2]/'src/main/resources';S=R/'assets/ateliers1896/toiles';T=[]
if S.exists(): shutil.rmtree(S)
S.mkdir(parents=True)
import numpy as np
from PIL import Image
def pk(k,p,al):
    a=np.zeros(k.shape+(4,),'uint8');a[...,0]=np.clip(np.round(k*100),0,255);a[...,1]=p;a[...,3]=np.where(al,255,0);a[~al]=0;return a
def pc(v,part,al):
    a=np.zeros(al.shape+(4,),'uint8');a[...,:3]=np.clip(v,0,255);a[...,3]=np.where(al,np.where(part,254,255),0);a[~al]=0;return a
def sk(nom,k,p,al,moy=0):
    h,w=k.shape;Image.fromarray(pk(k,p,al)).save(S/f'{nom}.png');T.append(f't {nom} {w//32} {h//32} k {moy}')
from math import *
# ------------------------------------------------ 1. fenetre gothique
import v2,v3
MIN={1:3,2:3,3:4,4:6,5:6}|{w:ceil((8+.866*(w*32-12)+40)/32) for w in range(6,13)}
def tete(w): return ceil((8+.866*(w*32-12)+45)/32)+1
def fenetres():
    from scipy.ndimage import distance_transform_edt as edt
    C=v2.PAL['Ambre et bleu'];c=np.array
    v2.PAL['m1']=(C[0],c((100.,)*3),*C[2:]);v2.PAL['m2']=(C[0],c((200.,)*3),*C[2:])
    for w in range(1,13):
        P=[[{},[]],[{},[]]]                                                            # deux planches par largeur, sans doublon : bois, verre
        def ranger(q,a):
            H,W=a.shape[:2];N=[]
            for y in range(0,H,32):
                for x in range(0,W,32):
                    c=a[y:y+32,x:x+32];b=c.tobytes()
                    if b not in P[q][0]: P[q][0][b]=len(P[q][1]);P[q][1].append(c)
                    N.append(str(P[q][0][b]))
            T.append(f'n fenetre_{w}_{h}'+('_verre' if q else '')+f' fenetre_{w}'+('_verre ' if q else ' ')+','.join(N))
        for h in range(MIN[w],tete(w)+24):
            f=v3.gothique(w,h);f.lan=[l for l in f.lan if l[0].any()];k,p=v2.ombres(f);a=v2.verre(f,'Losanges','m1');b=v2.verre(f,'Losanges','m2');m=np.abs(a-b).max(-1)>1
            ranger(0,pk(k,p,~f.verre));d,(iy,ix)=edt(~f.verre,return_indices=True);a,m=a[iy,ix],m[iy,ix];ranger(1,pc(a,m,d<=6))
        for q,(_,l) in enumerate(P):
            n=len(l);g=np.zeros((ceil(n/16)*32,512,4),'uint8')
            for i,c in enumerate(l): g[i//16*32:i//16*32+32,i%16*32:i%16*32+32]=c
            nom=f'fenetre_{w}'+('_verre' if q else '');Image.fromarray(g).save(S/f'{nom}.png');T.append(f't {nom} 16 {ceil(n/16)} '+('c 0' if q else 'k 0'));print(nom,n,'carreaux')
        T.append(f'h fenetre {w} {MIN[w]} {tete(w)}');print('fenetre',w,flush=True)
# ------------------------------------------------ 2. corniche
import co2
def corniche():
    k=np.ones((32,32));p=np.full((32,32),16);l=[]
    for a,b,s,mo in co2.C2['2. Denticules']:
        q,r=co2.motif(mo,b-a);k[32-b:32-a]=q;p[32-b:32-a]=r+16;l.append(f'{a},{b},{s}')
    sk('corniche_denticules',k,p,np.ones((32,32),bool));T.append('p corniche_denticules '+' '.join(l))
    k=np.ones((32,32));y=np.arange(32)[:,None]*np.ones(32);x=y.T;e=np.minimum(np.minimum(x,31-x),np.minimum(y,31-y));k=np.where(e<1,.8,np.where(e<2,1.18,np.where(e<3,.6,1)));sk('corniche_de',k,np.zeros((32,32),int),np.ones((32,32),bool))
# ------------------------------------------------ 3. cadre a perles : neuf morceaux, 12 px de moulure hors de l'ouverture
import ca
def cadre():
    src=ca.cadre;rec={}
    # on relit k et p : deux matieres unies suffisent
    ca.tex('u0',np.full((32,32,3),100.));ca.tex('u1',np.full((32,32,3),100.))
    im,F,_,_=ca.cadre('droit',1,1,'perles',('u0','u1','u0'));k=im[...,0]/100
    ca.tex('u1',np.full((32,32,3),50.));im2,_,_,_=ca.cadre('droit',1,1,'perles',('u0','u1','u0'));p=(np.abs(im2-im).max(-1)>1)*2
    # carreau 0 : les quatre angles ; 1 : haut et bas ; 2 : gauche et droite
    A=np.ones((32,96));P=np.zeros((32,96),int);M=np.zeros((32,96),bool)
    for (y,x,h,w),(v,u) in {(0,0,12,12):(0,0),(0,44,12,12):(0,20),(44,0,12,12):(20,0),(44,44,12,12):(20,20),(0,12,12,32):(0,32),(44,12,12,32):(20,32),(12,0,32,12):(0,64),(12,44,32,12):(0,84)}.items(): A[v:v+h,u:u+w]=k[y:y+h,x:x+w];P[v:v+h,u:u+w]=p[y:y+h,x:x+w];M[v:v+h,u:u+w]=True
    sk('cadre_perles',A,P,M)
# ------------------------------------------------ 4. arche
import ar
def arches():
    import warnings;warnings.simplefilter('ignore')
    ar.tex('u0',np.full((32,32,3),100.));ar.tex('u1',np.full((32,32,3),100.));ar.tex('u2',np.full((32,32,3),100.))
    for w in range(2,17):
        b=8 if w<3 else 12 if w<=5 else 14;a=w*16-b;rg=ceil((a+b+2)/32);h=rg+1            # la rangee 0 est un jambage qui se repete
        def f(q1,q2):
            ar.tex('u1',np.full((32,32,3),q1));ar.tex('u2',np.full((32,32,3),q2));return ar.arche('cintre',w,h,'claveaux','rond',('u0','u1','u2'))
        i0,M,_=f(100.,100.);i1,_,_=f(50.,100.);i2,_,_=f(100.,50.);k=i0[...,0]/100;p=np.where(np.abs(i1-i0).max(-1)>1,1,np.where(np.abs(i2-i0).max(-1)>1,2,0))
        n=f'arche_{w}';H,W=k.shape;sk(n,k,p,M);ys=H-b-2-a                                  # intrados : courbe exacte, coupee par bloc
        for i in range(w):
            for j in range(h):
                X0,Y0=i*32,j*32;t=h-1-j;pts=[];seg=[]
                q=[(w*16+a*cos(u),ys+a*sin(u)) for u in np.linspace(0,pi,max(24,w*10))];L=[(w*16+a,0),*q,(w*16-a,0)]
                for (x0,y0),(x1,y1) in zip(L,L[1:]):                                        # decoupe au carreau
                    t0,t1=0.,1.
                    for d,o,lo in((x1-x0,x0,X0),(y1-y0,y0,Y0)):
                        for s,c in((-d,o-lo),(d,lo+32-o)):
                            if abs(s)<1e-9:
                                if c<0:t0=2
                            else:
                                r=c/s
                                if s<0:t0=max(t0,r)
                                else:t1=min(t1,r)
                    if t1-t0>1e-6: seg.append(','.join(f'{v:.2f}' for v in(x0+(x1-x0)*t0-X0,y0+(y1-y0)*t0-Y0,x0+(x1-x0)*t1-X0,y0+(y1-y0)*t1-Y0)))
                if seg: T.append(f's {n} {t*w+i} '+' '.join(seg))
                c=M[H-Y0-32:H-Y0,X0:X0+32];su=.5 if any(c[4*r:4*r+4,4*q_:4*q_+4].mean()>.5 for r in range(8) for q_ in range(8)) else 0;g=''.join('1' if c[4*r:4*r+4,4*q_:4*q_+4].mean()>su else '0' for r in range(8) for q_ in range(8));T.append(f'b {n} {t*w+i} {int(g,2):x}')
# ------------------------------------------------ 5. sol point de Hongrie : 47 contours x 12 places
import so
def sol():
    bon=[m for m in range(256) if all(not m>>(4+d)&1 or (m>>d&1 and m>>((d+1)%4)&1) for d in range(4))];assert len(bon)==47   # 0 est, 1 sud, 2 ouest, 3 nord, puis se, so, no, ne
    V=[(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)];N=len(bon)*12;C=24;Rn=ceil(N/C);K=np.ones((Rn*32,C*32));P=np.zeros((Rn*32,C*32),int)
    moy=so.T_('parquet').mean((0,1))
    for q,m in enumerate(bon):
        G=np.zeros((3,3),bool);G[1,1]=True
        for d in range(8): G[1+V[d][1],1+V[d][0]]=m>>d&1
        for z in range(4):
            for x in range(3):
                im=so.sol('hongrie',G,x*32+96-32,z*32+128*3-32);o,_=so.bordure(im,G,'bois');e=o[32:64,32:64];ch=np.abs(e-im[32:64,32:64]).max(-1)>.5;l=e.mean(-1)/moy.mean()
                or_=(e[...,1]/np.maximum(e[...,0],1)>.80);p=np.where(or_,2,np.where(ch,1,0));l=np.where(p==2,e.mean(-1)/158.,np.where(p==1,l/.72,l));n=q*12+z*3+x;a,b=n//C*32,n%C*32;K[a:a+32,b:b+32]=l;P[a:a+32,b:b+32]=p
    sk('sol_hongrie',K,P,np.ones(K.shape,bool),1)
cadre();corniche();arches();sol();fenetres()
(R/'ateliers1896').mkdir(exist_ok=True);(R/'ateliers1896/toiles.txt').write_text('\n'.join(T)+'\n');print(len(T),'lignes')
