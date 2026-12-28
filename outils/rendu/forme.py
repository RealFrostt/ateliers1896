"""Transformations des meubles recus. Regle : on ne retire jamais un pixel peint sans verifier a l'oeil (oeil.py) que rien ne s'est ouvert.
Une face : (points en blocs 4x3, image RGBA, uv 0-1, deux cotes, ombre). Les cotes sont donnees en pixels (16 par bloc)."""
import numpy as np
import raccords,oeil
from raccords import normale,region,couper
def _face(v,q): return (v,q[1],q[2],*q[3:])
def rebatir(q,axe,morceaux,ton=None):
    """refait une face le long d'un axe. morceaux : [(t0,t1,d0,d1)] ; t : place dans la face d'origine (0-1), d : position nouvelle sur l'axe (blocs). La matiere garde sa taille de pixel."""
    v,im,uv=q[0],np.asarray(q[1]),np.asarray(q[2],float);a,b=v[1]-v[0],v[3]-v[0];U=abs(a[axe])>abs(b[axe]);e=a if U else b;H,W=im.shape[:2];S=np.array([W,H]);du,dv=(uv[1]-uv[0]),(uv[3]-uv[0]);dl,dt=(du,dv) if U else (dv,du)
    dens=np.linalg.norm(dl*S)/abs(e[axe]);nt=max(1,int(round(np.linalg.norm(dt*S))));T=[]
    for t0,t1,d0,d1 in morceaux:
        n=max(1,int(round(abs(d1-d0)*dens)))
        if isinstance(t1,tuple):                               # ('pli', sens, longueur) : la matiere se replie depuis t0
            _,s,L=t1;x=(np.arange(n)+.5)/dens
            if d1<d0: x=x
            x=x%(2*L);x=np.where(x>L,2*L-x,x);T+=list(t0+s*x/abs(e[axe]))
        else: T+=list(t0+(t1-t0)*(np.arange(n)+.5)/n)
    T=np.array(T);R=(np.arange(nt)+.5)/nt;p=uv[0]+T[None,:,None]*dl+R[:,None,None]*dt;px=im[np.clip((p[...,1]*H).astype(int),0,H-1),np.clip((p[...,0]*W).astype(int),0,W-1)].copy()
    if ton:
        k=0
        for t0,t1,d0,d1 in morceaux:
            n=max(1,int(round(abs(d1-d0)*dens)))
            if isinstance(t1,tuple): px[:,k:k+n]=ton(px[:,k:k+n])
            k+=n
    A,B=morceaux[0][2],morceaux[-1][3];ta,tb=(A-v[0][axe])/e[axe],(B-v[0][axe])/e[axe];o=b if U else a;P0,P1=v[0]+ta*e,v[0]+tb*e
    if U: g=np.array([P0,P1,P1+o,P0+o])
    else: g=np.array([P0,P0+o,P1+o,P1]);px=px.transpose(1,0,2)
    n0,n1=normale(v),normale(g);uv=np.array([(0,0),(1,0),(1,1),(0,1)],float)
    if n0 is not None and n1 is not None and n0@n1<0: g=g[::-1].copy();uv=uv[::-1].copy()
    return (g,np.ascontiguousarray(px),uv,*q[3:])
def axes(q,axe): a,b=q[0][1]-q[0][0],q[0][3]-q[0][0];return abs(a[axe])>1e-4,abs(b[axe])>1e-4
def etendre(Q,axe,P,s,B,pli=4,ton=None):
    """garde ce qui est avant le plan P, jette le reste, et prolonge la coupe jusqu'a B. s : sens (+1 vers les x croissants)"""
    P,B,pli=P/16,B/16,pli/16;o=[]
    for q in Q:
        d=(q[0][:,axe]-P)*s
        if d.max()<=1e-5: o.append(q);continue
        if d.min()>=-1e-5: continue
        A,C=axes(q,axe)
        if A and C: o+=couper(q,P,-s) if axe==0 else [q];continue
        v=q[0];e=v[1]-v[0] if A else v[3]-v[0];t=lambda x:(x-v[0][axe])/e[axe];x0=v[:,axe].min() if s>0 else v[:,axe].max();sg=-s*np.sign(e[axe]);L=max(1/64,min(pli,abs(P-x0)))
        o.append(rebatir(q,axe,[(t(x0),t(P),x0,P),(t(P),('pli',sg,L),P,B)],ton if ton and np.ptp(v[:,1])*16>3.2 else None))
    return o
