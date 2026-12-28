"""Geometrie des meubles : bords decoupes nets sans face de plus, echelle, meubles qui se rattachent.
Une face : (points en blocs 4x3, image RGBA, uv 0-1, deux cotes, ombre)."""
import numpy as np
from math import *
K=2                                   # finesse du bord decoupe : la couleur garde ses pixels, seul le contour est plus fin
def normale(v):
    n=np.cross(v[1]-v[0],v[2]-v[0])+np.cross(v[2]-v[0],v[3]-v[0]);l=np.linalg.norm(n);return n/l if l>1e-9 else None
def region(im,uv):
    h,w=im.shape[:2];u0,v0=uv.min(0);u1,v1=uv.max(0);x0,x1=max(0,floor(u0*w+1e-4)),min(w,max(floor(u0*w+1e-4)+1,ceil(u1*w-1e-4)));y0,y1=max(0,floor(v0*h+1e-4)),min(h,max(floor(v0*h+1e-4)+1,ceil(v1*h-1e-4)));return x0,y0,x1,y1
def lisser(Q):
    """le contour en escalier d'une joue suit le bord exact des planches qui la touchent. Aucune face ajoutee."""
    N=[normale(q[0]) for q in Q];E=[]
    for i,q in enumerate(Q):
        if N[i] is None: continue
        for a in range(4):
            p,r=q[0][a],q[0][(a+1)%4]
            if np.linalg.norm(r-p)>.02: E.append((i,p,r))
    I=np.array([e[0] for e in E]);A=np.array([e[1] for e in E]);B=np.array([e[2] for e in E]);NE=np.array([N[i] for i in I]);out=[];nb=0
    for i,(v,im,uv,d,o) in enumerate(Q):
        n=N[i];im=np.asarray(im)
        if n is None: out.append(Q[i]);continue
        x0,y0,x1,y1=region(im,uv);R=im[y0:y1,x0:x1];al=R[...,3]>0
        if al.all() or not al.any() or al.size<24: out.append(Q[i]);continue
        t=(np.abs((A-v[0])@n)<.03)&(np.abs((B-v[0])@n)<.03)&(I!=i)&(np.abs(NE@n)<.5)
        if not t.any(): out.append(Q[i]);continue
        # repere de la face : uv en pixels de la region -> monde
        P=(uv*[im.shape[1],im.shape[0]]-[x0,y0]);S=np.c_[P[:3],np.ones(3)]
        if abs(np.linalg.det(S))<1e-6: out.append(Q[i]);continue
        T=np.linalg.solve(S,v[:3]);h,w=al.shape
        # un bord droit suit deja les pixels : seuls les bords en pente comptent
        J=np.linalg.pinv(T[:2].T);e=(B-A)@J.T;e=np.abs(e)/np.maximum(np.abs(e).max(1),1e-9)[:,None];t&=e.min(1)>.06
        # la planche doit longer le bord peint : sinon elle ne fait que traverser cette face, et on ne touche a rien
        import cv2
        ct=cv2.dilate(np.pad(al,2).astype('u1'),np.ones((3,3),'u1'))-cv2.erode(np.pad(al,2).astype('u1'),np.ones((3,3),'u1'));dc=cv2.distanceTransform((ct==0).astype('u1'),cv2.DIST_L2,3)
        for k in np.nonzero(t)[0]:
            g=np.linspace(.08,.92,12)[:,None];pt=((A[k]+(B[k]-A[k])*g)-T[2])@np.linalg.pinv(T[:2]);u=np.clip(np.round(pt+1.5).astype(int),0,[w+3,h+3]);t[k]=dc[u[:,1],u[:,0]].mean()<1.1 and dc[u[:,1],u[:,0]].max()<3
        if not t.any(): out.append(Q[i]);continue
        yy,xx=np.mgrid[:h*K,:w*K];X=(xx.ravel()+.5)/K;Y=(yy.ravel()+.5)/K;W=np.c_[X,Y,np.ones_like(X)]@T
        lo=al[np.clip(Y.astype(int),0,h-1),np.clip(X.astype(int),0,w-1)];texel=max(1/64,min(np.linalg.norm(T[0]),np.linalg.norm(T[1])));a,b=A[t],B[t];ne=NE[t]-np.outer(NE[t]@n,n);ne/=np.linalg.norm(ne,axis=1)[:,None]
        D=np.full((len(W),len(a)),9.);G=np.zeros((len(W),len(a)),bool);H=np.zeros((len(W),len(a)))
        for k in range(len(a)):
            s=b[k]-a[k];q0=(W-a[k])@s/(s@s);q=np.clip(q0,0,1);H[:,k]=np.abs(q0-q)*np.linalg.norm(s);c=a[k]+q[:,None]*s;D[:,k]=np.linalg.norm(W-c-np.outer((W-a[k])@n,n)*0,axis=1);G[:,k]=(W-a[k])@ne[k]<=texel*.3
        m=D.min(1);pr=m<2.6*texel;res=lo.copy();j=D.argmin(1);C=np.zeros((len(a),len(a)),bool);mi=(a+b)/2
        for k in range(len(a)): C[k]=(mi-a[k])@ne[k]<=1e-4     # angle sortant avec k
        for z in np.nonzero(pr)[0]:
            L=np.nonzero(D[z]<m[z]+1e-4)[0]
            if len(L)==1 and H[z,L[0]]>.4*texel: continue      # au-dela du bout : on n'y touche pas
            res[z]=G[z,j[z]] if len(L)==1 else (G[z,L].all() if C[j[z],L].all() else G[z,L].any())
        if (res==lo).all(): out.append(Q[i]);continue
        # un pixel gagne prend la couleur du plus proche pixel peint
        py,px=np.nonzero(al);Z=np.zeros((h*K*w*K,4),'uint8');Yi,Xi=np.clip(Y.astype(int),0,h-1),np.clip(X.astype(int),0,w-1);Z[:]=R[Yi,Xi];g=np.nonzero(res&~lo)[0]
        for z in range(0,len(g),4000):
            e=g[z:z+4000];c=((px[None]+.5-X[e,None])**2+(py[None]+.5-Y[e,None])**2).argmin(1);Z[e]=R[py[c],px[c]]
        Z[~res]=0;Z[res,3]=255;Z=Z.reshape(h*K,w*K,4);out.append((v,Z,P/[w,h],d,o));nb+=1
    return out,nb
