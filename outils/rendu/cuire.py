"""Cuisson des petits objets : une forme tres detaillee est eclairee pour de vrai, puis ramenee en pixels sur une forme legere.
Trois sorties : une image plate (vue()), un tour a pans dont chaque face porte le detail (Tour.pans), une boite dont chaque face est une vue (boite).
Unites : 16 par bloc, avant en z+. Une matiere = 13 tons ; le ton vient de la lumiere, la couleur de la matiere."""
import json,pathlib
import numpy as np
from math import *
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
K=4;S=4                                                                         # pixels par unite ; finesse de la cuisson
TE={k:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in v],float) for k,v in json.load(open(pathlib.Path(__file__).resolve().parents[2]/'meubles/modeles/teintes.json')).items()}
def rampe(s):
    c=np.array([[int(h[i:i+2],16) for i in(0,2,4)] for h in s.split()],float);return np.stack([np.interp(np.linspace(0,len(c)-1,13),range(len(c)),c[:,k]) for k in range(3)],1).round()
R=dict(TE)
R.update(porcelaine=rampe('5a5f70 868c9c b2b6c0 d6d6d8 ece9e2 f8f5ec fffef8'),bleu_four=rampe('141c3c 22305e 344a86 4c68a8 6e8cc4 9cb2da'),cire=rampe('6a4018 9c6a30 c8984e e4c07a f4dca4 fbeec8 fffae8'),flamme=rampe('c43c10 e86a18 f89a28 fcc84c fee88c fffad0 fffef4'),
 meche=rampe('140c08 2a1a10 402818'),soie=rampe('6e4a24 a07238 cc9e58 e8c684 f6e0ac fcf0cc fffbea'),verre=rampe('1e2c34 38505a 5c7a82 8caab0 bcd2d4 e2eeec fbffff'),ambre=rampe('2c1004 581f06 8c3c0c bc6418 de9430 f4c468 fdecb4'),absinthe=rampe('08180c 12321a 20542a 387c3e 64a45c a0cc8c e0f2cc'),cobalt=rampe('060a24 0e1a48 1a3076 30509e 5c80c4 9cb8e4 e2eefc'),
 the=rampe('2a1008 4c2010 70341a 965028 bc7844'),biscuit=rampe('4a280e 7a4a1e a87234 cc9a54 e4c084 f4dfb0'),terre=rampe('2e140c 54261a 7c3e28 a25c3c c48058 dea880'),feuille=rampe('0c1a0c 18301a 284a26 3e6834 5c8a46 86ac62 b8d090'),petale=rampe('2a1440 482468 6c3c92 9460b4 bc90d0 deC4e6 f6ecfa'.lower()),
 pierre=rampe('24262a 3e4146 5c5f64 7e8082 a2a29e c4c2ba e4e0d6'),quartz=rampe('1a1030 342254 563e80 8264ac ae94cc d8c8e8 faf4ff'),nacre=rampe('5a3c30 8c6450 ba9078 dcb89e f0d8c4 fbefe2'),terre_globe=rampe('2e2a12 4c4a20 6c6a30 8c8644 aca462'),mer=rampe('7a6a4c a08c66 c0ac84 d8c8a2 e8dcbe f4ecd6'),encre=rampe('08080e 14141e 22222e 363644 54546a'),plume=rampe('5c5040 8a7c64 b4a68c d6cab2 ece4d2 faf6ea ffffff'),
 vr_rouge=rampe('4a0c08 8a1c10 c43c1c ea6c34 fba868 ffdcb0'),vr_vert=rampe('142808 2c5014 4c7c24 7ca840 b0d070 e4f4b8'),vr_or=rampe('5a2c06 945010 cc841c f0b440 fcdc84 fff6cc'),vr_lait=rampe('6a5838 a08c5c d0bc88 ecdeb4 faf4d8 fffef4'),vr_bleu=rampe('0c2038 1c4468 34749c 64a8c8 a4d8e4 e4f8f8'),plomb=rampe('120c08 241a12 382a1e 54402e 786048'),photo=rampe('241a10 443424 685440 907860 b89e80 dac6a6 f2e6ca'))