def inserer(Q,axe,P,d,pli=4,moities=True):
    """ecarte les deux moities de d pixels chacune autour du plan P et comble le milieu"""
    P,d,pli=P/16,d/16,pli/16;o=[]
    for q in Q:
        v=q[0].copy();x=v[:,axe]
        if x.max()<=P+1e-5: v[:,axe]-=d;o.append(_face(v,q));continue
        if x.min()>=P-1e-5: v[:,axe]+=d;o.append(_face(v,q));continue
        A,C=axes(q,axe)
        if A and C: v[:,axe]+=np.where(x<P,-d,d);o.append(_face(v,q));continue
        e=v[1]-v[0] if A else v[3]-v[0]
        # la pente de la face reste la sienne sur chaque moitie ; le milieu est droit seulement si la face l'est
        autres=[k for k in range(3) if k!=axe]
        if np.abs(e[autres]).max()>.02: v[:,axe]+=np.where(x<P,-d,d);o.append(_face(v,q));continue
        t=lambda y:(y-v[0][axe])/e[axe];x0,x1=x.min(),x.max();g_=P-x0>=x1-P;L=max(1/64,min(pli,max(P-x0,x1-P)*.9));n=rebatir(q,axe,[(t(x0),t(P),x0-d,P-d),(t(P),('pli',(-1 if g_ else 1)*np.sign(e[axe]),L),P-d,P+d),(t(P),t(x1),P+d,x1+d)]);o.append(n)
    return o
def elargir(Q,axe,P,d,w):
    """ecarte de d pixels de chaque cote du plan P, reparti sur w pixels : le dessin reste entier, sans couture"""
    o=[]
    for q in Q: v=q[0].copy();v[:,axe]+=d/16*np.clip((v[:,axe]*16-P)/w,-1,1);o.append(_face(v,q))
    return o
def lisser(Q,mur=False):
    """les bords en escalier des joues suivent les planches en pente qui les touchent, mais seulement la ou la planche longe vraiment le bord ; controle a l'oeil : si quelque chose s'ouvre, la face d'origine revient"""
    Z,n=raccords.lisser(Q);ch=[i for i,(a,b) in enumerate(zip(Q,Z)) if a[1] is not b[1]];garde=[]
    if not ch: return Q,0
    A,B=oeil.Oeil(Q),None;mauvais=set()
    for tour in range(3):
        M=[Q[i] if i in mauvais else z for i,z in enumerate(Z)];B=oeil.Oeil(M);av=len(mauvais);c=set(ch)-mauvais
        for E,p in A.points(mur,10):
            i,z,_=A.voir(E,p,60,420);j,w,_=B.voir(E,p,60,420);k=(i>0)&((j<=0)|(w>z*1.01))         # vu avant, ouvert maintenant
            if not k.any(): continue
            # tolere : une dent d'un ou deux pixels au bord
            import cv2
            g=cv2.erode(k.astype('u1'),np.ones((4,4),'u1'))
            if g.any(): mauvais|=set(np.unique(i[g>0])-1)&c
        if len(mauvais)==av: break
    return M,len(ch)-len(mauvais)
def pousser(Q,P,d,k=0):
    """decale de d pixels tout ce qui est au-dela du plan P (du cote de d) et comble l'ecart"""
    s=1 if d>0 else -1;p=P/16;o=[]
    for q in Q:
        v=q[0].copy();x=v[:,k]*s;a=p*s
        if x.max()<=a+1e-5: o.append(q);continue
        if x.min()>=a-1e-5: v[:,k]+=d/16;o.append(_face(v,q));continue
        A,C=axes(q,k);e=v[1]-v[0] if A else v[3]-v[0]
        if A and C or np.abs(np.delete(e,k)).max()>.02: v[:,k]+=np.where(x>a,d/16,0);o.append(_face(v,q));continue
        t=lambda y:(y-v[0][k])/e[k];x0,x1=(v[:,k].min(),v[:,k].max()) if s>0 else (v[:,k].max(),v[:,k].min());o.append(rebatir(q,k,[(t(x0),t(p),x0,p),(t(p),('pli',-s*np.sign(e[k]),max(1/64,min(3/16,abs(p-x0)))),p,p+d/16),(t(p),t(x1),p+d/16,x1+d/16)]))
    return o
