"""Regarde les meubles comme un joueur : vraie perspective, de pres. Mesure les trous (envers d'une face visible = on voit au travers) et fait des planches."""
import ctypes,subprocess,pathlib,hashlib
import numpy as np
from math import *
from PIL import Image
C=r'''
#include <math.h>
#include <string.h>
/* perspective, plan proche coupe ; id : numero+1, negatif de dos. rgb : couleur, NULL si inutile */
static int coupe(double P[][5],int n,double z0){double Q[12][5];int m=0;for(int i=0;i<n;i++){double*a=P[i],*b=P[(i+1)%n];if(a[2]>=z0)memcpy(Q[m++],a,40);if((a[2]>=z0)!=(b[2]>=z0)){double t=(z0-a[2])/(b[2]-a[2]);for(int k=0;k<5;k++)Q[m][k]=a[k]+(b[k]-a[k])*t;m++;}}memcpy(P,Q,40*m);return m;}
void photo(int n,const float*p,const float*uv,const int*off,const int*mw,const int*mh,const unsigned char*a,const unsigned char*dbl,const float*lum,const double*E,const double*r,const double*u,const double*f,double k,int W,int H,int*id,float*z,unsigned char*rgb,int traverse){
 for(int i=0;i<W*H;i++){id[i]=0;z[i]=1e9f;}
 for(int q=0;q<n;q++){const float*v=p+12*q;double e1[3],e2[3],N[3],c[3]={0,0,0};for(int j=0;j<3;j++){e1[j]=v[6+j]-v[j];e2[j]=v[9+j]-v[3+j];for(int i=0;i<4;i++)c[j]+=v[3*i+j]/4;}
  N[0]=e1[1]*e2[2]-e1[2]*e2[1];N[1]=e1[2]*e2[0]-e1[0]*e2[2];N[2]=e1[0]*e2[1]-e1[1]*e2[0];int face=(N[0]*(E[0]-c[0])+N[1]*(E[1]-c[1])+N[2]*(E[2]-c[2]))>0;if(!face&&!dbl[q]&&traverse)continue;int s=face||dbl[q]?1:-1;
  for(int t=0;t<2;t++){int I[3]={0,1+t,2+t};double P[12][5];for(int i=0;i<3;i++){const float*w=v+3*I[i];double d[3]={w[0]-E[0],w[1]-E[1],w[2]-E[2]};P[i][0]=d[0]*r[0]+d[1]*r[1]+d[2]*r[2];P[i][1]=d[0]*u[0]+d[1]*u[1]+d[2]*u[2];P[i][2]=d[0]*f[0]+d[1]*f[1]+d[2]*f[2];P[i][3]=uv[8*q+2*I[i]];P[i][4]=uv[8*q+2*I[i]+1];}
   int m=coupe(P,3,.03);for(int g=1;g+1<m;g++){double*A=P[0],*B=P[g],*D=P[g+1];double x0=W/2.+k*A[0]/A[2],y0=H/2.-k*A[1]/A[2],x1=W/2.+k*B[0]/B[2],y1=H/2.-k*B[1]/B[2],x2=W/2.+k*D[0]/D[2],y2=H/2.-k*D[1]/D[2],d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabs(d)<1e-7)continue;
    int a0=(int)fmax(0,floor(fmin(x0,fmin(x1,x2)))),a1=(int)fmin(W-1,ceil(fmax(x0,fmax(x1,x2)))),b0=(int)fmax(0,floor(fmin(y0,fmin(y1,y2)))),b1=(int)fmin(H-1,ceil(fmax(y0,fmax(y1,y2))));
    for(int y=b0;y<=b1;y++)for(int x=a0;x<=a1;x++){double px=x+.5,py=y+.5,b=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,c2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,a_=1-b-c2;if(b<-1e-7||c2<-1e-7||a_<-1e-7)continue;double iz=a_/A[2]+b/B[2]+c2/D[2],zz=1/iz;int o=y*W+x;if(zz>=z[o]*(1-1e-6))continue;
     double U=(a_*A[3]/A[2]+b*B[3]/B[2]+c2*D[3]/D[2])*zz,V=(a_*A[4]/A[2]+b*B[4]/B[2]+c2*D[4]/D[2])*zz;int i=(int)floor(U*mw[q]),j=(int)floor(V*mh[q]);if(i<0)i=0;if(j<0)j=0;if(i>=mw[q])i=mw[q]-1;if(j>=mh[q])j=mh[q]-1;const unsigned char*T=a+4L*(off[q]+(long)j*mw[q]+i);if(T[3]<128)continue;
     z[o]=zz;id[o]=s*(q+1);if(rgb)for(int h=0;h<3;h++)rgb[3*o+h]=(unsigned char)(T[h]*lum[q]);}}}}}
'''
_d=pathlib.Path(__import__('tempfile').gettempdir())/'ateliers_oeil';_d.mkdir(exist_ok=True);_so=_d/(hashlib.md5(C.encode()).hexdigest()+'.so')
if not _so.exists(): (_d/'o.c').write_text(C);subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',str(_so),str(_d/'o.c'),'-lm'],check=True)
_l=ctypes.CDLL(str(_so));_v=lambda a:a.ctypes.data_as(ctypes.c_void_p)
class Oeil:
    """quads : (points en blocs, image RGBA, uv, deux cotes, ombre)"""
    def __init__(s,Q):
        s.Q=Q;s.n=len(Q);s.p=np.array([q[0] for q in Q],'f4').reshape(-1,12).copy();s.uv=np.array([q[2] for q in Q],'f4').reshape(-1,8).copy();M={};L=[];o=0;off=[];mw=[];mh=[]
        for q in Q:
            a=np.asarray(q[1]);k=id(q[1])
            if k not in M: M[k]=(o,a.shape);L.append(np.ascontiguousarray(a[...,:4],'u1').reshape(-1,4));o+=a.shape[0]*a.shape[1]
            off.append(M[k][0]);mh.append(M[k][1][0]);mw.append(M[k][1][1])
        s.a=np.concatenate(L).copy();s.off,s.mw,s.mh=[np.array(x,'i4') for x in(off,mw,mh)];s.dbl=np.array([q[3]==1 for q in Q],'u1');v=s.p.reshape(-1,3);s.lo,s.hi=v.min(0),v.max(0);s.c=(s.lo+s.hi)/2;s.R=np.linalg.norm(s.hi-s.lo)/2
        w=v.reshape(-1,4,3);n=np.cross(w[:,2]-w[:,0],w[:,3]-w[:,1]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];s.lum=np.array([(.5 if q[3]==2 else 1) for q in Q],'f4')*np.where([bool(q[4]) for q in Q],np.minimum(1,n[:,0]**2*.6+n[:,1]**2*(3+n[:,1])/4+n[:,2]**2*.8),1).astype('f4')
    def voir(s,E,cible,fov=60,W=360,H=None,coul=False,traverse=0,fond=(110,122,116)):
        H=H or W;E=np.array(E,float);f=np.array(cible,float)-E;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0.]);l=np.linalg.norm(r);r=r/l if l>1e-6 else np.array([1.,0,0]);u=np.cross(r,f);i=np.zeros(W*H,'i4');z=np.zeros(W*H,'f4');rgb=np.zeros((H*W,3),'u1')+np.array(fond,'u1') if coul else None;k=H/2/tan(radians(fov/2));r,u,f=[np.ascontiguousarray(x,'f8').copy() for x in(r,u,f)]
        _l.photo(s.n,_v(s.p),_v(s.uv),_v(s.off),_v(s.mw),_v(s.mh),_v(s.a),_v(s.dbl),_v(s.lum),_v(E),_v(r),_v(u),_v(f),ctypes.c_double(k),W,H,_v(i),_v(z),_v(rgb) if coul else None,traverse)
        return (i.reshape(H,W),z.reshape(H,W),rgb.reshape(H,W,3) if coul else None)
    def points(s,mur=False,n=16):
        """positions d'oeil d'un joueur : tout autour, assis, debout, au-dessus, loin et pres"""
        for d in(1.1,2.6):
            for y in(-1.1,-.35,.35,1.0,1.62,2.6)+((3.6,) if s.hi[1]>1.4 else ()):
                for k in range(n):
                    t=2*pi*(k+.31+(d>2)*.5)/n;R=s.R*.72+d*.5 if y>=0 else s.R*.45+d*.25;E=np.array([s.c[0]+sin(t)*R,y if not mur else y-.4,s.c[2]+cos(t)*R])
                    if mur and E[2]>.85: continue
                    if ((E>s.lo-.1)&(E<s.hi+.1)).all(): continue
                    yield E,np.array([s.c[0],min(max(s.c[1],min(y,s.hi[1])*.55),s.hi[1]) if y>=0 else s.lo[1]+.25*(s.hi[1]-s.lo[1]),s.c[2]])
        if not mur: yield s.c-[0.01,s.R*1.9,.01],s.c
        if not mur: yield s.c+[0.01,s.R*2.2,.01],s.c
    def trous(s,mur=False,W=300):
        """par face : points ou l'on voit son envers en premier (somme), et le pire point de vue"""
        t=np.zeros(s.n,int);av=np.zeros(s.n,int);pire=(0,None)
        for E,c in s.points(mur):
            i,z,_=s.voir(E,c,65,W);j,w,_=s.voir(E,c,65,W,traverse=1);i=np.where((i<0)&(w<z*1.002),0,i);b=np.bincount(-i[i<0]-1,minlength=s.n);t=np.maximum(t,b);av=np.maximum(av,np.bincount(i[i>0]-1,minlength=s.n))
            if b.sum()>pire[0]: pire=(int(b.sum()),(E,c))
        return t,av,pire
def planche(L,W=480,col=5,ss=2):
    """L : [(titre, Oeil, E, cible, fov)]"""
    from PIL import ImageDraw
    I=Image.new('RGB',(W*col,W*((len(L)+col-1)//col)))
    for k,(t,o,E,c,fov) in enumerate(L):
        a=o.voir(E,c,fov,W*ss,coul=True,traverse=1)[2];q=Image.fromarray(a).resize((W,W),Image.BOX);ImageDraw.Draw(q).text((6,4),t,fill=(255,255,200));I.paste(q,(k%col*W,k//col*W))
    return I
