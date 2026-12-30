"""Petits objets cuits (cuire.py) : livres, papiers, the, fioles, curiosites, et ce qui remplit les meubles."""
import numpy as np
from math import *
from mb import M
from cuire import *
from lu import godrons,perles
g01=lambda x,w:np.exp(-(x/w)**2)
def tr(m,sc,x0,x1,y0,y1,z=0.,ang=0.,d=5):
    """une vue plate, dans le plan tourne de ang, a z du centre"""
    im,x,y,w,h=rogner(sc.vue(x0,x1,y0,y1,ang),x0,y0);D=np.array([cos(ang),0,-sin(ang)]);n=np.array([sin(ang),0,cos(ang)]);plaque(m,im,D*x+n*z+np.array([0,y,0]),D*w,(0,h,0),d)
def couche(m,sc,x0,x1,z0,z1,y=.08,a=0.,c=(0,0)):
    """une vue de dessus, posee a plat"""
    im=sc.vue(x0,x1,z0,z1,dessus=1);C,s=cos(a),sin(a);P=lambda X,Z:(c[0]+X*C+Z*s,y,c[1]-X*s+Z*C);o=np.array(P(x0,z1));plaque(m,im,o,np.array(P(x1,z1))-o,np.array(P(x0,z0))-o)
# ---------------------------------------------------------------- papier
def page(w,h,g,sorte='texte'):
    """image d'une page (gauche-droite, haut-bas) : texte, lettrine rouge, gravure ; papier jauni aux bords"""
    W,H=int(round(w*K)),int(round(h*K));r=np.random.default_rng(g);y,x=np.mgrid[:H,:W];k=10.6+r.normal(0,.28,(H,W))-1.5*np.exp(-np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))/1.3);mt=np.full((H,W),ID['lin']);b=2
    L=range(b+1,H-b,2)
    if sorte!='vide':
        for n,l in enumerate(L):
            e=W-b-(int(r.integers(2,W//2)) if n%5==4 else int(r.integers(0,2)));z=np.arange(b,e);k[l,z]-=3.+2.2*(r.random(len(z))>.35)-2.4*(r.random(len(z))>.86)
        if sorte in('lettrine','gravure'): k[b+1:b+6,b:b+5]=6.5+2*((x+y)%2)[b+1:b+6,b:b+5];mt[b+1:b+6,b:b+5]=ID['rouge'];k[b+2:b+5,b+2]=11;mt[b+2:b+5,b+2]=ID['or']
        if sorte=='gravure':
            y0=H-12;k[y0:H-2,b:W-b]=10.2;Y,X=(y[y0:H-2,b:W-b]-y0-4.5),(x[y0:H-2,b:W-b]-W/2+.5);o=np.hypot(X,Y);z=np.where(np.abs(o-4)<.6,5.,np.where((np.abs(X*Y)<.8)&(o<4),5.5,np.where((np.abs(np.abs(X)-np.abs(Y))<.6)&(o<3),7.,10.2)));k[y0:H-2,b:W-b]=z
    return finir(k,mt,np.ones((H,W),bool))
def livre_ouvert():
    m=M();s=Scene();s.panneau((-4.9,0,3.5),(9.8,0,0),(0,0,-7),'cuir',t=-.5);plaque(m,s.vue(-4.9,4.9,-3.5,3.5,dessus=1),(-4.9,.06,3.5),(9.8,0,0),(0,0,-7),0)
    for sg in(-1,1):
        im=page(4.5,6.4,40+sg,'lettrine' if sg<0 else 'gravure');A=[(0,.75),(.7,1.32),(1.9,1.45),(3.3,1.1),(4.5,.55)];W=im.shape[1]
        for (a,ya),(b,yb) in zip(A,A[1:]):
            n0,n1=int(round(a/4.5*W)),int(round(b/4.5*W));f=1.+.0*a;pc=im[:,n0:n1] if sg>0 else im[:,W-n1:W-n0];pc=pc.copy()
            if a==0: pc[...,:3]=(pc[...,:3]*np.array([.86,.8,.72])).astype('uint8')
            if sg>0: plaque(m,pc,(a,ya,3.2),(b-a,yb-ya,0),(0,0,-6.4),0)
            else: plaque(m,pc,(-b,yb,3.2),(b-a,ya-yb,0),(0,0,-6.4),0)
            for z in(3.2,-3.2):
                h=int(4);w=max(1,n1-n0);t=finir(np.tile(np.array([[9.6],[7.4],[9.2],[6.]]),(1,w)),np.full((4,w),ID['lin']),np.ones((4,w),bool));q=[(sg*a,.1,z),(sg*b,.1,z),(sg*b,yb,z),(sg*a,ya,z)];q=q if sg*z>0 else [q[1],q[0],q[3],q[2]];m.f.append((np.array(q,float),t,np.array([(0,1),(1,1),(1,0),(0,0)],float),0))
        t=finir(np.tile(np.array([[8.6],[6.8]]),(1,26)),np.full((2,26),ID['lin']),np.ones((2,26),bool));q=[(sg*4.5,.1,3.2*sg),(sg*4.5,.1,-3.2*sg),(sg*4.5,.55,-3.2*sg),(sg*4.5,.55,3.2*sg)];m.f.append((np.array(q,float),t,np.array([(0,1),(1,1),(1,0),(0,0)],float),0))
    r=Scene();r.tube([(0,0,-3.3),(.25,0,0),(-.15,0,2.4),(.5,0,4.6)],.32,'rouge',plat=.3);im=r.vue(-1,1,-3.4,4.8,dessus=1);plaque(m,im,(-1,1.02,4.8),(2,-.7,0) if 0 else (2,0,0),(0,0,-8.2));return m
def reliure(m,y,w,h,d,mat,a=0.,x=0,z=0,g=0,use=1.):
    """livre ferme : plats de cuir dores au fer, dos arrondi a nerfs, tranches"""
    c,s_=cos(a),sin(a);T=lambda p:(x+p[0]*c+p[2]*s_,y+p[1],z-p[0]*s_+p[2]*c);V=lambda p:(p[0]*c+p[2]*s_,p[1],-p[0]*s_+p[2]*c);W,D=w/2,d/2;r=np.random.default_rng(g);H_,W_=int(round(d*K)),int(round(w*K));yy,xx=np.mgrid[:H_,:W_];X=(xx+.5)/K-W;Z=(yy+.5)/K-D;e=np.minimum(W-np.abs(X),D-np.abs(Z));k=6.2+nd.gaussian_filter(r.normal(0,3.2,(H_,W_)),1.)+.9*(-X/W-Z/D)*.5;mm=np.full((H_,W_),ID[mat])
    k-=2.*g01(e-.62,.13);or_=(np.abs(e-.88)<.14);co=(np.abs(np.hypot(W-np.abs(X)-.9,D-np.abs(Z)-.9)-.75)<.16)&(e>.9);o=np.hypot(X*1.25,Z);me=(np.abs(o-1.25)<.16)|((o<1.)&(np.abs(np.cos(np.arctan2(Z,X)*[2,3,4][g%3])*.95-o)<.24))|(o<.22);q=or_|co|me;mm[q]=ID['or'];k[q]=8.6+1.4*np.sin(X*2+Z*3)[q]-2.8*(r.random((H_,W_))>.86*1.)[q]*use;k[(e<.3)&(r.random((H_,W_))>.5)]+=2.4*use;k[-1]-=1.6;k[0]+=1.2;im=finir(k,mm,np.ones((H_,W_),bool))
    pl=lambda im,o,U,Vv:plaque(m,im,T(o),V(U),V(Vv),0);pl(im,(-W,h,D),(w,0,0),(0,0,-d));ep=.24;tc=lambda n,v:finir(np.full((1,n),v),np.full((1,n),ID[mat]),np.ones((1,n),bool))
    for y0 in(0,h-ep): pl(tc(W_,5.),(-W,y0,D),(w,0,0),(0,ep,0));pl(tc(H_,4.),(W,y0,D),(0,0,-d),(0,ep,0));pl(tc(W_,3.4),(W,y0,-D),(-w,0,0),(0,ep,0))
    ga=finir(np.full((4,4),3.2),np.full((4,4),ID[mat]),np.ones((4,4),bool));pl(ga,(-W,ep,D),(w,0,0),(0,0,-d));pl(ga,(-W,h-ep,-D),(w,0,0),(0,0,d));pl(ga,(-W,0,-D),(w,0,0),(0,0,d))
    n=max(2,int(round((h-2*ep)*K)))
    def tranche(l): t=r.normal(0,.7,(n,l));t=nd.gaussian_filter1d(t,3,axis=1)*2+9.2-1.7*(np.arange(n)%2)[:,None];t[0]-=2.6;return finir(t,np.full((n,l),ID['lin']),np.ones((n,l),bool))
    i=.22;pl(tranche(W_),(-W,ep,D-i),(w-i,0,0),(0,h-2*ep,0));pl(tranche(H_),(W-i,ep,D),(0,0,-d),(0,h-2*ep,0));pl(tranche(W_),(W-i,ep,-D+i),(-w+i,0,0),(0,h-2*ep,0))
    # dos arrondi, trois pans : nerfs, piece de titre, fleurons
    N=3;P=[(-W-.42*sin(pi*j/N),h/2-h/2*cos(pi*j/N)) for j in range(N+1)];nf=(.13,.31,.5,.69,.87)
    for j in range(N):
        (xa,ya),(xb,yb)=P[j],P[j+1];l=hypot(xb-xa,yb-ya);n=max(2,int(round(l*K)));u=(np.arange(H_)+.5)/H_;v=(j+(np.arange(n)[::-1]+.5)/n)/N;U_,V_=np.meshgrid(u,v);k=4.2+2.9*np.sin(pi*(V_*.8+.12))+.7*V_;mm=np.full((n,H_),ID[mat])
        for f in nf: k+=2.6*g01((U_-f)*d,.13)-1.6*g01((U_-f)*d-.3,.13);gd=np.abs(np.abs((U_-f)*d)-.34)<.13;mm[gd]=ID['or'];k[gd]=8.4
        ti=(U_>.33)&(U_<.48);mm[ti]=ID['rouge' if mat!='rouge' else 'vert'];k[ti]-=.4;ln=ti&(np.abs((U_-.405)*d)<.4)&(V_>.3)&(V_<.7);mm[ln]=ID['or'];k[ln]=9.;im=finir(k,mm,np.ones((n,H_),bool));pl(im,(xa,ya,-D),(0,0,d),(xb-xa,yb-ya,0))
def un_livre(mat,g): m=M();reliure(m,0,4.9,1.55,6.5,mat,g=g);return m
def livres_travers(): m=M();reliure(m,0,5.6,1.7,7.2,'cuir',.22,g=1);reliure(m,1.7,5.1,1.25,6.6,'vert',-.3,.2,.1,2);reliure(m,2.95,4.4,1.5,5.8,'rouge',.62,-.2,.1,3);return m
def journal():
    m=M();r=np.random.default_rng(3);W,H=38,28;y,x=np.mgrid[:H,:W];k=9.4+nd.gaussian_filter(r.normal(0,1.6,(H,W)),1.2);mt=np.full((H,W),ID['lin']);k[2:5,5:W-5]=3.2+1.4*((x*3+y)%5==0)[2:5,5:W-5];k[2:5,[9,14,18,23,28]]=9.4;k[6,2:W-2]=5
    for c in range(4):
        x0=2+c*9
        for l in range(8,H-2,2):
            if c in(1,2) and 9<l<20: continue
            e=x0+8-int(r.integers(0,3)*(r.random()>.6));k[l,x0:e]-=2.4+2*(r.random(e-x0)>.4)
    Y,X=np.mgrid[-5:5,-8.5:8.5];o=np.hypot(X/1.25,Y+.5);z=np.full(X.shape,7.6)-1.4*((X+Y)%2==0);z[(np.abs(X)<6)&(Y>1)]=4.2;z[(np.abs(X+3)<1.1)&(Y>-3)]=3.6;z[(np.abs(X-2.5)<1.6)&(Y>-1.5)]=5;z[(np.abs(X-2.5)<2.4-(1.5-Y)*0-np.abs(Y+2))&(Y<-1.)]=3.2;z[np.hypot(X-6,Y+3.5)<1.3]=10.5;k[10:20,11:28]=z;k[[9,20],11:28]=4
    k[:,W//2]-=1.3;k[:,W//2+1]+=.8;k[H//2]-=.6;im=finir(k,mt,np.ones((H,W),bool));a=.3;C,s=cos(a),sin(a);P=lambda X,Y,Z:np.array((X*C+Z*s,Y,-X*s+Z*C))
    for sg,(x0,x1,ya,yb) in((-1,(-4.75,0,.12,.42)),(1,(0,4.75,.42,.14))): o=P(x0,ya,3.5);plaque(m,im[:,:W//2] if sg<0 else im[:,W//2:],o,P(x1,yb,3.5)-o,P(x0,ya,-3.5)-o)
    plaque(m,page(9.,6.6,8),P(-4.2,.05,3.7),P(4.8,.05,3.2)-P(-4.2,.05,3.7),P(-4.6,.05,-2.9)-P(-4.2,.05,3.7));return m
def lettres():
    m=M();im=page(4.4,6.2,21,'lettrine');C=lambda a,x,z:(lambda X,Z:np.array((x+X*cos(a)+Z*sin(a),0,z-X*sin(a)+Z*cos(a))))
    def pose(im,w,h,a,x,z,y): f=C(a,x,z);o=f(-w/2,h/2)+[0,y,0];plaque(m,im,o,f(w/2,h/2)-f(-w/2,h/2),f(-w/2,-h/2)-f(-w/2,h/2))
    pose(page(4.6,6.,22),4.6,6.,-1.05,.5,1.3,.04)
    # une feuille gardee pliee : deux volets releves
    f=C(.42,-1.9,.5)
    for (z0,y0),(z1,y1),(a,b) in(((3.1,.55),(1.03,.1),(16,25)),((1.03,.1),(-1.03,.1),(8,16)),((-1.03,.1),(-3.1,.7),(0,8))): o=f(-2.2,z0)+[0,y0,0];plaque(m,im[a:b],o,f(2.2,z0)-f(-2.2,z0),f(-2.2,z1)+[0,y1,0]-o)
    W,H=21,15;y,x=np.mgrid[:H,:W];X=x-10;Y=y-7;k=10.2+.3*np.sin(x*3+y);mt=np.full((H,W),ID['lin']);ra=8.6-np.abs(X)*.86;k[np.abs(y-ra)<.6]=6.6;k[(y<ra)]+=.7;lo=np.abs(X)<(y-6.5)*1.3-2.2;k[(np.abs(np.abs(X)-((y-5.)*1.28))<.7)&(y>ra)]=8.2;k[[0,-1]]-=1.2;k[:,[0,-1]]-=1.2;o=np.hypot(X,Y-1);k=np.where(o<2.7,5.6+1.6*(-X-Y+1)/3-1.6*(np.abs(o-1.7)<.45),k);mt[o<2.7]=ID['rouge'];pose(finir(k,mt,np.ones((H,W),bool)),5.25,3.75,-.3,2.2,-1.1,.16);return m
def rouleaux():
    m=M()
    for i,(x,z,a,L,y,q) in enumerate(((-1.45,.4,.16,7.4,0,1.02),(1.05,-.2,-.12,6.6,0,.95),(-.15,.2,.42,7,1.62,.9))):
        n=8;C,s=cos(a),sin(a);P=lambda e,t,r_:np.array((x+r_*sin(t)*C+e*s,y+q+r_*cos(t),z-r_*sin(t)*s+e*C));W=int(L*K);r=np.random.default_rng(i)
        for k_ in range(n):
            t0,t1=2*pi*k_/n,2*pi*(k_+1)/n;tm=(t0+t1)/2;w=max(2,int(round(2*q*sin(pi/n)*K)));u=np.arange(W)/K-L/2;N=np.array([sin(tm)*C,cos(tm),-sin(tm)*s]);k=np.full((w,W),float(ton(N,N,np.array(ID['lin']),1.)))+r.normal(0,.25,(w,W));k[:,(np.abs(np.abs(u)-L/2+.2)<.25)]-=1.6;mt=np.full((w,W),ID['lin']);ru=np.abs(u-.6*(i-1))<.42;mt[:,ru]=ID['rouge'];k[:,ru]-=2.6
            if k_ in(1,2): se=np.hypot(u-.6*(i-1),0)<.8;mt[:,se]=ID['rouge'];k[:,se]+=2.2
            f=[P(-L/2,t0,q),P(L/2,t0,q),P(L/2,t1,q),P(-L/2,t1,q)][::-1];m.f.append((np.array(f),finir(k,mt,np.ones((w,W),bool)),np.array([(0,1),(1,1),(1,0),(0,0)],float),0))
        w=int(2*q*K)+1;yy,xx=np.mgrid[:w,:w];X=(xx-w/2+.5)/K;Y=(w/2-.5-yy)/K;o=np.hypot(X,Y);an=np.arctan2(Y,X);sp=np.abs(((o-an/(2*pi)*.62)%.62)-.31)<.13;im=finir(np.where(sp,6.4,9.6)-1.4*(o<.2),np.full((w,w),ID['lin']),np.ones((w,w),bool))
        for e in(-1,1):
            p=[P(e*L/2,2*pi*(j)/n,q) for j in range(n)];uv=[(.5+.5*sin(2*pi*j/n),.5-.5*cos(2*pi*j/n)) for j in range(n)]
            for j in range(3): I=(j,j+1,n-2-j,n-1-j);I=I if e>0 else I[::-1];m.f.append((np.array([p[b] for b in I][::-1]),im,np.array([uv[b] for b in I][::-1]),1))
    return m
# ---------------------------------------------------------------- the
def semis(a,y,cy,dens=5,h=.75,ph=0.):
    """guirlande peinte : fleurs bleues, coeur d'or, feuilles ; renvoie matiere (ou -1) et ton"""
    u=((a+ph)*dens/(2*pi))%1-.5;x=u*2*pi/dens*2.2;Y=y-cy;o=np.hypot(x,Y);an=np.arctan2(Y,x);fl=o<.5*h*(.78+.22*np.cos(an*5));f2=np.hypot((np.abs(x)-1.02*h),Y+.12)<.2*h;ti=np.abs(Y+.22*np.sin(x*3.2))<.085;fe=(np.hypot((np.abs(x)-.75*h),(Y-.32)*1.7)<.27*h);return np.where(o<.16*h,ID['or'],np.where(fl|f2,ID['bleu_four'],np.where(fe,ID['feuille'],np.where(ti,ID['feuille'],-1)))),np.where(o<.16*h,2.,np.where(fl,-1.2+2*o,-.4))
def decor(L,bandes=(),cy=None,base='porcelaine',**k):
    def mat(a,y,s=0):
        r=np.full(np.broadcast(a,y).shape,ID[base])
        if cy is not None: q=semis(a,y,cy,**k)[0];r=np.where(q>=0,q,r)
        for b,w in bandes: r=np.where(np.abs(y-b)<w,ID['or'],r)
        return r
    def t(a,y,s=0): return np.where(semis(a,y,cy,**k)[0]>=0,semis(a,y,cy,**k)[1],0.) if cy is not None else 0*a
    return mat,t
def anse(m,pts,r,mat,ang=0.,z=0,b=6): s=Scene();s.tube(pts,r,mat);tr(m,s,-b,b,-.5,b+3,z,ang)
def tasse():
    m=M();ma,t=decor(None,((.62,.13),),.4,dens=7,h=.4);pans(m,[(0,1.2),(.18,1.5),(.7,2.55)],ma,8,orn=lambda a,y:.1*np.cos(a*8)*y,t=t,bas='porcelaine');pans(m,[(.7,2.55),(.35,1.6),(.3,.3)],ma,8,t=lambda a,y,s:.8+0*a,lisse=0)
    ma,t=decor(None,((2.28,.1),(.62,.08)),1.55,dens=4,h=.72);pans(m,[(.32,.75),(.6,.72),(1.,1.12),(1.6,1.42),(2.4,1.62)],ma,8,orn=lambda a,y:.07*np.cos(a*8)*np.clip(y-1,0,1),t=t);pans(m,[(2.4,1.6),(2.4,1.42),(2.05,1.32)],'porcelaine',8,t=.5,lisse=0)
    w=12;yy,xx=np.mgrid[:w,:w];o=np.hypot(xx-5.5,yy-5.5)/6;im=finir(np.where(o>.8,8.8,5.4+1.6*g01(xx-3.6,1.5)*g01(yy-3.6,1.3)),np.full((w,w),ID['the']),np.ones((w,w),bool));P=[(1.33*sin(2*pi*(i+.5)/8),2.06,1.33*cos(2*pi*(i+.5)/8)) for i in range(8)]
    for i in range(3): f=[P[i],P[i+1],P[6-i],P[7-i]];m.f.append((np.array(f),im,np.array([(p[0]/2.66+.5,p[2]/2.66+.5) for p in f]),0))
    anse(m,[(1.35,2.15,0),(2.1,2.45,0),(2.65,1.95,0),(2.3,1.25,0),(1.15,.95,0)],.17,'or',.0);s=Scene();s.boule((0,0,2.),(.42,.12,.62),'argent');s.tube([(0,0,1.4),(.1,0,-.2),(0,0,-1.9)],lambda w:.11+.08*(w>.8),'argent');couche(m,s,-1,1,-2.2,2.8,.74,1.25,(-1.7,1.05));return m
def theiere():
    m=M();L=[(0,1.75),(.35,1.9),(.6,1.5),(1.4,2.75),(2.6,3.1),(3.7,2.6),(4.35,1.7)];ma,t=decor(L,((.35,.12),(4.2,.14),(.75,.07)),2.5,dens=5,h=1.05);ob=lambda a,y:.13*np.abs(np.cos(a*4))*np.clip((y-.7)*2,0,1)*np.clip((4.2-y)*2,0,1);pans(m,L,ma,8,orn=ob,t=t,bas='porcelaine');ma,t=decor(None,((4.45,.1),(5.,.07)),None);pans(m,[(4.35,1.75),(4.7,1.55),(5.15,.75),(5.3,.35),(5.55,.62),(5.85,.55),(6.15,.1)],lambda a,y,s:np.where((y>5.2)|(y<4.52),ID['or'],ID['porcelaine']),8,orn=lambda a,y:.06*np.cos(a*8)*(y<5.1))
    s=Scene();s.tube([(-2.3,1.5,0),(-3.5,1.55,0),(-4.05,2.6,0),(-4.4,3.7,0),(-5.25,4.35,0)],lambda w:.62-.32*w,'porcelaine');s.tour([(0,.3),(.2,.4),(.35,.36)],'or',(-5.3,4.2,0));s.feuille((-2.6,1.2,.5),(-1,.45,0),1.8,1.1,'or',t=.3);s.tube([(2.3,3.8,0),(3.6,4.7,0),(4.7,4.2,0),(4.65,2.9,0),(3.7,1.7,0),(2.5,1.35,0)],lambda w:.28+.06*np.sin(w*pi),'porcelaine');s.feuille((3.2,4.5,.15),(1,.35,0),1.5,.8,'or',arc=-.4);s.boule((4.75,3.5,0),.28,'or');tr(m,s,-6.2,6.2,0,6);return m
def biscuits():
    """petite assiette montee, madeleines"""
    m=M();ma,t=decor(None,((1.72,.1),),1.45,dens=9,h=.38);pans(m,[(0,1.7),(.25,1.65),(.55,.75),(1.,.6),(1.2,1.2),(1.75,3.2)],ma,8,orn=lambda a,y:.12*np.abs(np.cos(a*8))*(y>1.2),t=t,bas='porcelaine');pans(m,[(1.75,3.2),(1.45,2.4),(1.4,.3)],ma,8,t=lambda a,y,s:.6+0*a,lisse=0)
    def mad(x,y,z,a,bosse=0):
        s=Scene();f=lambda u,v:((u-.5)*2.1*(.55+.45*np.sin(np.clip(v,.02,1)**.8*pi*.72)),.72*np.sqrt(np.maximum(0,1-((u-.5)*2)**2))*np.sin(np.clip(v,.03,.97)*pi)**.6,(v-.5)*3.);s.nappe(f,70,90,'biscuit',lambda u,v:-1.7*np.abs(np.sin((u-.5)*13))+1.-1.4*(np.abs(v-.5)>.43));im=s.vue(-1.15,1.15,-1.6,1.6,dessus=1);C,q=cos(a),sin(a);P=lambda X,Y,Z:np.array((x+X*C+Z*q,y+Y,z-X*q+Z*C));h=.85
        G=[(-1.15,.0),(-.62,h),(.62,h),(1.15,0)];w=im.shape[1]
        for (xa,ya),(xb,yb) in zip(G,G[1:]): n0,n1=int((xa+1.15)/2.3*w),int(round((xb+1.15)/2.3*w));o=P(xa,ya,1.6);plaque(m,im[:,n0:max(n1,n0+1)],o,P(xb,yb,1.6)-o,P(xa,ya,-1.6)-o,1)
    mad(-1.15,1.5,.5,.5);mad(1.15,1.5,.35,-.35);mad(.05,1.5,-1.35,1.5);mad(0,2.2,.25,.95);return m
# ---------------------------------------------------------------- fioles et outils
def fiole(verre,g):
    m=M();L=[[(0,1.5),(.25,1.65),(2.5,1.6),(3.1,1.2),(3.5,.62),(4.5,.58),(4.62,.82),(4.85,.8)],[(0,1.1),(.35,1.75),(1.3,2.15),(2.3,1.75),(3.1,.75),(4.9,.55),(5.05,.8),(5.3,.76)],[(0,1.55),(.3,1.6),(3.6,1.3),(4.1,.62),(4.7,.6),(4.85,.85),(5.05,.82)]][g];H=L[-1][0];niv=[2.3,1.9,2.9][g];n=[8,8,6][g]
    def t(a,y,s): u=(a%(2*pi));re=3.4*g01(((u-5.5+pi)%(2*pi))-pi,.16)*(y<H*.72)+1.6*g01(((u-2.6+pi)%(2*pi))-pi,.1);return np.where(y<niv,-2.4+1.1*np.cos(a*3+y),1.4)+2.4*g01(y-niv,.12)+re*.8-1.2*(y<.3)
    mat=lambda a,y,s:np.where(y>H-.42,ID[verre],ID[verre]);pans(m,L,mat,n,orn=(lambda a,y:.1*np.abs(np.cos(a*4))*(y<2.4)) if g==0 else None,t=t,bas=verre)
    if g==1: pans(m,[(H-.05,.6),(H+.35,.72),(H+.7,.62),(H+1.,.25)],'rouge',6,t=1.,haut=0);s=Scene();s.tube([(.55,H+.1,.3),(.85,H-.8,.5),(.75,H-1.5,.55)],.12,'rouge');tr(m,s,0,1.4,2.5,6,.62)
    else: pans(m,[(H-.1,.5),(H+.55,.58),(H+.75,.5)],'bois',6,t=lambda a,y,s:1.5+1.2*np.sin(a*9+y*7),haut='bois')
    if g!=1:
        w,h=(1.9,1.35);W,H_=int(w*K),int(h*K)+1;y,x=np.mgrid[:H_,:W];k=9.8-.0*x;k[0]=k[-1]=8.;k[2,1:W-1]=4.6;k[3:4,2:W-2]=7.;im=finir(k,np.full((H_,W),ID['lin']),np.ones((H_,W),bool));r_=np.interp(1.2,[q[0] for q in L],[q[1] for q in L])*cos(pi/n)+.07
        if n==6: plaque(m,im,(-w/2,.7,r_+.02),(w,0,0),(0,h,-.12),0)
        else: plaque(m,im,(-w/2+.35,.65,r_+.05),(w*.72,0,0),(0,h,0),0)
    return m
def mortier():
    m=M();ma=lambda a,y,s:ID['pierre']+0*a.astype(int);T_=lambda a,y,s:.9*np.sin(a*7+y*3.1)*np.sin(a*3-y*5)-1.2*(np.abs(y-3.15)<.1);pans(m,[(0,2.),(.45,2.),(.8,1.35),(1.2,1.4),(2.6,2.25),(3.3,2.45),(3.7,2.5)],ma,8,t=T_,bas='pierre');pans(m,[(3.7,2.5),(3.7,2.1),(2.9,1.7),(2.7,.3)],'pierre',8,t=-1.2,lisse=0);s=Scene();s.tube([(-.2,2.6,0),(1.1,4.6,0),(2.2,6.2,0)],lambda w:.62-.34*np.sin(w*pi*.8)+.12*w,'pierre',t=1.2);s.boule((2.3,6.35,0),.48,'pierre',1.2);tr(m,s,-2,4,2.5,7.2,0,.5);tr(m,s,-2,4,2.5,7.2,0,.5+.01) if 0 else None;return m
def loupe():
    m=M();s=Scene();a=np.linspace(0,2*pi,60);s.tube([(1.85*cos(q),0,-2.2+1.85*sin(q)) for q in a],.26,'or');s.tube([(0,0,-.35),(0,0,.5)],.2,'or');s.boule((0,0,.55),.36,'or');s.tube([(0,0,.6),(0,0,1.6),(0,0,3.4),(0,0,4.3)],lambda w:.3+.24*np.sin(w*pi)**1.5,'bois',t=.8);s.boule((0,0,4.35),.34,'or');s.panneau((-1.8,-.1,-.4),(3.6,0,0),(0,0,-3.6),lambda x,y:np.where(np.hypot(x-1.8,y-1.8)<1.75,ID['verre'],ID['verre']),t=lambda x,y:2.6*g01(x+y-2.4,.32)+1.4*g01(x+y-3.2,.14)-.6)
    im=s.vue(-2.2,2.2,-4.2,4.8,dessus=1);H,W=im.shape[:2];y,x=np.mgrid[:H,:W];X=(x+.5)/K-2.2;Z=(y+.5)/K-4.2;im[(Z<-.45)&(np.hypot(X,Z+2.2)>2.15)]=0;C,q=cos(.7),sin(.7);P=lambda X,Z:np.array((X*C+Z*q,.3,-X*q+Z*C));plaque(m,im,P(-2.2,4.8),P(2.2,4.8)-P(-2.2,4.8),P(-2.2,-4.2)-P(-2.2,4.8));return m
def lunettes():
    m=M();s=Scene()
    for g in(-1,1): s.tube([(g*1.35+1.08*cos(q),1.25+.98*sin(q),0) for q in np.linspace(0,2*pi,50)],.15,'or');s.boule((g*2.5,1.55,0),.2,'or');s.panneau((g*1.35-1,.3,-.1),(2,0,0),(0,1.9,0),'verre',t=lambda x,y:2.5*g01(x-y+.1,.25)-1.)
    s.tube([(-.32,1.45,0),(-.15,1.75,0),(.15,1.75,0),(.32,1.45,0)],.14,'or');im=s.vue(-2.9,2.9,0,2.5);H,W=im.shape[:2];y,x=np.mgrid[:H,:W];X=np.abs((x+.5)/K-2.9);Y=2.5-(y+.5)/K;v=((X-1.35)/.95)**2+((Y-1.25)/.85)**2;im[(v>1.45)&(np.abs(Y-1.6)>.36)]=0;g_=np.abs(((X-1.35)-(Y-1.25))+.25)<.16;im[(v<.92)&~g_]=0;plaque(m,im,(-2.9,0,1.5),(5.8,0,0),(0,2.45,-.5))
    for g in(-1,1): b=Scene();b.tube([(0,1.7,-1.3),(0,1.6,1.2),(0,.7,2.2)],.13,'or');im,x,y,w,h=rogner(b.vue(-1.6,2.6,0,2.4,-pi/2),-1.6,0);plaque(m,im,(g*2.52,y,-(x)+0.) if 0 else (g*2.52,y,1.2-0),(-g*.5,0,-w),(0,h,0))
    return m
def montre():
    m=M();s=Scene();s.tour([(0,1.8),(.25,2.),(.5,1.95),(.6,1.6)],'or',lisse=0);s.panneau((-1.55,.62,1.55),(3.1,0,0),(0,0,-3.1),lambda x,y:np.where(np.hypot(x-1.55,y-1.55)<1.5,ID['lin'],ID['or']),t=lambda x,y:np.where(np.hypot(x-1.55,y-1.55)<1.5,2.6-5.5*((np.abs(np.hypot(x-1.55,y-1.55)-1.25)<.13)&(np.cos(np.arctan2(y-1.55,x-1.55)*12)>.2))-7*((np.abs(x-1.55)<.12)&(y>1.5)&(y<2.6))-7*((np.abs(y-1.55-(x-1.55)*.4)<.13)&(x>1.5)&(x<2.4)),0.));s.tube([(.45*cos(q),.3,-2.7+.45*sin(q)) for q in np.linspace(0,2*pi,30)],.14,'or');s.boule((0,.3,-2.15),.32,'or')
    r=[(.1,.2,-3.1),(1.6,.2,-3.9),(3.,.2,-3.),(2.7,.2,-1.2),(3.3,.2,.6),(2.6,.2,2.4)];d=np.linspace(0,1,17);p=np.array(r);t=np.linspace(0,1,len(r));q=np.stack([np.interp(d,t,p[:,i]) for i in range(3)],1)
    for i in range(16): s.boule((q[i]+q[i+1])/2,(.24,.1,.2) if i%2 else (.2,.1,.26),'or',t=1.4*(i%2)-.4)
    couche(m,s,-2.2,3.8,-4.4,2.8,.35,.35);return m
def sonnette():
    m=M();pans(m,[(0,2.25),(.3,2.3),(.55,1.95),(.8,1.9)],'bois',8,t=.6,bas=1,haut='bois');pans(m,[(.95,1.95),(1.15,1.98),(1.5,1.75),(2.2,1.35),(2.7,.75),(2.85,.3)],'or',8,orn=lambda a,y:.06*np.cos(a*12)*(y<1.4));pans(m,[(2.8,.28),(3.1,.24),(3.2,.55),(3.45,.6),(3.65,.35)],'or',6,haut=1);return m
def coffret_bijoux():
    """coffret de bois a ferrures ajourees et couvercle bombe"""
    m=M();s=Scene();W,D,H=2.9,1.95,2.3
    def rel(x,y): return .1*(np.abs(np.abs(x-W)-1.55)<.95)*(np.abs(y-1.15)<.72)
    fer=lambda x,y,w:(np.abs(np.abs(x-w)-(w-.32))<.3)|((np.abs(np.abs(x-w)-(w-.85))<.32)&(np.abs(y-1.2)<.16+.3*np.maximum(0,np.cos((np.abs(x-w)-(w-.85))*6))))|(y<.22)
    for a,w in((0,W),(pi/2,D),(pi,W),(-pi/2,D)): q=Scene();d=D if w==W else W;q.panneau((-w,0,d),(2*w,0,0),(0,H,0),lambda x,y,w=w:np.where(fer(x,y,w),ID['or'],ID['bois']),lambda x,y,w=w:.09*fer(x,y,w)-.08*(np.abs(np.abs(x-w)-w*.5)<w*.32)*(np.abs(y-1.2)<.7),lambda x,y,w=w:np.where(fer(x,y,w),1.6*((np.sin(x*9)*np.sin(y*9))>.5),1.1*np.sin(y*8+.4*np.sin(x*2))));s.plus(q,-a if 0 else a)
    for sg in(0,): s.tour([(0,.0),(.01,.0)],'or') if 0 else None
    R_=D;L_=2*W+.3;s.nappe(lambda u,v:((u-.5)*L_,H+.12+1.25*np.sin(v*pi)**.8,(R_+.12)*np.cos(v*pi)),140,120,lambda u,v:np.where((np.abs(np.abs(u-.5)-.33)<.055)|(np.abs(np.abs(u-.5)-.485)<.02)|(v<.06)|(v>.94),ID['or'],ID['bois']),lambda u,v:np.where((np.abs(np.abs(u-.5)-.33)<.055),1.5*(np.sin(v*40)>.6),1.*np.sin(v*22+np.sin(u*7))))
    for g in(-1,1): s.panneau((g*(W+.12),H,g*(R_+.1)),(0,0,-g*2*(R_+.1)),(0,1.4,0),lambda x,y:np.where(np.hypot((x-R_-.1)/(R_+.1),y/1.42)<1,ID['bois'],ID['bois']))
    s.panneau((-.62,1.35,D+.16),(1.24,0,0),(0,1.4,0),'or',lambda x,y:.1*(np.hypot(x-.62,y-.7)<.5),lambda x,y:-7*((np.abs(x-.62)<.12)&(y>.3)&(y<.75))-7*(np.hypot(x-.62,y-.8)<.2)+.6);s.tube([(-.9,3.72,0),(-.7,4.25,0),(.7,4.25,0),(.9,3.72,0)],.14,'or')
    # la forme legere : caisse, puis couvercle a quatre pans
    boite(m,s,-W-.12,0,-D-.16,W+.12,H+.12,D+.2,sans='du');im=s.vue(-W-.15,W+.15,-D-.15,D+.15,dessus=1);G=[(D+.15,H+.12),(D*.62,H+1.05),(-D*.62,H+1.05),(-D-.15,H+.12)];h=im.shape[0];fr=s.vue(-W-.15,W+.15,H+.12,H+1.05);bk=s.vue(-W-.15,W+.15,H+.12,H+1.05,pi)
    plaque(m,fr,(-W-.15,H+.12,G[0][0]),(2*W+.3,0,0),(0,.93,G[1][0]-G[0][0]),0);plaque(m,bk,(W+.15,H+.12,G[3][0]),(-2*W-.3,0,0),(0,.93,G[2][0]-G[3][0]),0);r0,r1=int((D+.15+G[2][0])*K),int((D+.15+G[1][0])*K);plaque(m,im[r0:r1],(-W-.15,H+1.05,G[1][0]),(2*W+.3,0,0),(0,0,G[2][0]-G[1][0]),0)
    for g in(-1,1): e=s.vue(-D-.15,D+.15,H+.12,H+1.05,g*pi/2);X=g*(W+.15);f=[(X,H+.12,g*(D+.15)),(X,H+.12,-g*(D+.15)),(X,H+1.05,-g*D*.62),(X,H+1.05,g*D*.62)];u=.5-.5*D*.62/(D+.15);m.f.append((np.array(f),e,np.array([(0,1),(1,1),(1-u,0),(u,0)]),0))
    q=Scene();q.tube([(-.9,0,0),(-.7,.55,0),(.7,.55,0),(.9,0,0)],.15,'or');im,x,y,w,h=rogner(q.vue(-1.2,1.2,-.2,.8),-1.2,-.2);plaque(m,im,(x,H+1.05,0),(w,0,0),(0,h,0));return m
def valise():
    """malle de cabine : cuir patine, coins de laiton, sangles a boucles, etiquettes"""
    m=M();s=Scene();W,H,D=5.4,6.8,2.;r=np.random.default_rng(5);tach=nd.gaussian_filter(r.normal(0,1,(140,220)),5);tach/=tach.std()
    sg=lambda x:np.abs(np.abs(x)-3.1)<.52
    def face(x,y,w,b=1):
        cn=(w-np.abs(x)+np.minimum(y,H-y)<1.15);k=np.where(cn,.6-1.8*(np.hypot(w-np.abs(x)-.42,np.minimum(y,H-y)-.42)<.15),.75*tach[np.clip((y*18).astype(int),0,139),np.clip(((x+w)*18).astype(int),0,219)]+.6);mm=np.where(cn,ID['or'],ID['cuir'])
        if b: q=sg(x);k=np.where(q&~cn,-2.4+2.6*(np.abs(np.abs(np.abs(x)-3.1)-.4)<.07)*(np.sin(y*14)>0),k);bo=q&(np.abs(y-4.3)<.62);mm=np.where(bo&((np.abs(np.abs(np.abs(x)-3.1)-.42)<.13)|(np.abs(np.abs(y-4.3)-.5)<.13)|(np.abs(y-4.3)<.08)),ID['or'],mm);k=np.where(mm==ID['or'],1.,k)
        jo=np.abs(y-4.95)<.09;k=np.where(jo&(mm==ID['cuir']),-4.,k);return mm,k
    for a,w,d in((0,W,D),(pi,W,D),(pi/2,D,W),(-pi/2,D,W)):
        q=Scene();b=w==W;q.panneau((-w,0,d),(2*w,0,0),(0,H,0),lambda x,y,w=w,b=b:face(x-w,y,w,b)[0],lambda x,y,w=w,b=b:.16*(sg(x-w) if b else 0*x)+.1*(w-np.abs(x-w)+np.minimum(y,H-y)<1.15)-.35*np.clip(.5-(w-np.abs(x-w)),0,1)-.35*np.clip(.5-np.minimum(y,H-y),0,1),lambda x,y,w=w,b=b:face(x-w,y,w,b)[1])
        if a==0:
            q.panneau((-1.7,1.,D+.12),(2.2,.25,0),(-.2,1.6,0),lambda x,y:np.where((np.abs(y-.8)<.28)&(np.abs(x-1.1)<.85),ID['rouge'],ID['lin']),t=lambda x,y:-3*((np.abs(x-1.1)>.98)|(np.abs(y-.8)>.68))-1.);q.panneau((.6,2.9,D+.12),(1.5,-.3,0),(.3,1.5,0),lambda x,y:np.where(np.hypot(x-.76,y-.76)<.72,ID['bleu'],ID['cuir']),t=lambda x,y:np.where(np.hypot(x-.76,y-.76)<.72,1.2+3*(np.abs(np.hypot(x-.76,y-.76)-.45)<.1),.5))
        s.plus(q,a)
    s.panneau((-W,H,D),(2*W,0,0),(0,0,-2*D),lambda x,y:np.where((np.minimum(x,2*W-x)+np.minimum(y,2*D-y)<1.05),ID['or'],np.where((np.abs(np.abs(x-W)-1.55)<.32)&(np.abs(y-D)<.5),ID['or'],ID['cuir'])),lambda x,y:.15*sg(x-W),lambda x,y:np.where(sg(x-W),-2.2,.4+.6*np.sin(x*1.7)*np.sin(y*3)));boite(m,s,-W,0,-D,W,H,D);q=Scene();q.tube([(-1.55,0,0),(-1.5,.9,0),(-.8,1.35,0),(.8,1.35,0),(1.5,.9,0),(1.55,0,0)],lambda w:.2+.16*np.sin(w*pi),'cuir',t=-.8);[q.boule((g*1.55,.1,0),.3,'or') for g in(-1,1)];im,x,y,w,h=rogner(q.vue(-2.2,2.2,0,2),-2.2,0);plaque(m,im,(x,H,0),(w,0,0),(0,h,0));plaque(m,im,(x,H,.16),(w,0,0),(0,h,0));return m
def cadre_photo():
    m=M();s=Scene();W,H=2.7,3.5;o=lambda x,y:(np.abs((x-W)/1.55)**2.4+np.abs((y-H)/2.2)**2.4)
    def rel(x,y): q=o(x,y);b=np.minimum(np.minimum(x,2*W-x),np.minimum(y,2*H-y));return .34*np.sin(np.clip(b/.62,0,1)*pi)+np.where(q<1,-.12,.2*g01(q-1.25,.2))+.16*g01(np.hypot(np.minimum(x,2*W-x)-.95,np.minimum(y,2*H-y)-.95)-.5,.16)
    def ph(x,y):
        X,Y=(x-W)/1.5,(y-H)/2.1;k=8.8-2.2*(X**2+Y**2)+.5*np.sin(x*3)*np.cos(y*2)
        k=np.where((Y<-.3)&(np.abs(X)<np.minimum(.34+(-.3-Y)*1.5,.92)),2.2+1.2*(np.abs(X-.35)<.12),k);k=np.where((np.abs(X)<.2)&(Y<-.12)&(Y>-.45),8.6,k);k=np.where((np.abs(X)<.3)&(np.abs(Y+.42)<.075),10.4,k)
        k=np.where(np.hypot(X/.52,(Y-.3)/.42)<1,1.6,k);k=np.where(np.hypot(X/.24,(Y-.74)/.14)<1,2.4,k);v=np.hypot(X/.36,(Y-.17)/.34)<1;k=np.where(v,10.6-1.6*np.clip(X*2,0,1),k)
        k=np.where(v&(np.abs(np.abs(X)-.17)<.075)&(np.abs(Y-.24)<.06),3.,k);return np.where(v&(np.abs(X)<.1)&(np.abs(Y+.02)<.045),5.4,k)
    s.panneau((-W,0,0),(2*W,0,0),(0,2*H,0),lambda x,y:np.where(o(x,y)<1,ID['photo'],ID['or']),rel,lambda x,y:np.where(o(x,y)<1,ph(x,y)-8.3,0.));im=s.vue(-W,W,0,2*H);C=.3;U=np.array((0,2*H*cos(C),-2*H*sin(C)));o0=np.array((-W,0,1.2));plaque(m,im,o0,(2*W,0,0),U,0);b=np.array((0,-.12*0,-.42));dk=finir(np.full((28,22),4.)+.8*np.sin(np.arange(22)*1.3),np.full((28,22),ID['bois']),np.ones((28,22),bool));plaque(m,dk,o0+b+[2*W,0,0],(-2*W,0,0),U,0);e=finir(np.tile([[8.,4.6]],(28,1)),np.full((28,2),ID['or']),np.ones((28,2),bool))
    plaque(m,e,o0+b,-b,U,0);plaque(m,e,o0+[2*W,0,0],b,U,0);plaque(m,finir(np.tile([[5.],[9.]],(1,22)),np.full((2,22),ID['or']),np.ones((2,22),bool)),o0+U,(2*W,0,0),b,0);q=Scene();q.boule((0,.35,0),(.5,.42,.2),'or');[q.feuille((0,.1,.1),(g,.45,0),1.5,.75,'or') for g in(-1,1)];im,x,y,w,h=rogner(q.vue(-1.8,1.8,-.2,1.4),-1.8,-.2);plaque(m,im,o0+U+[W+x,y-.1,-.15],(w,0,0),(0,h,0));plaque(m,dk[:20,:5],(-.6,0,-3.2),(1.2,0,0),(0,4.6,1.5));return m
def plume_encrier():
    """encrier de cristal taille sur un plateau de laiton, plume d'oie"""
    m=M();pans(m,[(0,2.6),(.2,2.75),(.45,2.7)],'or',8,orn=lambda a,y:.08*np.cos(a*16),bas=1,haut=1);pans(m,[(.45,1.65),(.7,1.75),(1.9,1.6),(2.4,1.1)],lambda a,y,s:np.where(y<1.75,ID['encre'],ID['verre']),4,ph=.5,lisse=0,t=lambda a,y,s:np.where(y<1.75,2.4,.8)+3.2*g01(((a*4)%(2*pi))-1.2,.35)+1.6*np.sin(a*12+y*4)*(y<1.6)*.5,ang=0.);pans(m,[(2.35,.95),(2.6,1.05),(2.85,.95),(2.9,.35)],'or',6);s=Scene()
    x=lambda v:.25+.55*v+2.1*v**2.3;s.tube([(x(v),2.6+9.2*v,0) for v in np.linspace(0,1,40)],lambda w:.17-.1*w,'plume',t=1.)
    for g,la in((-1,.95),(1,1.3)):
        def f(u,v,g=g,la=la): w=.24+.76*v;l=la*np.sin(np.clip((w-.22)/.78,0,1)**.62*pi)**.75*(1-.16*((np.sin(v*23+g)>.86)))*u;return x(w)+g*l,2.6+9.2*w+l*.75,.25*u*u
        s.nappe(f,40,260,'plume',lambda u,v,g=g:-.8-1.5*(np.sin(v*150-u*5)>.45)-(.9 if g>0 else 0)+1.4*(1-u)-1.8*np.clip(.16-v,0,1)*5)
    im,X,Y,w,h=rogner(s.vue(-2,5,2,13),-2,2);plaque(m,im,(X,Y,0),(w,0,0),(0,h,0));q=Scene();q.nappe(lambda u,v:((u-.5)*1.1*np.sin(np.clip(v,0,1)**.7*pi)**.7,5.2+6.4*v,0*u),24,140,'plume',lambda u,v:-1.2-1.4*(np.sin(v*110)>.4));im,X,Y,w,h=rogner(q.vue(-1,1,5,12),-1,5);plaque(m,im,(x((Y-2.6)/9.2),Y,-X),(0,0,-w),(x((Y+h-2.6)/9.2)-x((Y-2.6)/9.2),h,0));return m
# ---------------------------------------------------------------- curiosites
def globe_leger():
    m=M();pans(m,[(0,2.7),(.35,2.75),(.7,2.),(1.05,1.),(1.5,.55)],'bois',8,orn=lambda a,y:.08*np.cos(a*8)*(y>.5),t=lambda a,y,s:.8*np.sin(a*13),bas=1);pans(m,[(1.5,.55),(1.9,.85),(2.3,.45),(2.9,.35)],'or',6);R_=3.7;cy=7.3;q=np.random.default_rng(14);v=q.normal(0,1,(26,3));v/=np.linalg.norm(v,axis=1,keepdims=True);w=q.uniform(.35,1,26)*np.where(q.random(26)>.5,1,-1);tl=.4
    def champ(a,y):
        fy=np.clip((y-cy)/R_,-1,1);c=np.sqrt(np.maximum(0,1-fy**2));p=np.stack([c*np.sin(a),fy,c*np.cos(a)],-1);Q=np.array([[cos(tl),sin(tl),0],[-sin(tl),cos(tl),0],[0,0,1.]]);p=p@Q.T;return sum(wi*np.exp(3.6*((p*vi).sum(-1)-1)) for vi,wi in zip(v,w))+.035*np.sin(p[...,0]*13)*np.sin(p[...,1]*11+p[...,2]*9),np.arctan2(p[...,0],p[...,2]),np.arcsin(np.clip(p[...,1],-1,1))
    aa,yy_=np.meshgrid(np.linspace(0,2*pi,80),np.linspace(cy-R_*.9,cy+R_*.9,50));se=float(np.quantile(champ(aa,yy_)[0],.63));pas=float(champ(aa,yy_)[0].std())
    def mat(a,y,s): f,_,_=champ(a,y);return np.where(f>se,ID['terre_globe'],ID['mer'])
    def t(a,y,s): f,lo,la=champ(a,y);gr=(np.abs(((lo/(pi/6))%1)-.5)>.46)|(np.abs(((la/(pi/6))%1)-.5)>.45);return np.where(np.abs(f-se)<.2*pas,-3.6,np.where(f>se,-1.1-1.4*(f>se+.9*pas),1.2-1.*(f<se-1.3*pas)))-1.2*gr*(f<se)
    pans(m,[(cy+R_*sin(b),R_*cos(b)) for b in np.linspace(-pi/2+.18,pi/2-.18,7)],mat,10,t=t);s=Scene();s.tube([(4.25*sin(b),cy+4.25*cos(b),0) for b in np.linspace(-.42,-.42+pi*1.02,60)],.22,'or',t=lambda w:1.8*(np.sin(w*70)>.3));[s.boule((g*4.25*sin(tl),cy+g*4.25*cos(tl) if g>0 else cy-4.25*cos(tl),0),.42,'or') for g in(-1,1)]
    for g in(-1,1): s.tour([(-.1,.12),(.5,.35),(.8,.1)],'or',(-g*3.9*sin(tl)*1.,cy+g*3.9*cos(tl)-.35,0))
    tr(m,s,-5.2,5.2,2,12.4);return m
def voilier():
    """trois-mats de vitrine : coque bordee, voiles gonflees, haubans, socle"""
    m=M();s=Scene();C=lambda x:3.55+.05*x**2+.5*np.clip(-x-3.8,0,3)
    def coque(sg): return lambda u,v:((u-.52)*12.4,(1.75+.018*np.abs((u-.52)*12.4)**2.2)*(1-v)+C((u-.52)*12.4)*v,sg*1.35*np.sin(np.clip(u*1.03,0,1)**.62*pi)**.55*np.sin(np.clip(v,0,1)*pi/2+.15)**.8)
    for sg in(-1,1): s.nappe(coque(sg),260,60,lambda u,v:np.where((v>.62)&(v<.78),ID['or'],np.where(v<.36,ID['rouge'],ID['bois'])),lambda u,v:np.where((v>.62)&(v<.78),np.where((np.sin(u*62)>.55)&(u>.1)&(u<.9),-5.,.3),np.where(v<.36,-1.2,1.1*np.sin(v*44))))
    s.tube([(5.6,4.4,0),(8.,5.7,0)],lambda w:.17-.08*w,'bois');s.panneau((-6.3,4.4,0),(1.2,0,0),(0,1.2,0),'or')
    for xm,ht,n in((-3.7,10.6,3),(-.4,13.4,4),(2.9,12.1,4)):
        s.tube([(xm,3.4,0),(xm-.12,ht,0)],lambda w:.2-.1*w,'bois');s.boule((xm-.12,ht,0),.2,'or');y=4.6;w=2.0 if n==4 else 1.55
        for j in range(n):
            h=(2.5-.42*j) if n==4 else (2.0-.35*j);w2=w*.84;s.nappe(lambda u,v,y=y,h=h,w=w,w2=w2:(xm+.35*np.sin(v*pi)*np.sin(np.clip(u,.05,.95)*pi)+(u-.5)*2*(w*(1-v)+w2*v),y+h*v+.22*np.sin(u*pi)*(1-v),.55+.5*np.sin(v*pi)*np.sin(u*pi)),int(w*60),int(h*30),'plume',lambda u,v:-1.1-1.5*(np.abs((u*4)%1-.5)>.44)-1.4*(np.abs(v-.82)<.03)-1.8*(1-v)*(np.abs(u-.5)>.4)-1.*np.abs(u-.45));s.tube([(xm-w2-.2,y+h+.08,.45),(xm+w2+.2,y+h+.08,.45)],.11,'bois');y+=h+.22;w*=.8
    for a,b in(((8,5.7,0),(2.8,11.6,0)),((7,5.1,0),(2.8,9.,0)),((-6,5.2,0),(-3.8,10.4,0)),((-3.7,10.2,0),(-.5,13,0)),((-.5,12.6,0),(2.8,11.8,0))): s.tube([a,b],.055,'meche',t=3)
    for k in(0,1): s.nappe(lambda u,v,k=k:(3.3+k*1.3+(1-v)*u*(3.0-k*.4),4.9+.25*k+v*(4.4-k*1.2)+u*(1-v)*.5,.2+.4*np.sin(u*pi)*(1-v)),70,110,'plume',lambda u,v:-1.-1.2*(np.abs((v*5)%1-.5)>.45))
    s.panneau((-.6,13.3,0),(-1.7,.15,0),(0,.8,0),'rouge',lambda x,y:.15*np.sin(x*3));im,X,Y,w,h=rogner(s.vue(-7.6,8.6,1,14.6),-7.6,1);plaque(m,im,(X,Y,0),(w,0,0),(0,h,0))
    q=Scene();f=lambda sg:(lambda u,v:(0*u,1.75+1.9*v,sg*1.5*np.sin(np.clip(v,0,1)*pi/2+.1)**.7*u))
    for sg in(-1,1): q.nappe(f(sg),40,60,lambda u,v:np.where((v>.62)&(v<.8),ID['or'],np.where(v<.36,ID['rouge'],ID['bois'])))
    im,X,Y,w,h=rogner(q.vue(-2,2,1.5,4,pi/2),-2,1.5)
    for x in(-2.2,1.4): plaque(m,im,(x,Y,-X),(0,0,-w),(0,h,0))
    boite(m,Scene().plus((lambda z:(z.panneau((-3.6,0,1.3),(7.2,0,0),(0,.9,0),'bois',lambda x,y:.12*np.sin(y*7),lambda x,y:np.sin(y*9+x)*.7),z.panneau((-3.6,.9,1.3),(7.2,0,0),(0,0,-2.6),'bois',t=lambda x,y:-2.*((np.minimum(np.minimum(x,7.2-x),np.minimum(y,2.6-y))>.3)&(np.minimum(np.minimum(x,7.2-x),np.minimum(y,2.6-y))<.5))),z.panneau((3.6,0,1.3),(0,0,-2.6),(0,.9,0),'bois'),z.panneau((-3.6,0,-1.3),(0,0,2.6),(0,.9,0),'bois'),z.panneau((3.6,0,-1.3),(-7.2,0,0),(0,.9,0),'bois'),z)[-1])(Scene())),-3.6,0,-1.3,3.6,.9,1.3)
    for x in(-2.2,2.): t=Scene();t.tour([(0,.55),(.2,.35),(.6,.25),(1.1,.6)],'or');tr2=rogner(t.vue(-1,1,0,1.4),-1,0);plaque(m,tr2[0],(x+tr2[1],.9+tr2[2],0),(tr2[3],0,0),(0,tr2[4],0))
    return m
def chouette():
    """chouette de porcelaine : plumage peint, socle dore"""
    m=M();L=[(0,2.05),(.4,2.1),(.7,1.7),(1.1,1.95),(2.8,2.5),(4.6,2.2),(5.3,1.95),(6.2,2.3),(7.3,2.15),(8.1,1.4),(8.45,.4)]
    A=lambda a:(a+pi)%(2*pi)-pi
    def pat(a,y,s=0):
        b=A(a);m_=np.full(np.broadcast(a,y).shape,ID['porcelaine']);t=0*b*y;fr=np.abs(b)<1.15;ec=(np.sin(b*7+pi*(np.floor(y*1.9)%2))>.15)&(((y*1.9)%1)<.42);v=(y>1.2)&(y<5);m_=np.where(v&fr&ec,ID['cuir'],m_);t=np.where(v&fr&ec,1.8,t);ai=v&~fr;m_=np.where(ai,ID['bois'],m_);t=np.where(ai,.8-2.4*(np.abs(((y+.25*np.abs(b)*2)*1.6)%1-.5)>.36)+1.2*np.sin(b*9),t);bd=v&(np.abs(np.abs(b)-1.15)<.09);t=np.where(bd,-1.6,t);te=y>=5.2
        X=np.sin(b)*2.2;Y=y-6.55;fc=te&(np.cos(b)>0);m_=np.where(te&~(fc&(np.hypot(np.abs(X)-.88,Y)<1.02)),ID['bois'],m_);t=np.where(te&(m_==ID['bois']),1.4+1.3*np.sin(b*13+y*5),t);o=np.hypot(np.abs(X)-.86,Y);t=np.where(fc&(o<1.02),.6-1.1*(np.sin(np.arctan2(Y,np.abs(X)-.86)*9)>.4),t);m_=np.where(fc&(o<.62),ID['or'],m_);t=np.where(fc&(o<.62),2.4,t);m_=np.where(fc&(o<.36),ID['encre'],m_);t=np.where(fc&(o<.36),-3.,t);hl=fc&(np.hypot(X*np.sign(X)*np.sign(X)+0*X-np.sign(X)*.86+.14,Y-.16)<.15);m_=np.where(hl,ID['porcelaine'],m_);t=np.where(hl,5.,t);be=fc&(np.abs(X)<.26-(.1-Y)*.16)&(Y<.12)&(Y>-.85);m_=np.where(be,ID['or'],m_);t=np.where(be,.4,t);so=y<.75;m_=np.where(so,ID['or'],m_);t=np.where(so,0,t);pa=(y>.75)&(y<1.25)&(np.abs(np.abs(b)-.42)<.26);m_=np.where(pa,ID['or'],m_);t=np.where(pa,1.4*np.cos(b*24),t);return m_,t
    pans(m,L,lambda a,y,s:pat(a,y)[0],8,t=lambda a,y,s:pat(a,y)[1],orn=lambda a,y:.22*np.exp(-((np.abs(A(a))-1.5)/.3)**2)*np.clip((y-1.3),0,1)*np.clip((4.9-y)*2,0,1),ph=.5,bas=1);s=Scene()
    for g in(-1,1): s.feuille((g*1.15,7.3,0),(g*.38,1,0),1.7,1.05,'bois',t=1.,arc=.1)
    s.feuille((0,1.6,0),(0,-1,0),.4,.3,'bois');im,X,Y,w,h=rogner(s.vue(-2.4,2.4,6.9,9.4),-2.4,6.9);plaque(m,im,(X,Y,.35),(w,0,0),(0,h,0));return m
def violette():
    m=M();T_=lambda a,y,s:.8*np.sin(a*5+y*4)-1.6*(np.abs(y-2.35)<.09)+1.2*((np.abs(y-1.4)<.2)&(np.sin(a*12)>.2));pans(m,[(0,1.6),(.25,1.65),(2.3,2.2),(2.35,2.55),(3.1,2.65)],'terre',8,t=T_,bas=1);pans(m,[(3.1,2.65),(3.1,2.3),(2.75,2.2)],'terre',8,lisse=0);w=20;r=np.random.default_rng(2);im=finir(4.+nd.gaussian_filter(r.normal(0,4,(w,w)),.7),np.full((w,w),ID['cuir']),np.ones((w,w),bool));P=[(2.2*sin(2*pi*(i+.5)/8),2.78,2.2*cos(2*pi*(i+.5)/8)) for i in range(8)]
    for i in range(3): f=[P[i],P[i+1],P[6-i],P[7-i]];m.f.append((np.array(f),im,np.array([(p[0]/4.4+.5,p[2]/4.4+.5) for p in f]),0))
    # feuilles rondes en rosette, chacune inclinee
    lf=Scene();lf.nappe(lambda u,v:((u-.5)*2*1.25*np.sin(np.clip(v,0.02,1)**.62*pi)**.6*(1+.06*np.cos(v*40)),0*u,-(v*3.1)+0),70,90,'feuille',lambda u,v:.9-2.6*g01(u-.5,.035)-1.5*(np.abs(((v*5-np.abs(u-.5)*4)%1)-.5)>.42)+1.3*np.sin(np.abs(u-.5)*pi)-.8*(v<.2));fl=lf.vue(-1.4,1.4,-3.2,.1,dessus=1)
    for n,(rg,inc,y,lg) in enumerate(((7,.12,3.0,1.),(5,.75,3.05,.92))):
        for i in range(rg): a=2*pi*(i+.5*n)/rg+.2;U=np.array((cos(a),0,-sin(a)));D=np.array((sin(a)*cos(inc),sin(inc),cos(a)*cos(inc)));o=np.array((sin(a)*.5,y,cos(a)*.5));f=[o+U*-1.4*lg,o+U*1.4*lg,o+U*1.4*lg+D*3.3*lg,o-U*1.4*lg+D*3.3*lg];m.f.append((np.array(f),fl,np.array([(0,1),(1,1),(1,0),(0,0)],float),5))
    def tete(g):
        s=Scene();q=np.random.default_rng(g)
        for i in range(7):
            x=q.uniform(-2.,2.);y=5.6+q.uniform(0,2.)-.18*x*x;s.tube([(x*.2,3.2,0),(x*.7,4.6,0),(x,y,0)],.09,'feuille')
            for j in range(5): an=2*pi*j/5+pi/2+q.uniform(-.15,.15);s.boule((x+.46*cos(an),y+.46*sin(an),.1),(.42,.42,.14),'petale',t=q.uniform(-1,1.6)-(1.4 if j in(2,3) else 0))
            s.boule((x,y,.3),(.2,.2,.15),'or',2.)
        return s
    croise(m,tete(3),3.2,3,9,.5,tete(9));return m
def mineral():
    """grappe d'amethystes dans sa gangue"""
    m=M();r=np.random.default_rng(4);pans(m,[(0,2.6),(.5,2.7),(1.1,2.2),(1.45,1.2)],'pierre',7,orn=lambda a,y:.35*np.sin(a*5+y*2)*np.sin(a*3),t=lambda a,y,s:1.3*np.sin(a*11+y*7)*np.sin(a*4-y*9),bas=1,haut='quartz')
    for x,z,h,R_,dx,dz in((0,.1,5.6,.95,.05,.0),(-1.25,.5,3.7,.72,-.38,.12),(1.2,.35,4.2,.74,.34,.1),(.35,-1.15,3.6,.66,.1,-.4),(-.6,1.35,2.5,.55,-.12,.42),(1.,1.3,2.,.48,.3,.4)):
        n=6;P=lambda i,v,q:(x+q*sin(2*pi*i/n)+dx*v*h*.5,1.+v*h,z+q*cos(2*pi*i/n)+dz*v*h*.5)
        for i in range(n):
            a=2*pi*(i+.5)/n;N=np.array([sin(a),0,cos(a)])
            for v0,v1,q0,q1,inc in((0,.7,R_,R_*.94,0),(.7,1,R_*.94,.04,.75)):
                H=max(2,int((v1-v0)*h*K));W=max(2,int(R_*K));yy,xx=np.mgrid[:H,:W];nn=np.array([N[0]*cos(inc),sin(inc),N[2]*cos(inc)]);k=float(ton(nn,nn,np.array(ID['quartz']),0.))+1.6*((xx/W-.5)*-1)+2.2*g01(xx/W-.3-.3*yy/H,.09)-(1.8*yy/H if v0==0 else 0)+r.uniform(-1,1);f=[P(i,v0,q0),P(i+1,v0,q0),P(i+1,v1,q1),P(i,v1,q1)];m.f.append((np.array(f,float),finir(k,np.full((H,W),ID['quartz']),np.ones((H,W),bool)),np.array([(0,1),(1,1),(1,0),(0,0)],float),0))
    return m
def coquille():
    """nautile sur un support de laiton"""
    m=M();s=Scene();b=.2;f=lambda u,v:((.42*np.exp(b*(v*4.55*pi))*(1+.0)*.105*9.2*.27+0)*0+(lambda R_:(R_*np.cos(v*4.55*pi)*(1+.46*np.cos(u*2*pi)),R_*np.sin(v*4.55*pi)*(1+.46*np.cos(u*2*pi)),R_*.52*np.sin(u*2*pi)))(.17*np.exp(b*v*4.55*pi))[0],(.17*np.exp(b*v*4.55*pi))*np.sin(v*4.55*pi)*(1+.46*np.cos(u*2*pi))+5.2,(.17*np.exp(b*v*4.55*pi))*.52*np.sin(u*2*pi))
    s.nappe(f,110,900,lambda u,v:np.where((np.sin(v*115+np.cos(u*2*pi)*1.8)>.35)&(v<.78)&(np.cos(u*2*pi)>-.4),ID['cuir'],ID['nacre']),lambda u,v:np.where((np.sin(v*115+np.cos(u*2*pi)*1.8)>.35)&(v<.78),2.2,.6+.7*np.sin(v*260)*(v>.78)));s.boule((2.45,5.2,.1),(1.05,.85,.5),'nacre',-2.6);im,X,Y,w,h=rogner(s.vue(-4.4,4.4,1.4,9.6),-4.4,1.4);plaque(m,im,(X,Y,.42),(w,0,0),(0,h,0));plaque(m,im[:,::-1],(-X,Y,-.42),(-w,0,0),(0,h,0),3)
    q=Scene();q.nappe(lambda u,v:(0*u,5.1+2.75*np.sin(v*2*pi),(u-.5)*2.3*(.6+.4*np.abs(np.sin(v*pi)))),30,200,'nacre',lambda u,v:-1.-2.*np.abs(u-.5)*2);im2,X,Y,w,h=rogner(s.vue(-2.2,2.2,1.4,9.6,pi/2),-2.2,1.4);plaque(m,im2,(0,Y,-X),(0,0,-w),(0,h,0));pans(m,[(0,1.9),(.3,1.95),(.6,1.3),(1.,.45),(2.2,.34),(2.9,.4),(3.3,.95)],'or',8,orn=godrons(10,.1,.4,1.1),bas=1);return m
# ---------------------------------------------------------------- contenu des meubles
MATS_L='cuir rouge vert bois bleu cuir ocre rouge cuir vert'.split()
def rang(w,g,h=8.):
    """livres debout, chacun son dos arrondi, ses nerfs, sa hauteur et sa profondeur"""
    m=M();r=np.random.default_rng(g);x=-w/2;W=int(round(w*K));H=int(round(h*K));k=np.zeros((H,W));mt=np.zeros((H,W),int);A=np.zeros((H,W),bool);TP=np.zeros((16,W));TM=np.full((16,W),ID['lin']);hs=[];c=0;vieux=''
    while c<W:
        l=int(r.integers(4,8));l=W-c if W-c-l<3 else l;mat=r.choice([q for q in MATS_L if q!=vieux]);vieux=mat;hh=int(H*r.uniform(.76,.97));yy,xx=np.mgrid[:hh,:l];u=(xx+.5)/l*2-1;v=yy/hh;q=6.2+r.uniform(-1.,1.)+2.1*np.sqrt(np.maximum(0,1-(u*.95)**2))-1.4*u-1.9+nd.gaussian_filter(r.normal(0,1.8,(hh,l)),.8);mm=np.full((hh,l),ID[mat]);nn=int(r.integers(3,6))
        for i in range(nn): f=.1+.8*i/(nn-1);z=int(f*hh);q[z]+=2.2;q[min(hh-1,z+1)]-=2.;
        st=r.integers(3)
        if l>4: a=int(hh*.24);b=a+max(3,int(hh*.13));mm[a:b,1:-1]=ID[['rouge','bois','lin'][st]] if ['rouge','bois','lin'][st]!=mat else ID['vert'];q[a:b,1:-1]=[4.4,3.,9.][st]+u[a:b,1:-1]*-.8;mm[a+1,2:-2]=ID['or'];q[a+1,2:-2]=8.6 if st<2 else 4.
        for z in(int(hh*.05)+1,int(hh*.93)): mm[z,1:-1]=ID['or'];q[z,1:-1]=8.2+1.4*(np.arange(l-2)%2)
        if l>5: z=int(hh*.62);mm[z-1:z+2,l//2]=ID['or'];mm[z,l//2-1:l//2+2]=ID['or'];q[z-1:z+2,l//2-1:l//2+2]=np.where(mm[z-1:z+2,l//2-1:l//2+2]==ID['or'],8.6,q[z-1:z+2,l//2-1:l//2+2])
        k[H-hh:,c:c+l]=q;mt[H-hh:,c:c+l]=mm;A[H-hh:,c:c+l]=1;hs.append((c,l,hh,mat));c+=l
    for c,l,hh,mat in hs:
        x0=-w/2+c/K;x1=x0+l/K;y=hh/K;z=1.9-.12*(c%3);T_=finir(np.tile(np.r_[4.6,[9.4 if i%2 else 7.6 for i in range(l-2)],4.2],(14,1)),np.tile(np.r_[ID[mat],[ID['lin']]*(l-2),ID[mat]],(14,1)).astype(int),np.ones((14,l),bool));plaque(m,finir(k,mt,A)[H-hh:,c:c+l],(x0,0,z),(l/K,0,0),(0,y,0),0);plaque(m,T_,(x0,y,z),(l/K,0,0),(0,0,-4.),0);cv=finir(np.full((4,4),4.6),np.full((4,4),ID[mat]),np.ones((4,4),bool))
        for s_,X in((-1,x0),(1,x1)): plaque(m,cv,(X,0,z-4 if s_<0 else z),(0,0,4. if s_<0 else -4.),(0,y,0),0)
    return m
def assiettes():
    m=M()
    for i in range(5): ma,t=decor(None,((.55*i+.5,.12),),None);pans(m,[(.55*i,1.5),(.55*i+.5,2.75)],ma,8,t=-.4*(i%2),lisse=0,haut=0)
    pans(m,[(2.7,2.75),(2.4,1.7),(2.36,.0)],lambda a,y,s:np.where(y>2.62,ID['or'],np.where((y<2.55)&(y>2.42)&(np.cos(a*12)>0),ID['bleu_four'],ID['porcelaine'])),8,lisse=0,t=.4);return m
def assiette_debout():
    m=M();s=Scene();R_=2.95
    def ma(x,y): X,Y=x-R_,y-R_;o=np.hypot(X,Y);a=np.arctan2(Y,X);q,_=semis(a*1.,2.15+0*o-(o-2.15)*0+o-2.15,2.15,dens=6,h=.55);c=np.hypot(X,Y)<.95*(.72+.28*np.cos(a*5));return np.where(np.abs(o-2.72)<.12,ID['or'],np.where((q>=0)&(o>1.7),q,np.where(c&(o>.28),ID['bleu_four'],np.where(o<.28,ID['or'],ID['porcelaine']))))
    s.panneau((-R_,0,0),(2*R_,0,0),(0,2*R_,0),ma,lambda x,y:.5*np.clip((np.hypot(x-R_,y-R_)-1.55)/1.2,0,1)**1.2,lambda x,y:-.4+0*x);im=s.vue(-R_,R_,0,2*R_);h=im.shape[0];yy,xx=np.mgrid[:h,:h];im[np.hypot(xx-h/2+.5,yy-h/2+.5)>h/2-1.1]=0;plaque(m,im,(-R_,0,.9),(2*R_,0,0),(0,2*R_*.96,-1.6));return m
def soupiere():
    m=M();L=[(0,1.8),(.35,1.85),(.8,1.),(1.15,1.5),(2.3,3.),(3.1,3.2),(3.4,3.3)];ma,t=decor(None,((.35,.12),(3.3,.12)),2.4,dens=6,h=.9);rl=lambda a,y:.14*np.abs(np.cos(a*5))*np.clip(y-1,0,1);pans(m,L,ma,8,orn=rl,t=t,bas='porcelaine');ma,t=decor(None,((3.5,.1),(5.02,.07)),4.3,dens=5,h=.6);pans(m,[(3.4,3.2),(3.7,3.05),(4.6,2.),(5.1,.8),(5.25,.35),(5.6,.7),(5.95,.6),(6.2,.12)],lambda a,y,s:np.where(y>5.15,ID['or'],ma(a,y)),8,orn=lambda a,y:.1*np.abs(np.cos(a*5))*(y<5),t=t);s=Scene()
    for g in(-1,1): s.tube([(g*3.1,2.9,0),(g*4.1,3.3,0),(g*4.3,2.5,0),(g*3.6,1.9,0),(g*2.7,2.,0)],.2,'or')
    tr(m,s,-5,5,1,4);return m
def linge(g):
    """draps plies : tranche arrondie, dentelle, monogramme, ruban"""
    m=M();r=np.random.default_rng(g);y=0;w,d=2.75,2.3
    for i in range(3):
        h=1.25+.2*(i==1);mat=['lin','bleu','lin'][i] if g==4 else 'lin';b0=[0.,-1.3,.7][i];N=3;P=[(d*(1-.0)-.35*(1-sin(pi*j/N)),y+h/2-h/2*cos(pi*j/N)) for j in range(N+1)];W=int(2*w*K);x=np.arange(W)
        for j in range(N):
            (za,ya),(zb,yb)=P[j],P[j+1];l=hypot(zb-za,yb-ya);n=max(2,int(round(l*K)));an=pi*(j+.5)/N;nn=np.array([0,-cos(an),sin(an)]);k=np.full((n,W),float(ton(nn,nn,np.array(ID[mat]),b0+1.6)))+.5*np.sin(x*.7+i)+r.normal(0,.2,(n,W));mm=np.full((n,W),ID[mat])
            if j==1: k[n//2]-=1.8;
            if j==0 and i!=1: k+=1.2*(x%3==0)-1.*(x%3==1)
            if i==1 and j==1 and g!=4: k[:, (x%6<2)]-=1.6
            ru=np.abs(x-W/2+.5)<2.5
            if g==1: mm[:,ru]=ID['bleu'];k[:,ru]=6.5+j
            plaque(m,finir(k,mm,np.ones((n,W),bool)),(-w,ya,za),(2*w,0,0),(0,yb-ya,zb-za),0)
        for s_ in(-1,1): n=int(h*K)+1;D_=18;k=np.full((n,D_),7.2+b0);k[n//2]-=2.;k[0]-=1;k[-1]-=2;plaque(m,finir(k,np.full((n,D_),ID[mat]),np.ones((n,D_),bool)),(s_*w,y,-d if s_<0 else d),(0,0,2*d if s_<0 else -2*d),(0,h,0),0)
        y+=h
    H_,W=int(2*d*K),int(2*w*K);yy,xx=np.mgrid[:H_,:W];k=10.2+.5*np.sin(xx*.5+yy*.3);mm=np.full((H_,W),ID['lin'])
    if g==1: q=(np.abs(xx-W/2+.5)<2.5)|(np.abs(yy-H_/2+.5)<2);mm[q]=ID['bleu'];k[q]=7.6;o=np.hypot(np.abs(xx-W/2+.5)-3.5,(yy-H_/2+.5)*1.3)<3;mm[o]=ID['bleu'];k[o]=9.-1.5*(np.abs(yy-H_/2+.5)<1)[o]
    else: o=np.hypot(xx-W/2+.5,yy-H_/2+.5);q=(np.abs(o-4)<.6)|((np.abs(np.abs(xx-W/2+.5)-1.5)<.6)&(np.abs(yy-H_/2+.5)<2.6))|((np.abs(yy-H_/2+.5)<.6)&(np.abs(xx-W/2+.5)<2));mm[q]=ID['rouge' if g else 'bleu'];k[q]=6.5;b=np.minimum(xx,W-1-xx)==2;k[b]-=1.6
    plaque(m,finir(k,mm,np.ones((H_,W),bool)),(-w,y,d-.35),(2*w,0,0),(0,0,-2*d+.35),0);return m
def panier():
    """corbeille d'osier tresse, linge blanc qui deborde"""
    m=M();tr_=lambda a,y,s:1.9*np.where((np.floor(a*28/(2*pi)*1.)+np.floor(y*3.4))%2==0,1,-.9)*np.abs(np.cos(a*14));pans(m,[(0,2.1),(.3,2.3),(2.5,2.8),(2.9,3.05),(3.3,3.05)],'ocre',8,t=lambda a,y,s:np.where(y>2.65,1.6*np.sin(a*24+y*9),tr_(a,y,s)),bas=1);w=24;r=np.random.default_rng(1);yy,xx=np.mgrid[:w,:w];k=9.4+nd.gaussian_filter(r.normal(0,7,(w,w)),2.2);im=finir(k,np.full((w,w),ID['lin']),np.ones((w,w),bool));P=lambda i,q,y:(q*sin(2*pi*(i+.5)/8),y,q*cos(2*pi*(i+.5)/8));u=lambda p:(p[0]/6.1+.5,p[2]/6.1+.5)
    for i in range(8): f=[P(i,3.,3.25),P(i+1,3.,3.25),P(i+1,1.4,4.05),P(i,1.4,4.05)];m.f.append((np.array(f),im,np.array([u(p) for p in f]),0))
    for i in range(3): f=[P(i,1.4,4.05),P(i+1,1.4,4.05),P(6-i,1.4,4.05),P(7-i,1.4,4.05)];m.f.append((np.array(f),im,np.array([u(p) for p in f]),0))
    s=Scene();t=np.linspace(0,pi,40)
    for ph in(0,pi): s.tube([(2.95*cos(q)+.12*np.sin(q*16+ph)*cos(q),3.+3.6*sin(q)+.12*np.sin(q*16+ph)*sin(q),.14*np.cos(q*16+ph)) for q in t],.17,'ocre')
    tr(m,s,-3.6,3.6,2.8,7.2);return m
