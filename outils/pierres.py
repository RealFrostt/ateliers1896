"""Pierres : un seul dessin en gris par appareil. La teinte est posee par le jeu (voir couleurs.json),
donc neuf teintes ne coutent pas plus de memoire qu'une seule."""
import numpy as np,cv2
from bruit import fbm,noise,hx
N=256
BASE=.84                                        # clarte moyenne du dessin : le reste sert aux reflets
APPAREILS=['lisse','patinee','usee','moellons_assises','moellons','tout_venant','galets','roche']
PT=[(0,'#7d7160'),(.55,'#c0ab87'),(1,'#e0d5bf')]
def teinte(i):
    t=i/8
    for (a,x),(b,y) in zip(PT,PT[1:]):
        if t<=b: return hx(x)+(hx(y)-hx(x))*(t-a)/(b-a)
def assises(seed,h,larg):
    r=np.random.default_rng(seed);C=[]
    for row in range(N//h):
        while True:
            w=list(r.choice(larg,200));k=0;s=0
            while s+w[k]<=N-min(larg): s+=w[k];k+=1
            if min(larg)<=N-s<=max(larg)+4: w=w[:k]+[N-s];break
        x=int(r.integers(0,N))
        for k in w: C.append((row*h,x%N,k,h,*r.random(5)));x+=k
    return C
BAS=assises(5,16,[26,30,34,38,42,46,50])
def decoupe(C,seuil,rr):
    o=[]
    for y,x,w,h,s,m,q,a,b in C:
        if s<seuil:
            c=int(w*(.36+.28*m))
            if q<.5: o+=[(y,x,c,h),(y,x+c,w-c,h)]
            else:
                e=int(6+4*m);o+=[(y,x,c,h),(y,x+c,w-c,e),(y+e,x+c,w-c,h-e)]
        else: o.append((y,x,w,h))
    return o
def distance(masque):
    t=np.tile(masque.astype(np.uint8),(3,3));return cv2.distanceTransform(t,cv2.DIST_L2,5)[N:2*N,N:2*N]
def rects(P):
    ID=np.zeros((N,N),int)
    for n,(y,x,w,h) in enumerate(P): ID[np.ix_((y+np.arange(h))%N,(x+np.arange(w))%N)]=n
    return ID
def voronoi(P,jeu,p,seed):
    """pierres irregulieres nees des memes assises : chaque centre bouge, chaque pierre garde sa taille"""
    r=np.random.default_rng(seed);yg,xg=np.mgrid[:N,:N];D=np.full((N,N),1e9);ID=np.zeros((N,N),int)
    dw=(fbm(971,16,16,2)-.5)*5;dh=(fbm(972,16,16,2)-.5)*5
    for n,(y,x,w,h) in enumerate(P):
        a,b,t=r.normal(0,1,3);cy=y+h/2+a*jeu*.5;cx=x+w/2+b*jeu;t=np.clip(t,-1.6,1.6)*jeu*.05
        dy=(yg-cy+dh+N/2)%N-N/2;dx=(xg-cx+dw+N/2)%N-N/2;u=dx*np.cos(t)+dy*np.sin(t);v=dy*np.cos(t)-dx*np.sin(t)
        d=(np.abs(u/(w/2))**p+np.abs(v/(h/2))**p)**(1/p)
        # distance au contour plutot qu'au centre : les grandes pierres restent grandes
        d=(d-1)*np.sqrt(w*h)/2;m=d<D;D[m]=d[m];ID[m]=n
    return ID
def pierre_de(ID,j,R,seed):
    b=(ID!=np.roll(ID,1,0))|(ID!=np.roll(ID,1,1));D=distance(~b)
    J=j+(fbm(921+seed,22,22,2)-.5)*1.3*(R>1)
    if R<=1: return b if j<=1 else D<j,D
    coeur=D>J+R;S=distance(~coeur)<=R
    # une pierre trop petite pour etre arrondie garde sa forme simple
    n=ID.max()+1;garde=np.bincount(ID.ravel(),coeur.ravel(),n)>3;S=np.where(garde[ID],S,D>J)
    return ~S,distance(S)
GR=noise(40,128,128)-.5;M1=fbm(11,16,16,4)-.5;M2=fbm(60,5,5,3)-.5;M3=fbm(12,40,40,3)-.5;M4=fbm(13,28,28,2)-.5
OUTIL=fbm(14,20,64,2)-.5                        # traces de taille, fines et presque horizontales
def habiller(nom,ID,j,D,k,joint=.215,bord=.05,tacheture=1.,contraste=1.,seed=77):
    n=ID.max()+1;r=np.random.default_rng(seed);tn=np.clip(r.normal(0,1,n),-1.8,1.8)[ID];oc=r.random(n)[ID]
    # chaque pierre lit une autre partie des bruits : aucune tache ne traverse un joint
    oy=r.integers(0,N,n)[ID];ox=r.integers(0,N,n)[ID];yg,xg=np.mgrid[:N,:N]
    lire=lambda a:a[(yg+oy)%N,(xg+ox)%N]
    v=tn*(.036+.020*k)+lire(M1)*(.17+.07*k)*tacheture+lire(M3)*(.20+.05*k)*tacheture+GR*(.055+.02*k)+M2*(.05+.05*k)
    v+=lire(OUTIL)*.10*(1-k)
    d=np.clip(D,0,4)
    v+=np.interp(d,[0,1,2,3,4],[-1.15,-.75,-.1,.25,.25])*bord        # bord a peine casse, pareil de tous les cotes
    ec=lire(M4);v-=((d<2.6)&(ec>.13-.03*k))*(.050+.03*k)              # petits eclats sur les aretes
    v-=((lire(GR)>.40)&(d>1.5))*(.055+.03*k)                          # piqures
    v[j]=(-joint+GR*.09+M4*.16+M2*.06)[j]
    v=v*contraste*1.32;v-=v.mean();v=np.where(v>.09,.09+(v-.09)*.55,v);v=np.round(v/.026)*.026
    im=np.repeat((1+v)[...,None],3,2)
    q=.35+.45*k;ro=(oc<.13)&~j;gr=(oc>.88)&~j
    im[ro]*=1+np.array([.030,0,-.055])*q;im[gr]*=1+np.array([-.055,-.035,.0])*q
    im[j]*=[1.,.985,.95]
    return np.clip(im*BASE,0,1)*255
def toutes():
    T={}
    for a,(nom,seuil) in enumerate(zip(APPAREILS[:6],[0,0,.12,.55,.95,1])):
        k=a/5;P=decoupe(BAS,seuil,None)
        if a<3:
            ID=rects(P)
            if a:
                A=[0,1.5,3.0][a];wx=(fbm(901,16,16,2)-.5)*A;wy=(fbm(911,16,16,2)-.5)*A;yg,xg=np.mgrid[:N,:N]
                ID=ID[(yg+np.round(wy).astype(int))%N,(xg+np.round(wx).astype(int))%N]
            j,D=pierre_de(ID,1 if a<2 else .75,[0,0,1.6][a],0)
        else:
            ID=voronoi(P,[0,0,0,1.3,2.6,3.6][a],[0,0,0,5,3.4,2.8][a],31);j,D=pierre_de(ID,[0,0,0,.6,.6,.65][a],[0,0,0,2.0,2.5,2.6][a],a)
        T['pierre_'+nom]=habiller(nom,ID,j,D,k)
    # galets : petits, ronds, serres ; mortier un peu plus fonce
    r=np.random.default_rng(8);P=[]
    for y,x,w,h,*_ in assises(9,16,[14,16,18,20]):
        e=float(r.uniform(-1.6,1.6));P.append((y-e,x,w,h+2*e))
    ID=voronoi(P,2.2,2.3,44);j,D=pierre_de(ID,.5,3.6,9);T['pierre_galets']=habiller('g',ID,j,D,.9,.25,.075,.8)
    # grand appareil : blocs d'un bloc de haut, joints fins
    ID=rects([c[:4] for c in assises(21,32,[48,56,64,72,80])]);j,D=pierre_de(ID,1,0,0);T['pierre_grand_appareil']=habiller('ga',ID,j,D,.12,.20,.05)
    # pierre unie : ni joint ni assise
    v=M1*.13+M3*.13+GR*.06+M2*.06+OUTIL*.08;v=np.round((v-v.mean())/.024)*.024;T['pierre_unie']=np.clip((1+v)[...,None]*BASE*np.ones(3),0,1)*255
    T['pierre_roche']=roche()
    return T
def roche():
    """roche brute : bancs couches, cassures anguleuses, aucun joint"""
    r=np.random.default_rng(17);yg,xg=np.mgrid[:N,:N];v=np.zeros((N,N));cote=np.zeros((N,N))
    for s,(np_,ax,amp,ep) in enumerate([(34,2.4,.10,1),(150,1.9,.075,1)]):
        c=r.random((np_,2))*N;g=r.normal(0,1,(np_,3));d1=np.full((N,N),1e9);d2=d1.copy();I=np.zeros((N,N),int)
        wx=(fbm(981+s,12,12,3)-.5)*20;wy=(fbm(985+s,12,12,3)-.5)*12
        for n,(cy,cx) in enumerate(c):
            dy=(yg+wy-cy+N/2)%N-N/2;dx=(xg+wx-cx+N/2)%N-N/2;d=np.hypot(dx/ax+dy*.18,dy);m=d<d1
            d2=np.where(m,d1,np.minimum(d2,d));I[m]=n;d1=np.where(m,d,d1)
        e=d2-d1;cy=c[I,0];cx=c[I,1];dy=(yg-cy+N/2)%N-N/2;dx=(xg-cx+N/2)%N-N/2
        g/=np.linalg.norm(g[:,:2],axis=1,keepdims=True)
        v+=np.clip(g[I,2],-1.6,1.6)*amp*.55                        # chaque facette a sa clarte
        v+=np.clip((dx*g[I,0]/ax+dy*g[I,1])/(14 if s==0 else 7),-1,1)*amp*.35
        v-=(e<[1.3,.75][s])*[.15,.07][s];v+=((e>=[1.3,.75][s])&(e<[2.8,1.7][s]))*.03
    v+=M1*.15+M3*.17+GR*.06+M2*.10+(fbm(990,6,48,3)-.5)*.16
    v=(v-v.mean())*1.3;v=np.round(v/.028)*.028
    im=np.repeat((1+v)[...,None],3,2);im*=1+M2[...,None]*np.array([.10,.02,-.10]);return np.clip(im*BASE,0,1)*255
