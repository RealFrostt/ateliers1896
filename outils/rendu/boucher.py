"""Cherche les trous des meubles : chaque meuble est regarde sous 80 angles. Les faces retirees qui se voient sont remises ;
la ou l'on voit encore l'envers d'une face, son dos est dessine, sombre."""
import ctypes,subprocess,pathlib,hashlib
import numpy as np
C=r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* n faces ; p : 12 flottants ; uv : 8 ; masques alpha bout a bout. id : numero+1, negatif si vue de dos */
void rendre(int n,const float*p,const float*uv,const int*off,const int*mw,const int*mh,const unsigned char*a,const double*r,const double*u,const double*f,double cx,double cy,double e,int W,int H,int*id,float*z){
 for(int i=0;i<W*H;i++){id[i]=0;z[i]=1e9f;}
 for(int q=0;q<n;q++){double X[4],Y[4],Z[4];for(int i=0;i<4;i++){const float*v=p+12*q+3*i;X[i]=(v[0]*r[0]+v[1]*r[1]+v[2]*r[2]-cx)*e+W/2.;Y[i]=H/2.-(v[0]*u[0]+v[1]*u[1]+v[2]*u[2]-cy)*e;Z[i]=v[0]*f[0]+v[1]*f[1]+v[2]*f[2];}
  for(int t=0;t<2;t++){int I[3]={0,1+t,2+t};double x0=X[0],y0=Y[0],x1=X[I[1]],y1=Y[I[1]],x2=X[I[2]],y2=Y[I[2]];double d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabs(d)<1e-6)continue;int s=d<0?1:-1;
   int a0=(int)fmax(0,floor(fmin(x0,fmin(x1,x2)))),a1=(int)fmin(W-1,ceil(fmax(x0,fmax(x1,x2)))),b0=(int)fmax(0,floor(fmin(y0,fmin(y1,y2)))),b1=(int)fmin(H-1,ceil(fmax(y0,fmax(y1,y2))));
   for(int y=b0;y<=b1;y++)for(int x=a0;x<=a1;x++){double px=x+.5,py=y+.5,b=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,c=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d;if(b<-1e-9||c<-1e-9||b+c>1+1e-9)continue;
    double zz=Z[0]*(1-b-c)+Z[I[1]]*b+Z[I[2]]*c;int k=y*W+x;if(zz>=z[k]-1e-5)continue;
    if(off[q]>=0){const float*w=uv+8*q;double U=w[0]*(1-b-c)+w[2*I[1]]*b+w[2*I[2]]*c,V=w[1]*(1-b-c)+w[2*I[1]+1]*b+w[2*I[2]+1]*c;int i=(int)(U*mw[q]),j=(int)(V*mh[q]);if(i<0)i=0;if(j<0)j=0;if(i>=mw[q])i=mw[q]-1;if(j>=mh[q])j=mh[q]-1;if(!a[off[q]+j*mw[q]+i])continue;}
    z[k]=zz;id[k]=s*(q+1);}}}}
