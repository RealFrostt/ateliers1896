"""Repare un modele, recu ou dessine, pour qu'il soit plein de partout :
1. les decoupes en escalier deviennent de vrais contours droits (polygones), accroches aux aretes des planches voisines ;
2. l'interieur des volumes ouverts (assises, coffres, corps de meuble) recoit un coeur plein et un vrai fond, vus par-dessous et par les fentes.
Une face : (points en blocs 4x3, image RGBA, uv 0-1, deux cotes, ombre)."""
import numpy as np,cv2
from scipy import ndimage as nd
from raccords import normale,region
UV=np.array([(0,1),(1,1),(1,0),(0,0)],float)
# ------------------------------------------------ 1. contours
def _tours(M):
    """contours du masque sur les coins de pixels, sens constant : listes de sommets ou l'on tourne"""
    H,W=M.shape;P=np.pad(M,1);S={}
    for y in range(H+1):
        for x in range(W+1):
            a,b,c,d=P[y,x],P[y,x+1],P[y+1,x],P[y+1,x+1]     # NO NE SO SE
            if b and not a: pass
            # aretes orientees, plein a droite
            if d and not b: S.setdefault((x,y),[]).append((x+1,y))
            if c and not d: S.setdefault((x,y),[]).append((x,y+1)) if False else None
    # aretes horizontales et verticales
    S={}
    A=lambda p,q:S.setdefault(p,[]).append(q)
    for y in range(H+1):
        h,b=P[y,1:-1],P[y+1,1:-1]
        for x in np.nonzero(b&~h)[0]: A((x,y),(x+1,y))
        for x in np.nonzero(h&~b)[0]: A((x+1,y),(x,y))
    for x in range(W+1):
        g,d=P[1:-1,x],P[1:-1,x+1]
        for y in np.nonzero(g&~d)[0]: A((x,y),(x,y+1))
        for y in np.nonzero(d&~g)[0]: A((x,y+1),(x,y))
    o=[]
    while S:
        p=next(iter(S));L=[p];q=S[p].pop()
        if not S[p]: del S[p]
        v=(q[0]-p[0],q[1]-p[1])
        while q!=L[0]:
            L.append(q);N=S[q];k=0
            if len(N)>1: k=min(range(len(N)),key=lambda i:-(v[0]*(N[i][1]-q[1])-v[1]*(N[i][0]-q[0])))   # au croisement, on reste sur le meme morceau
            n=N.pop(k)
            if not N: del S[q]
            v=(n[0]-q[0],n[1]-q[1]);q=n
        L=np.array(L,float);d0=L-np.roll(L,1,0);d1=np.roll(L,-1,0)-L;o.append(L[np.abs(d0[:,0]*d1[:,1]-d0[:,1]*d1[:,0])>.5])
    return o
def _droit(T,eps=.75,vrai=3):
    """sommets d'un contour en escalier -> polygone simplifie ; les vrais angles droits restent des angles"""
    n=len(T);R=np.linalg.norm(np.roll(T,-1,0)-T,axis=1);P=[];fixe=[]
    for i in range(n):
        a,b=T[i],T[(i+1)%n];u=(b-a)/R[i]
        if R[i-1]>=vrai and R[i]>=vrai: fixe.append(len(P));P.append(a)
        if R[i]>1.5: P+=[a+u*.5,b-u*.5]
        else: P.append((a+b)/2)
    P=np.array(P)
    if len(P)<4: return T
    if len(fixe)<2: i=int(np.argmin(P.sum(1)));j=int(np.argmax(((P-P[i])**2).sum(1)));fixe=sorted({i,j})
    def dp(a,b):
        if b-a<2: return []
        q=P[np.arange(a,b+1)%len(P)];d=q[-1]-q[0];l=np.hypot(*d);r=q[1:-1]-q[0];e=np.abs(d[0]*r[:,1]-d[1]*r[:,0])/l if l>1e-9 else np.hypot(*r.T);k=int(e.argmax())
        return [] if e[k]<eps else dp(a,a+1+k)+[a+1+k]+dp(a+1+k,b)
    K=[]
    for f,g in zip(fixe,fixe[1:]+[fixe[0]+len(P)]): K+=[f]+dp(f,g)
    Q=P[np.array(K)%len(P)];d0=Q-np.roll(Q,1,0);d1=np.roll(Q,-1,0)-Q;return Q[np.abs(d0[:,0]*d1[:,1]-d0[:,1]*d1[:,0])>1e-6]