KEY=np.array([-.52,.66,.54]);KEY/=np.linalg.norm(KEY)
METAL={'or','fer','argent','fonte','cuivre'};LUISANT={'porcelaine','bleu_four','cobalt','ambre','absinthe','verre','nacre','quartz','cuir','terre','bois'};LUIT={'flamme','soie','vr_rouge','vr_vert','vr_or','vr_lait','vr_bleu','cire'}
NOMS=list(R);ID={n:i for i,n in enumerate(NOMS)};M_=np.array([n in METAL for n in NOMS]);G_=np.array([{'porcelaine':1.,'bleu_four':1.,'cuir':.35,'bois':.3,'terre':.25,'nacre':.6}.get(n,1. if n in LUISANT else 0) for n in NOMS]);E_=np.array([n in LUIT for n in NOMS])
def ton(N,V,mat,t):
    """ton de 0 a 12. N : normales, V : regard, unitaires"""
    dl=np.clip((N*KEY).sum(-1),0,1);ciel=.5+.5*N[...,1];nv=np.clip((N*V).sum(-1),0,1);H=KEY+V;H=H/np.linalg.norm(H,axis=-1,keepdims=True);sp=np.clip((N*H).sum(-1),0,1)
    mate=1.7+6.*dl+1.9*ciel+.9*nv
    r=2*(N*V).sum(-1,keepdims=True)*N-V;ry=r[...,1];env=np.where(ry>.12,.62+.34*np.clip((ry-.12)/.5,0,1)-.25*np.clip((ry-.75)/.25,0,1),np.where(ry>-.18,.12+.5*np.clip((ry+.18)/.3,0,1)**2,.34-.24*np.clip((-ry-.18)/.8,0,1)+.12*np.clip(r[...,0],0,1)));met=1.+8.2*env+1.3*dl+4.2*sp**28
    k=np.where(M_[mat],met,mate+G_[mat]*(4.8*sp**36+1.*sp**7));return np.where(E_[mat],7.4+1.2*(nv-.5),k)+t