'''
_d=pathlib.Path('/tmp/boucher');_d.mkdir(exist_ok=True);_so=_d/(hashlib.md5(C.encode()).hexdigest()+'.so')
if not _so.exists(): (_d/'r.c').write_text(C);subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',str(_so),str(_d/'r.c'),'-lm'],check=True)
_l=ctypes.CDLL(str(_so))
def P(a,t): return a.ctypes.data_as(ctypes.POINTER(t))
class Scene:
    def __init__(s,quads):
        s.n=len(quads);s.p=np.array([q[0] for q in quads],'f4').reshape(-1,12).copy();s.uv=np.array([q[2] for q in quads],'f4').reshape(-1,8).copy();M={};L=[];o=0;off=[];mw=[];mh=[]
        for q in quads:
            im=q[1];k=id(im)
            if k not in M: a=(np.asarray(im)[...,3]>0).astype('u1');M[k]=(-1 if a.all() else o,a.shape);L.append(a.ravel());o+=a.size
            off.append(M[k][0]);mh.append(M[k][1][0]);mw.append(M[k][1][1])
        s.a=np.concatenate(L).copy();s.off,s.mw,s.mh=[np.array(x,'i4') for x in(off,mw,mh)]
        v=s.p.reshape(-1,3);s.c=(v.min(0)+v.max(0))/2;s.R=np.linalg.norm(v.max(0)-v.min(0))/2
    def _tour(s,mur,n=None):
        """on ne regarde jamais un meuble bas par en dessous du sol ; le dessous des parties hautes, si"""
        haut=s.p.reshape(-1,3)[:,1].max()>1.35 or mur
        W=H=360;e=W/2/s.R*.98;idb=np.zeros(W*H,'i4');z=np.zeros(W*H,'f4')
        for el in((-24,) if haut else ())+(1,10,24,42,62,82):
            for k in range(14):
                t=2*np.pi*(k+.37)/14;q=np.radians(el);f=np.array([np.sin(t)*np.cos(q),-np.sin(q),np.cos(t)*np.cos(q)])
                if mur and f[2]<.12: continue          # dos au mur : personne ne regarde depuis le sud
                r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);r,u,f=[np.ascontiguousarray(x,'f8') for x in(r,u,f)];S=[]
                for m in(n,s.n) if n else (s.n,):
                    s.el=el;_l.rendre(m,P(s.p,ctypes.c_float),P(s.uv,ctypes.c_float),P(s.off,ctypes.c_int),P(s.mw,ctypes.c_int),P(s.mh,ctypes.c_int),P(s.a,ctypes.c_ubyte),P(r,ctypes.c_double),P(u,ctypes.c_double),P(f,ctypes.c_double),ctypes.c_double(s.c@r),ctypes.c_double(s.c@u),ctypes.c_double(e),W,H,P(idb,ctypes.c_int),P(z,ctypes.c_float));S.append(idb.copy())
                s.el=el;yield S
    def vues(s,mur=False):
        """par face : le plus grand nombre de points vus de face, et vus de dos, dans une seule vue"""
        av=np.zeros(s.n,int);dos=np.zeros(s.n,int)
        y=s.p.reshape(-1,4,3)[:,:,1].mean(1);H=np.concatenate([[False],y>(0 if mur else 1.2)])
        for (i,) in s._tour(mur):
            if s.el<0: i=np.where(H[np.abs(i)],i,0)
            av=np.maximum(av,np.bincount(i[i>0]-1,minlength=s.n));dos=np.maximum(dos,np.bincount(-i[i<0]-1,minlength=s.n))
        return av,dos
    def ajouts(s,n,dbl,mur=False):
        """les faces apres la n-ieme sont des ajouts : (points gagnes sur un trou, points qui cachent une face qu'on voyait)"""
        bon=np.zeros(s.n,int);mal=np.zeros(s.n,int);D=np.concatenate([[False],dbl])
        for av,ap in s._tour(mur,n): k=ap>n;vu=(av>0)|D[np.abs(np.where(np.abs(av)<=n,av,0))];bon+=np.bincount(ap[k&~vu]-1,minlength=s.n);mal+=np.bincount(ap[k&vu]-1,minlength=s.n)
        return bon[n:],mal[n:]
def ecarter(quads):
    """deux faces dans le meme plan qui se couvrent scintillent : la plus petite avance d'un rien"""
    G={}
    for i,(v,im,uv,d,o) in enumerate(quads):
        n=np.cross(v[1]-v[0],v[2]-v[0])+np.cross(v[2]-v[0],v[3]-v[0]);l=np.linalg.norm(n)
        if l<1e-9: continue
        n=n/l;G.setdefault((*np.round(n,2)+0.,round(float(n@v[0]),3)),[]).append((l,i,n))
    k=0;out=list(quads)
    for L in G.values():
        if len(L)<2: continue
        L.sort(key=lambda x:-x[0]);mis=[]
        for l,i,n in L:
            v=quads[i][0];a=np.argsort(np.abs(n))[:2];lo,hi=v[:,a].min(0)+.004,v[:,a].max(0)-.004
            r=max([q+1 for (p,h,q) in mis if (p<hi).all() and (h>lo).all()],default=0);mis.append((lo,hi,r))
            if r: out[i]=(v+n*.0007*min(r,5),*quads[i][1:]);k+=1
    return out,k