def trapezes(L):
    """polygones (pair-impair) -> quadrilateres a cotes horizontaux ; [(xg0,xd0,y0,xg1,xd1,y1)]"""
    E=[]
    for q in L:
        for a,b in zip(q,np.roll(q,-1,0)):
            if abs(a[1]-b[1])>1e-6: E.append((a,b) if a[1]<b[1] else (b,a))
    Y=sorted({round(float(p[1]),4) for q in L for p in q});o=[];der={}
    for y0,y1 in zip(Y,Y[1:]):
        if y1-y0<1e-3: continue
        m=(y0+y1)/2;C=[(a[0]+(b[0]-a[0])*(m-a[1])/(b[1]-a[1]),i) for i,(a,b) in enumerate(E) if a[1]<=m<=b[1]];C.sort();nv={}
        X=lambda i,y:E[i][0][0]+(E[i][1][0]-E[i][0][0])*(y-E[i][0][1])/(E[i][1][1]-E[i][0][1])
        for (_,i),(_,j) in zip(C[::2],C[1::2]):
            if (i,j) in der: k=der[(i,j)];o[k][3:]=[X(i,y1),X(j,y1),y1]
            else: k=len(o);o.append([X(i,y0),X(j,y0),y0,X(i,y1),X(j,y1),y1])
            nv[(i,j)]=k
        der=nv
    return o
def remplir(px):
    """les pixels vides prennent la couleur du plus proche pixel peint"""
    a=px[...,3]>127
    if a.all(): return px
    i=nd.distance_transform_edt(~a,return_distances=False,return_indices=True);o=px[i[0],i[1]].copy();o[...,3]=255;return o
def contours(Q,maxi=26,bilan=None,V=None):
    """remplace les decoupes en escalier par des polygones"""
    V=np.concatenate([q[0] for q in Q])*16 if V is None else V;o=[]
    for q in Q:
        v,im,uv=q[0],np.asarray(q[1]),np.asarray(q[2],float);x0,y0,x1,y1=region(im,uv);px=im[y0:y1,x0:x1]
        if px.size==0 or min(px.shape[:2])<4 or max(px.shape[:2])<10 or (px[...,3]>127).all() or not (px[...,3]>127).any(): o.append(q);continue
        M=px[...,3]>127;H,W=M.shape;m,nb=nd.label(M);t=nd.sum(M,m,range(1,nb+1));M=M&np.isin(m,[k+1 for k in range(nb) if t[k]>=4]) if nb<200 else M
        T=[t for t in _tours(M) if len(t)>=4]
        if not T: o.append(q);continue
        L=[_droit(t) for t in T];L=[l for l in L if len(l)>=3];biais=0
        for l in L: d=np.roll(l,-1,0)-l;biais+=((np.abs(d)>.75).all(1)&(np.hypot(*d.T)>3)).sum()
        if not biais: o.append(q);continue
        # de la region aux points 3D
        S=np.array([im.shape[1],im.shape[0]],float);t=(uv*S-[x0,y0]);Mt=np.c_[t,np.ones(4)];A=np.linalg.lstsq(Mt,v*16,rcond=None)[0];pos=lambda p:np.c_[p,np.ones(len(p))]@A
        n=normale(v)
        if n is None or np.abs(Mt@A-v*16).max()>.1: o.append(q);continue
        # accroche aux sommets des autres faces, dans le plan
        B=np.linalg.lstsq(np.c_[A[0],A[1]],(V-A[2]).T,rcond=None)[0].T;d=np.abs((V-v[0]*16)@n);F=B[(d<.12)&(B>-2).all(1)&(B[:,0]<W+2)&(B[:,1]<H+2)];F=np.unique(F.round(2),axis=0) if len(F) else F
        for k,l in enumerate(L):
            l=l.copy()
            for f in F:
                e=np.hypot(*(l-f).T);j=int(e.argmin())
                if e[j]<1.35: l[j]=f;continue
                a=l;b=np.roll(l,-1,0);w=b-a;s=np.clip(((f-a)*w).sum(1)/np.maximum((w**2).sum(1),1e-9),0,1);g=np.hypot(*(a+s[:,None]*w-f).T);j=int(g.argmin())
                if .02<g[j]<1.7: l=np.insert(l,j+1,f,0)
            L[k]=np.clip(l,[-.6,-.6],[W+.6,H+.6])
        R=trapezes(L)
        if not R or len(R)>maxi:
            L=[l for l in (_droit(t,1.3) for t in T) if len(l)>=3];R=trapezes(L)
        if not R or len(R)>maxi: o.append(q);continue
        # controle : le polygone doit couvrir le meme dessin, a un pixel pres
        yy,xx=np.mgrid[:H,:W];xx=xx+.5;yy=yy+.5;Z=np.zeros((H,W),bool)
        for a0,b0,u0,a1,b1,u1 in R: f=np.clip((yy-u0)/(u1-u0),0,1);Z|=(yy>=u0)&(yy<=u1)&(xx>=a0+(a1-a0)*f)&(xx<=b0+(b1-b0)*f)
        if cv2.erode(np.pad(Z^M,1).astype('u1'),np.ones((2,2),'u1')).sum()>.02*M.sum()+1: o.append(q);continue
        px=remplir(px)
        if bilan is not None: bilan['contours']=bilan.get('contours',0)+1;bilan['trapezes']=bilan.get('trapezes',0)+len(R)
        for a0,b0,yy0,a1,b1,yy1 in R:
            p=np.array([(a1,yy1),(b1,yy1),(b0,yy0),(a0,yy0)]);g=pos(p)/16;w=np.clip(p/[W,H],0,1)
            if np.ptp(p[:,0])<.05: continue
            nn=normale(g)
            if nn is not None and nn@n<0: g=g[::-1].copy();w=w[::-1].copy()
            o.append((g,px,w,*q[3:]))
    return o