def echelle(Q,sx,sy,sz,c=(.5,.5)): return [((q[0]-[c[0],0,c[1]])*[sx,sy,sz]+[c[0],0,c[1]],*q[1:]) for q in Q]
def affine(v,uv):
    """uv d'un point du plan de la face"""
    a,b=v[1]-v[0],v[3]-v[0];M=np.linalg.pinv(np.c_[a,b]);return lambda p:uv[0]+(M@(p-v[0]))@np.array([uv[1]-uv[0],uv[3]-uv[0]])
def couper(q,x,s):
    """garde ce qui est du cote s (-1 ou 1) du plan x"""
    v=q[0];f=affine(v,q[2]);P=[];d=(v[:,0]-x)*s
    if (d>=-1e-6).all(): return [q]
    if (d<=1e-6).all(): return []
    for i in range(4):
        j=(i+1)%4
        if d[i]>=0: P.append(v[i])
        if (d[i]>0)!=(d[j]>0) and abs(d[i]-d[j])>1e-9: P.append(v[i]+(v[j]-v[i])*d[i]/(d[i]-d[j]))
    o=[]
    for i in range(1,len(P)-1,2): g=np.array([P[0],P[i],P[i+1],P[min(i+2,len(P)-1)]]);o.append((g,q[1],np.array([f(p) for p in g]),*q[3:]))
    return o
def prolonger(Q,cotes,garde,pli):
    """table qui s'allonge : la coupe du milieu file jusqu'au bord du bloc. garde : pied central, sous cette hauteur. pli : la matiere se replie sur cette longueur"""
    o=[q for q in Q if q[0][:,1].max()<=garde]
    H=[q for q in Q if q[0][:,1].max()>garde]
    for s in(-1,1):
        if s not in cotes: o+=[p for q in H for p in couper(q,.5,s)];continue
        for q in H:
            # la coupe se prend un rien avant le milieu : certains plateaux sont faits de deux moities
            v=q[0];d=v[:,0]-(.5-s*.02)
            if d.min()>-.01 or d.max()<.01: continue
            P=[]
            for i in range(4):
                j=(i+1)%4
                if (d[i]>0)!=(d[j]>0): P.append(v[i]+(v[j]-v[i])*d[i]/(d[i]-d[j]))
            if len(P)!=2: continue
            a,b=P;L=np.linalg.norm(b-a)
            if L<1e-3: continue
            f=affine(v,q[2]);im=np.asarray(q[1]);hh,ww=im.shape[:2];nr=max(1,int(round(L*64)));nc=32;tr=np.zeros((nr,nc,4),'uint8');sens=np.array([1.,0,0])
            n=normale(v);ax=np.cross(n,(b-a)/L);ax=ax/ax[0] if abs(ax[0])>1e-6 else sens
            for c in range(nc):
                t=(c+.5)/64;t=t%(2*pli);t=2*pli-t if t>pli else t
                for r in range(nr):
                    u=f(a+(b-a)*(r+.5)/nr-ax*t*s);tr[r,c]=im[min(hh-1,max(0,int(u[1]*hh))),min(ww-1,max(0,int(u[0]*ww)))]
            if not (tr[...,3]>0).all():
                k=tr[...,3]>0
                if not k.any(): continue
                m=np.nonzero(k.all(1))[0]
                if len(m): bad=np.nonzero(~k.all(1))[0];tr[bad]=tr[[m[np.abs(m-x).argmin()] for x in bad]]
                else: continue
            e=ax*.5*s;a=a+ax*.02*s;b=b+ax*.02*s;g=np.array([a,b,b+e,a+e]);uv=np.array([(0,0),(0,1),(1,1),(1,0)],float)
            if normale(g)@n<0: g=g[::-1];uv=uv[::-1]
            o.append((g,tr,uv.copy(),*q[3:]))
    return o
