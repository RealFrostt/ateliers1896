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
                m=(1 if i==0 else 4)|(2 if j==0 else 8);m|={(0,0):16,(1,0):32,(1,1):64,(0,1):128}[(i,j)];n=bon.index(m)*12+j*3+i;b,c=n//24*32,n%24*32;r[j*32:j*32+32,i*32:i*32+32]=a[b:b+32,c:c+32]
    elif p=='FENETRE_GOTHIQUE': c=poser('fenetre_3_5',mats);v=verre('fenetre_3_5_verre',mats);r=np.where(c[...,3:]>0,c,v)
    elif p=='CORNICHE_LEGERE': c=poser('corniche_denticules',mats);r=np.concatenate([c,c],1)
    elif p=='CADRE_PERLES':
        c=poser('cadre_perles',mats);r=np.zeros((56,56,4))
        for (y,x,h,w),(v,u) in {(0,0,12,12):(0,0),(0,44,12,12):(0,20),(44,0,12,12):(20,0),(44,44,12,12):(20,20),(0,12,12,32):(0,32),(44,12,12,32):(20,32),(12,0,32,12):(0,64),(12,44,32,12):(0,84)}.items(): r[y:y+h,x:x+w]=c[v:v+h,u:u+w]
    else: r=poser('arche_3',mats)
    h,w=r.shape[:2];n=max(h,w);q=np.zeros((n,n,4));q[(n-h)//2:(n-h)//2+h,(n-w)//2:(n-w)//2+w]=r;i=Image.fromarray(q.astype('uint8'));return i.resize((64,64),Image.BOX if n>64 else Image.NEAREST)