# ------------------------------------------------ 2. coeur plein
R_=.5                                                          # cote d'une cellule, en pixels du jeu
def grille(Q,marge=2):
    P=[]
    for v,im,uv,*_ in Q:
        im=np.asarray(im);n=max(2,int(np.ceil(np.linalg.norm(v[1]-v[0])*16/R_*2.2)));k=max(2,int(np.ceil(np.linalg.norm(v[3]-v[0])*16/R_*2.2)));s,t=np.meshgrid((np.arange(n)+.5)/n,(np.arange(k)+.5)/k);w=[(1-s)*(1-t),s*(1-t),s*t,(1-s)*t];p=sum(a[...,None]*v[j]*16 for j,a in enumerate(w)).reshape(-1,3);u=sum(a[...,None]*uv[j] for j,a in enumerate(w)).reshape(-1,2);h,l=im.shape[:2];a=im[np.clip((u[:,1]*h).astype(int),0,h-1),np.clip((u[:,0]*l).astype(int),0,l-1),3]>127;P.append(p[a])
    P=np.concatenate(P);lo=np.floor(P.min(0)/R_)*R_-marge*R_;N=(np.ceil((P.max(0)-lo)/R_)+marge+1).astype(int);G=np.zeros(N,bool);G[tuple(((P-lo)/R_-1e-6).astype(int).T)]=True;return G,lo
def dedans(Q,plein=.86):
    """cellules couvertes par le haut et fermees sur les quatre cotes : l'interieur d'un volume, meme sans fond"""
    G,lo=grille(Q);acc=lambda g,ax:np.maximum.accumulate(g,ax);fl=lambda g,ax:np.flip(acc(np.flip(g,ax),ax),ax)
    C=[fl(G,1)]+[f(G,a) for a in(0,2) for f in(acc,fl)];I=np.ones(G.shape,bool)
    for c in C: I&=nd.uniform_filter(c.astype('f4'),5)>=plein
    I&=~G;I=nd.binary_opening(I,np.ones((3,3,3)));return G,I,lo
def boites(I,lo,maxi=7,mini=.03):
    """le volume, en quelques grandes boites"""
    I=I.copy();tot=I.sum();o=[]
    while len(o)<maxi and I.sum()>mini*tot and I.any():
        d=nd.distance_transform_cdt(np.pad(I,1),'chessboard')[1:-1,1:-1,1:-1];c=np.array(np.unravel_index(d.argmax(),I.shape));r=max(0,int(d.max())-1);a,b=c-r,c+r+1;fini=np.zeros(6,bool)
        while not fini.all():
            for k in range(6):
                if fini[k]: continue
                ax=k%3;s=[slice(a[i],b[i]) for i in range(3)]
                if k<3: j=a[ax]-1
                else: j=b[ax]
                if j<0 or j>=I.shape[ax]: fini[k]=True;continue
                s[ax]=j
                if I[tuple(s)].mean()<.97: fini[k]=True
                elif k<3: a[ax]-=1
                else: b[ax]+=1
        v=np.prod(b-a)
        if v<mini*tot or v<60: 
            I[tuple(slice(x,y) for x,y in zip(a,b))]=False
            if v<20: break
            continue
        o.append((lo+a*R_,lo+b*R_));I[tuple(slice(x,y) for x,y in zip(a,b))]=False
    return o