def coller(Q,cotes,x0,x1,marge=1.3/16):
    """meuble de deux blocs contre le meme : ses bouts vont jusqu'a la limite du bloc, sans joue ni fente"""
    P=np.concatenate([q[0] for q in Q]);lo,hi=P[:,0].min(),P[:,0].max();o=[]
    for q in Q:
        v=q[0].copy();n=normale(v);j=False
        for s in cotes:
            e,b=(hi,x1) if s>0 else (lo,x0);k=np.abs(v[:,0]-e)<marge
            if k.all() and n is not None and abs(n[0])>.9: j=True;break
            v[k,0]=b
        if not j and normale(v) is not None: o.append((v,*q[1:]))
    return o

def joues(Q,bouts=True):
    """deux joues decoupees sans tranche entre elles : la tranche en pente est faite, de l'une a l'autre"""
    import cv2
    C=[]
    for i,(v,im,uv,d,o) in enumerate(Q):
        im=np.asarray(im);x0,y0,x1,y1=region(im,uv);R=im[y0:y1,x0:x1];al=R[...,3]>0
        if al.size>=24 and al.any() and not al.all(): C.append((i,normale(v),v,R,uv*[im.shape[1],im.shape[0]]-[x0,y0]))
    ci={c[0] for c in C};E=[(q[0][a],q[0][(a+1)%4]) for z,q in enumerate(Q) if z not in ci for a in range(4)]
    if not E: return Q,0
    A=np.array([e[0] for e in E]);B=np.array([e[1] for e in E]);o=[];fait=set()
    for i,n,v,R,P in C:
        for j,m,w,_,_ in C:
            if j<=i or n@m>-.99 or j in fait or i in fait: continue
            ep=(w[0]-v[0])@n
            if abs(ep)>.12 or np.linalg.norm((v.min(0)-w.min(0))-((v.min(0)-w.min(0))@n)*n)>.02 or np.linalg.norm((v.max(0)-w.max(0))-((v.max(0)-w.max(0))@n)*n)>.02: continue
            fait|={i,j};al=(R[...,3]>0).astype('uint8');h,l=al.shape;T=np.linalg.solve(np.c_[P[:3],np.ones(3)],v[:3]);k=8;g=cv2.GaussianBlur(cv2.resize(np.pad(al,1)*255,None,fx=k,fy=k,interpolation=0),(0,0),k*.9);cs,_=cv2.findContours((g>127).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);t=(np.abs((A-v[0])@n)<.03)&(np.abs((B-v[0])@n)<.03)
            for c in cs:
                if cv2.contourArea(c)<6*k*k: continue
                c=cv2.approxPolyDP(c,k*.75,True)[:,0].astype(float)/k-1+.5/k
                for a,b in zip(c,np.roll(c,-1,0)):
                    e=np.abs(b-a)
                    if e.max()<1.5 or e.min()<.35 or not bouts and (min(a[0],b[0])<1.5 or max(a[0],b[0])>l-1.5): continue
                    pa,pb=[np.array([*x,1])@T for x in(a,b)];mi=(pa+pb)/2;s_=B[t]-A[t];q=np.clip(((mi-A[t])*s_).sum(1)/np.maximum((s_*s_).sum(1),1e-9),0,1);D=np.linalg.norm(mi-A[t]-q[:,None]*s_,axis=1);sl=np.linalg.norm(s_,axis=1)>.05
                    dr=(pb-pa)/np.linalg.norm(pb-pa);par=np.abs((s_/np.maximum(np.linalg.norm(s_,axis=1),1e-9)[:,None])@dr)>.9
                    if (D[sl&par]<.045).any(): continue
                    dehors=np.cross(n,dr);u=(a+b)/2;du=np.linalg.pinv(T[:2].T)@dehors;du/=np.linalg.norm(du);z=u+du*1.2;iz=0<=int(z[1])<h and 0<=int(z[0])<l and al[int(z[1]),int(z[0])]
                    if iz: dehors=-dehors;du=-du
                    nb=max(1,int(round(np.linalg.norm(b-a))));t_=np.zeros((max(1,int(round(abs(ep)*64))),nb,4),'uint8')
                    for x in range(nb):
                        for r in range(1,5):
                            z=a+(b-a)*(x+.5)/nb-du*(r*.6);y_,x_=min(h-1,max(0,int(z[1]))),min(l-1,max(0,int(z[0])))
                            if al[y_,x_]: t_[:,x]=R[y_,x_];break
                    f=t_[...,3]>0
                    if not f.any(): continue
                    t_[~f]=t_[f][0];G=np.array([pa,pb,pb+n*ep,pa+n*ep]);U=np.array([(0,0),(1,0),(1,1),(0,1)],float)
                    if normale(G)@dehors<0: G=G[::-1];U=U[::-1]
                    o.append((G.copy(),t_,U.copy(),0,Q[i][4]))
    return Q+o,len(o)