class Scene:
    """nuage de points serres, avec normale, matiere et nuance"""
    def __init__(s): s.P=[];s.N=[];s.M=[];s.T=[]
    def ajoute(s,P,N,mat,t=0.):
        n=P.reshape(-1,3).shape[0];s.P.append(P.reshape(-1,3));s.N.append(N.reshape(-1,3));s.M.append(np.broadcast_to(ID[mat] if isinstance(mat,str) else mat,P.shape[:-1]).reshape(-1));s.T.append(np.broadcast_to(t,P.shape[:-1]).reshape(-1).astype(float));assert n
        return s
    def nappe(s,f,nu,nv,mat,t=0.,u=(0,1),v=(0,1)):
        """f(u,v) -> (x,y,z) ; mat et t : valeurs ou fonctions (u,v)"""
        U,V=np.meshgrid(np.linspace(*u,nu),np.linspace(*v,nv));P=np.stack([np.broadcast_to(a,U.shape) for a in f(U,V)],-1);N=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0));l=np.linalg.norm(N,axis=-1,keepdims=True);N=N/np.maximum(l,1e-9)
        m=mat(U,V) if callable(mat) else mat
        return s.ajoute(P,N,m,t(U,V) if callable(t) else t)
    def tour(s,L,mat,c=(0,0,0),orn=None,t=0.,lisse=1,dens=20):
        """piece tournee ; orn(a,y) : relief ajoute au rayon"""
        r=profil(L,lisse);h=L[-1][0]-L[0][0];lg=sum(hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(L,L[1:]));rm=max(b for _,b in L);n=max(12,int(2*pi*rm*dens));m=max(6,int(lg*dens*1.3))
        def f(u,v):
            y,rr=r(v);a=2*pi*u;rr=rr+(orn(a,y) if orn else 0);return c[0]+rr*np.sin(a),c[1]+y,c[2]+rr*np.cos(a)
        return s.nappe(f,n,m,(lambda u,v:mat(2*pi*u,r(v)[0])) if callable(mat) else mat,(lambda u,v:t(2*pi*u,r(v)[0])) if callable(t) else t)
    def tube(s,pts,ray,mat,t=0.,dens=22,plat=1.):
        p=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(8,int(d[-1]*dens));q=np.stack([np.interp(np.linspace(0,d[-1],n),d,p[:,k]) for k in range(3)],1);q=np.stack([nd.gaussian_filter1d(q[:,k],n/60,mode='nearest') for k in range(3)],1);T=np.gradient(q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;A=np.cross(T,[0,0,1.]);l=np.linalg.norm(A,axis=1,keepdims=True);A=np.where(l>.2,A/np.maximum(l,1e-9),[[1.,0,0]]);B=np.cross(T,A)
        w=np.linspace(0,1,n);r=ray(w) if callable(ray) else np.full(n,ray);m=max(10,int(2*pi*r.max()*dens));a=np.linspace(0,2*pi,m)[:,None,None];N=np.cos(a)*A+np.sin(a)*B;P=q+r[:,None]*(np.cos(a)*A+np.sin(a)*B*plat);return s.ajoute(P,N,mat,t(w)[None,:] if callable(t) else t)
    def boule(s,c,r,mat,t=0.,dens=22):
        r=np.broadcast_to(r,3).astype(float);n=max(12,int(2*pi*r.max()*dens));a,b=np.meshgrid(np.linspace(0,2*pi,n),np.linspace(-pi/2,pi/2,n//2+2));N=np.stack([np.cos(b)*np.sin(a),np.sin(b),np.cos(b)*np.cos(a)],-1);P=N*r+np.array(c);N=N/r;N/=np.linalg.norm(N,axis=-1,keepdims=True);return s.ajoute(P,N,mat,t)
    def feuille(s,c,dr,lg,la,mat,creux=.25,arc=.5,face=(0,0,1),t=0.,lob=0):
        """feuille d'acanthe : nervure, bords ondules, bout recourbe"""
        d=np.array(dr,float);d/=np.linalg.norm(d);F=np.array(face,float);w=np.cross(d,F);w/=np.linalg.norm(w);F=np.cross(w,d);n=int(lg*24)+8;m=int(la*30)+8;c=np.array(c,float)
        def f(u,v):
            e=(u-.5)*2;b=np.sin(np.clip(v,0,1)**.7*pi)**.75*la/2*(1-lob*.35*np.abs(np.sin(v*pi*3.5)));x=e*b;z=creux*(np.abs(e)**1.4)*la*.5+arc*lg*.35*v**2.2;P=c+d*(v*lg)[...,None]+w*x[...,None]+F*z[...,None];return P[...,0],P[...,1],P[...,2]
        return s.nappe(f,m,n,mat,lambda u,v:t-2.2*np.exp(-((u-.5)/.05)**2)+.7*np.cos((np.abs(u-.5)*5-v*7)*pi))
    def panneau(s,o,U,V,mat,rel=None,t=0.,dens=18):
        """plaque o + u.U + v.V ; rel(x,y) relief en unites, x et y en unites"""
        o,U,V=[np.array(a,float) for a in(o,U,V)];w,h=np.linalg.norm(U),np.linalg.norm(V);n=np.cross(U,V);n/=np.linalg.norm(n)
        def f(u,v): e=rel(u*w,v*h) if rel else 0*u;P=o+U*u[...,None]+V*v[...,None]+n*e[...,None];return P[...,0],P[...,1],P[...,2]
        return s.nappe(f,int(w*dens)+4,int(h*dens)+4,(lambda u,v:mat(u*w,v*h)) if callable(mat) else mat,(lambda u,v:t(u*w,v*h)) if callable(t) else t)
    def plus(s,o,ang=0,d=(0,0,0)):
        c,a=cos(ang),sin(ang);Q=np.array([[c,0,-a],[0,1,0],[a,0,c]])
        for P,N,M,T in zip(o.P,o.N,o.M,o.T): s.P.append(P@Q+np.array(d));s.N.append(N@Q);s.M.append(M);s.T.append(T)
        return s
    def vue(s,x0,x1,y0,y1,ang=0.,dessus=0,ao=1.,seuil=.42):
        """image RGBA vue de l'angle ang (0 : de face), ou de dessus (x vers la droite, z vers le bas)"""
        P=np.concatenate(s.P);N=np.concatenate(s.N);M=np.concatenate(s.M);T=np.concatenate(s.T);c,a=cos(ang),sin(ang)
        if dessus: X,Y,Z=P[:,0],-P[:,2],P[:,1];n=np.stack([N[:,0],-N[:,2],N[:,1]],1);y0,y1=-y1,-y0
        else: X,Y,Z=P[:,0]*c-P[:,2]*a,P[:,1],P[:,0]*a+P[:,2]*c;n=np.stack([N[:,0]*c-N[:,2]*a,N[:,1],N[:,0]*a+N[:,2]*c],1)
        n=np.where(n[:,2:]<0,-n,n);q=K*S;W,H=int(round((x1-x0)*K))*S,int(round((y1-y0)*K))*S;D=np.full(W*H,-1e9);I=np.full(W*H,-1)
        o=np.argsort(Z,kind='stable')
        for dx,dy in((0,0),(1,0),(0,1),(1,1)):
            i=((X-x0)*q-.5).astype(int)+dx;j=((y1-Y)*q-.5).astype(int)+dy;k=(i>=0)&(i<W)&(j>=0)&(j<H);k=k[o];ii=(j[o]*W+i[o])[k];zz=Z[o][k];D2=np.full(W*H,-1e9);I2=np.full(W*H,-1);D2[ii]=zz;I2[ii]=o[k];b=D2>D+(.02 if dx+dy else 0);D[b]=D2[b];I[b]=I2[b]
        D=D.reshape(H,W);I=I.reshape(H,W);ok=I>=0
        if not ok.any(): return np.zeros((H//S,W//S,4),'uint8')
        k=np.zeros((H,W));m=np.zeros((H,W),int);k[ok]=ton(n[I[ok]],np.array([0,0,1.]),M[I[ok]],T[I[ok]]);m[ok]=M[I[ok]]
        # ombre des creux : plus bas que ses voisins
        for sg,f in((5,1.5),(14,1.1)): w=nd.gaussian_filter(ok.astype(float),sg);z=nd.gaussian_filter(np.where(ok,D,0),sg)/np.maximum(w,1e-3);k-=np.where(ok&~E_[m],ao*f*np.clip((z-D)*1.5,-.35,2.),0)
        cel=lambda a:a.reshape(H//S,S,W//S,S).swapaxes(1,2).reshape(H//S,W//S,S*S);co=cel(ok);cm=np.where(co,cel(m),-1);ck=cel(k);A=co.mean(-1)>=seuil;out=np.zeros((H//S,W//S,4),'uint8');MM=np.zeros(A.shape,int);KK=np.zeros(A.shape)
        for y,x in zip(*np.where(A)): v=cm[y,x];g=np.bincount(v[v>=0]).argmax();MM[y,x]=g;KK[y,x]=ck[y,x][v==g].mean()
        return finir(KK,MM,A)
def finir(k,m,A):
    """contours plus nets, puis le ton exact de chaque matiere"""
    w=nd.uniform_filter(A.astype(float),3);b=nd.uniform_filter(np.where(A,k,0),3)/np.maximum(w,1e-3);k=k+.55*(k-b);out=np.zeros((*A.shape,4),'uint8');T13=np.stack([R[n] for n in NOMS]);i=np.clip(np.round(k),0,12).astype(int);out[...,:3]=T13[m,i];out[...,3]=255;out[~A]=0;return out
def profil(L,lisse=1):
    """L : [(y, rayon)] ; courbe douce, sauf entre deux points de meme hauteur"""
    L=np.array(L,float);d=np.r_[0,np.cumsum(np.maximum(np.hypot(*np.diff(L,axis=0).T),1e-3))];d/=d[-1]
    if lisse and len(L)>2: fy,fr=PchipInterpolator(d,L[:,0]),PchipInterpolator(d,L[:,1])
    else: fy,fr=(lambda v:np.interp(v,d,L[:,0])),(lambda v:np.interp(v,d,L[:,1]))
    g=lambda v:(fy(v),np.maximum(fr(v),0));g.d=d;return g
def pans(m,L,mat,n=8,c=(0,0,0),orn=None,t=0.,ph=.5,lisse=1,bas=0,haut=0,double=0,lum=0,decoupe=None,ang=0.,fin=1):
    """tour a n pans : chaque face porte la lumiere et le relief de la forme fine. mat(a,y,s), t(a,y,s) : s = avancee le long du profil. decoupe(a,s) : vrai la ou il y a de la matiere"""
    r=profil(L,lisse);P=lambda i,y,q:(c[0]+q*sin(2*pi*(i+ph)/n+ang),c[1]+y,c[2]+q*cos(2*pi*(i+ph)/n+ang))
    for j in range(len(L)-1):
        (y0,r0),(y1,r1)=L[j],L[j+1];l=hypot(y1-y0,r1-r0)
        if max(r0,r1)<.12: continue
        H=max(1,int(round(l*K)));W=max(2,int(round(2*max(r0,r1)*sin(pi/n)*K)));w,h=W*3,H*3;v=np.linspace(r.d[j],r.d[j+1],2*h+1)[1::2][::-1]
        for i in range(n):
            a0=2*pi*(i+ph)/n+ang;A=a0+(np.arange(w)+.5)/w*2*pi/n;AA,VV=np.meshgrid(A,v);e=1e-3
            def pt(a,s): y,q=r(s);q=q+(orn(a,y) if orn else 0);return np.stack([q*np.sin(a),y+0*a,q*np.cos(a)],-1)
            Na=pt(AA+.012,VV)-pt(AA-.012,VV);Nv=pt(AA,np.clip(VV+e,0,1))-pt(AA,np.clip(VV-e,0,1));N=np.cross(Na,Nv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;am=a0+pi/n;V=np.array([sin(am),.22,cos(am)]);V/=np.linalg.norm(V);Y,_=r(VV);mm=mat(AA,Y,VV) if callable(mat) else ID[mat];mm=np.broadcast_to(mm,AA.shape);k=ton(N,V,mm,t(AA,Y,VV) if callable(t) else t)
            q_=r(np.clip(v,0,1))[1];g=r(np.clip(v+.03,0,1))[1]+r(np.clip(v-.03,0,1))[1]-2*q_;k=k-np.where(E_[mm],0,np.clip(g*5,-.8,2.4)[:,None])
            cel=lambda a:a.reshape(H,3,W,3).swapaxes(1,2).reshape(H,W,9);cm=cel(mm);ck=cel(k);G=np.zeros((H,W),int);Q=np.zeros((H,W))
            for y in range(H):
                for x in range(W): g_=np.bincount(cm[y,x]).argmax();G[y,x]=g_;Q[y,x]=ck[y,x][cm[y,x]==g_].mean()
            B=np.ones((H,W),bool) if decoupe is None else cel(decoupe(AA,VV)).mean(-1)>.5
            if not B.any(): continue
            im=finir(Q,G,B);f=[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)];m.f.append((np.array(f,float),im,np.array([(0,1),(1,1),(1,0),(0,0)],float),(5 if lum or decoupe else 1) if double or decoupe is not None else 3 if lum else 0))
    for on,(y,q),s in((bas,L[0],-1),(haut,L[-1],1)):
        if not on or q<.15: continue
        mt=on if isinstance(on,str) else mat if isinstance(mat,str) else 'or';w=max(2,int(2*q*K));yy,xx=np.mgrid[:w,:w];o=np.hypot(xx-w/2+.5,yy-w/2+.5)/(w/2);k=(8.4 if s>0 else 2.6)-1.2*(o>.82)+.5*np.cos(o*9);im=finir(k,np.full((w,w),ID[mt]),np.ones((w,w),bool))
        for i in range(0,n//2-1):
            f=[P(i,y,q),P(i+1,y,q),P(n-2-i,y,q),P(n-1-i,y,q)];f=f if s>0 else f[::-1];uv=np.array([((p[0]-c[0])/(2*q)+.5,(p[2]-c[2])/(2*q)+.5) for p in f]);m.f.append((np.array(f,float),im,np.clip(uv,0,1),0))
def plaque(m,im,o,U,V,d=5):
    o,U,V=[np.array(a,float) for a in(o,U,V)];m.f.append((np.array([o,o+U,o+U+V,o+V]),im,np.array([(0,1),(1,1),(1,0),(0,0)],float),d))
def rogner(im,x0,y0):
    """enleve le vide autour ; renvoie l'image et sa place"""
    a=im[...,3]>0;ys=np.where(a.any(1))[0];xs=np.where(a.any(0))[0];H=im.shape[0];return im[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1],x0+xs[0]/K,y0+(H-1-ys[-1])/K,(xs[-1]-xs[0]+1)/K,(ys[-1]-ys[0]+1)/K
def croise(m,sc,R_,y0,y1,ang=pi/4,sc2=None,c=(0,0,0),**k):
    """deux plans croises, chacun avec sa propre vue"""
    for s_,a in((sc,ang),(sc2 or sc,ang+pi/2)):
        im,x,y,w,h=rogner(s_.vue(-R_,R_,y0,y1,a,**k),-R_,y0);d=np.array([cos(a),0,-sin(a)]);plaque(m,im,np.array(c)+d*x+np.array([0,y,0]),d*w,(0,h,0))
def boite(m,sc,x0,y0,z0,x1,y1,z1,sans='d'):
    """une boite dont chaque face est une vue de la forme fine"""
    F=dict(f=(0,x0,x1,(x0,y0,z1),(x1-x0,0,0)),r=(pi/2,-z1,-z0,(x1,y0,z1),(0,0,z0-z1)),b=(pi,-x1,-x0,(x1,y0,z0),(x0-x1,0,0)),l=(-pi/2,z0,z1,(x0,y0,z0),(0,0,z1-z0)))
    for n,(a,u0,u1,o,U) in F.items():
        if n not in sans: plaque(m,sc.vue(u0,u1,y0,y1,a),o,U,(0,y1-y0,0),0)
    if 'u' not in sans: plaque(m,sc.vue(x0,x1,z0,z1,dessus=1),(x0,y1,z1),(x1-x0,0,0),(0,0,z0-z1),0)