def fonds(I,G,lo,mini=28):
    """dessous de l'interieur : un polygone par niveau"""
    b=I.any(1);y=np.where(b,I.argmax(1),-1);o=[];reste=b.copy()
    while True:
        n=np.bincount(y[reste],minlength=1) if reste.any() else np.zeros(1,int)
        if n.max()*R_*R_<mini: break
        k=int(n.argmax());m=reste&(np.abs(y-k)<=2);k0=int(y[m].min());reste&=~m
        m=nd.binary_closing(np.pad(m,3),np.ones((5,5)))[3:-3,3:-3];m=nd.binary_fill_holes(m);m=nd.binary_dilation(m,nd.generate_binary_structure(2,1));l,c=nd.label(m);t=nd.sum(m,l,range(1,c+1))
        for z in range(c):
            if t[z]*R_*R_>=mini: o.append((k0,l==z+1))
    return [(lo[1]+k*R_+.02,m) for k,m in o]
def coeur(Q,mat,sol=0,garde=None,tranches=None):
    """faces du coeur : fonds et boites. mat(l,h,graine,ton) : image de la matiere, 4 px par unite"""
    G,I,lo=dedans(Q);o=[]
    if garde is not None:
        yy=lo[1]+(np.arange(I.shape[1])+.5)*R_;I&=((yy>=garde[0])&(yy<=garde[1]))[None,:,None]
    if I.sum()*R_**3<20: return []
    for n,(y,m) in enumerate(fonds(I,G,lo)):
        T=[t for t in _tours(m.T) if len(t)>=4];L=[_droit(t,.8) for t in T];X0,Z0=lo[0],lo[2];W,H=m.shape[0],m.shape[1];im=mat(W*R_,H*R_,n,2)
        if tranches: L=[l for z in decouper(L,[(t*16-X0)/R_ for t in tranches],W) for l in z]
        for a0,b0,z0,a1,b1,z1 in [t for l in (L if tranches else [None]) for t in trapezes([l] if tranches else [l for l in L if len(l)>=3])]:
            p=np.array([(a0,z0),(b0,z0),(b1,z1),(a1,z1)]);g=np.c_[X0+p[:,0]*R_,np.full(4,y),Z0+p[:,1]*R_]/16;nn=normale(g);w=p/[W,H]
            if nn is None: continue
            if nn[1]>0: g=g[::-1].copy();w=w[::-1].copy()
            o.append((g,im,w,0,True))
    J=[(a,b) for a,b in boites(I,lo,7 if not tranches else 14)]
    for t in tranches or []: J=[z for a,b in J for z in ([(a,b)] if b[0]<=t*16 or a[0]>=t*16 else [(a,np.r_[t*16,b[1:]]),(np.r_[t*16,a[1:]],b)])]
    for n,(a,b) in enumerate(J):
        x0,y0,z0=a;x1,y1,z1=b
        for f,(l,h) in (([(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],(x1-x0,y1-y0)),([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(x1-x0,y1-y0)),([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(z1-z0,y1-y0)),([(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],(z1-z0,y1-y0)),([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],(x1-x0,z1-z0))):
            o.append((np.array(f,float)/16,mat(l,h,n+5,1),UV.copy(),0,True))
    return o
def decouper(L,T,W):
    """coupe des polygones simples en bandes de x"""
    B=[-9e9,*T,9e9];o=[]
    for a,b in zip(B,B[1:]):
        R=[]
        for l in L:
            for x,s in((a,1),(b,-1)):
                N=[]
                for p,q in zip(l,np.roll(l,-1,0)):
                    i,j=(p[0]-x)*s>=0,(q[0]-x)*s>=0
                    if i: N.append(p)
                    if i!=j: N.append(p+(q-p)*(x-p[0])/(q[0]-p[0]))
                l=np.array(N) if N else np.zeros((0,2))
                if len(l)<3: break
            if len(l)>=3: R.append(l)
        o.append(R)
    return o
def recouvrir(Q,e=.012):
    """chaque face deborde d'un rien : plus de fil de lumiere entre deux faces qui se touchent"""
    o=[]
    for q in Q:
        v=q[0];a,b=v[1]-v[0],v[3]-v[0];c,d=v[2]-v[3],v[2]-v[1];u=lambda x:x/max(np.linalg.norm(x),1e-9)*e/16;w=v.copy();w[0]-=u(a)+u(b);w[1]+=u(a)-u(d);w[2]+=u(c)+u(d);w[3]+=u(b)-u(c);o.append((w,*q[1:]))
    return o
