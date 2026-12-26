"""Arcs et voutes. Une ouverture de W blocs donne un demi-cercle de diametre W ; chaque morceau est un bloc.
Le nom d'un morceau est W_colonne_rangee (arc) ou W_colonneX_colonneZ_rangee (voute d'aretes). Ne jamais changer l'ordre une fois publie : ajouter a la fin."""
import numpy as np
ARCS=(2,3,4,5,6,7,8);VOUTES=(3,4,5,6,7,8)
def haut(t,R):
    """hauteur de la courbe, en pixels, a t pixels du mur"""
    return np.sqrt(np.clip(R*R-(t-R)**2,0,None))
def rectangles(M):
    """regroupe les cases egales d'une grille en rectangles : (x0,y0,x1,y1,valeur). Valeur 0 = vide"""
    M=M.copy();o=[];H,W=M.shape
    for y in range(H):
        for x in range(W):
            v=M[y,x]
            if not v: continue
            x1=x
            while x1<W and M[y,x1]==v: x1+=1
            y1=y+1
            while y1<H and (M[y1,x:x1]==v).all(): y1+=1
            M[y:y1,x:x1]=0;o.append((x,y,x1,y1,v))
    return o
def grille_arc(W,i,j,bande=2.6):
    """1 = mur, 2 = bandeau de l'arc, 0 = vide ; cases d'un pixel, y vers le haut"""
    R=W*8;x=i*16+np.arange(16)[None]+.5;y=j*16+np.arange(16)[:,None]+.5;d=np.hypot(x-R,y);return np.where(d<=R,0,np.where(d<=R+bande,2,1))
def arcs():
    o={}
    for W in ARCS:
        for j in range((W+1)//2):
            for i in range((W+1)//2):
                g=grille_arc(W,i,j)
                if (g==0).any() and (g>0).any():
                    b=[]
                    for x0,y0,x1,y1,v in rectangles(g):
                        f=['south','north']
                        # dessous et cotes seulement au bord du vide, ou au bord du bloc
                        if y0==0 or (g[y0-1,x0:x1]==0).any(): f.append('down')
                        if x1==16 or (g[y0:y1,x1]==0).any(): f.append('east')
                        if x0==0 or (g[y0:y1,x0-1]==0).any(): f.append('west')
                        if y1==16: f.append('up')
                        b.append((x0,y0,0,x1,y1,16,'m' if v==2 else 'p',tuple(f),None))
                    o[f'{W}_{i}_{j}']=b
    return o
def plan_voute(W,i,k,pas=2):
    """hauteur du plafond pour chaque case de 2 pixels ; la nervure suit la diagonale"""
    R=W*8;t=np.arange(16//pas)*pas+pas/2;hx=haut(i*16+t,R);hz=haut(k*16+t,R);h=np.maximum(hx[None],hz[:,None])
    X=i*16+t[None];Z=k*16+t[:,None];X=np.minimum(X,W*16-X);Z=np.minimum(Z,W*16-Z);n=abs(X-Z)<2.1
    return np.round((h-np.where(n,1.6,0))*1)/1,n
def voutes():
    o={}
    for W in VOUTES:
        for j in range((W+1)//2):
            for i in range((W+1)//2):
                for k in range((W+1)//2):
                    h,n=plan_voute(W,i,k);y=np.clip(h-j*16,0,16)
                    if (y>=16).all() or (y<=0).all(): continue
                    M=np.where(y>=16,0,(y+1)*2+n).astype(int);b=[]
                    for x0,z0,x1,z1,v in rectangles(M):
                        y0=(v//2)-1;f=['down']
                        s=lambda a:(a>y0).any()
                        if x0==0 or s(y[z0:z1,x0-1]): f.append('west')
                        if x1==8 or s(y[z0:z1,x1]): f.append('east')
                        if z0==0 or s(y[z0-1,x0:x1]): f.append('north')
                        if z1==8 or s(y[z1,x0:x1]): f.append('south')
                        f.append('up');b.append((x0*2,float(y0),z0*2,x1*2,16,z1*2,'nervure' if v%2 else 'p',tuple(f),None))
                    o[f'{W}_{i}_{k}_{j}']=b
    return o
if __name__=='__main__':
    for n,d in(('arc',arcs()),('voute',voutes())): print(n,len(d),'morceaux',sum(map(len,d.values())),'boites',sum(len(b[7]) for v in d.values() for b in v),'faces, max',max(map(len,d.values())))
