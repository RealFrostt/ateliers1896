"""Dessine toutes les textures du mod. Rien n'est repris d'un autre projet : tout est calcule ici."""
import numpy as np
N=256
T={}
def save(n,a): T[n]=np.clip(a,0,255).astype(np.uint8)

def noise(seed,fx,fy):
    fx*=2;fy*=2
    r=np.random.default_rng(seed);g=r.random((fy,fx))
    x=np.arange(N)*fx/N;y=np.arange(N)*fy/N;x0=x.astype(int);y0=y.astype(int)
    sx=x-x0;sy=y-y0;sx=sx*sx*(3-2*sx);sy=(sy*sy*(3-2*sy))[:,None]
    a=g[y0][:,x0];b=g[y0][:,(x0+1)%fx];c=g[(y0+1)%fy][:,x0];d=g[(y0+1)%fy][:,(x0+1)%fx]
    return (a*(1-sx)+b*sx)*(1-sy)+(c*(1-sx)+d*sx)*sy
def fbm(s,fx,fy,o=4):
    v=0;t=0
    for i in range(o): v=v+noise(s+i,fx<<i,fy<<i)*.55**i;t+=.55**i
    return v/t
def warp(a,dx,dy):
    y,x=np.mgrid[:N,:N];return a[(y+np.round(dy).astype(int))%N,(x+np.round(dx).astype(int))%N]
def nrm(a): 
    r=a.ravel().argsort().argsort().reshape(a.shape);return r/(a.size-1)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def ramp(v,cs):
    c=np.array([hx(s) for s in cs]);return c[np.clip((v*len(cs)).astype(int),0,len(cs)-1)]
# ---- marbre de Campan vert : amandes vertes etirees, reseau creme et rose
wx=(fbm(200,3,3)-.5)*58;wy=(fbm(210,3,3)-.5)*46
b=warp(fbm(220,4,9,4),wx,wy);n2=warp(fbm(230,2,8,4),wy*.8,wx*.8);n3=warp(fbm(240,2,5,3),wx,wy)
b2=warp(fbm(270,7,26,3),wx,wy);g=.55+(nrm(b)-.5)*.30+(nrm(b2)-.5)*.50+(noise(250,64,64)-.5)*.10
im=ramp(np.clip(g,0,.999),['#414d42','#4c5a4c','#586858','#657565','#728170','#808d7b','#8f9a87'])
def ligne(n,l):  # veines d'epaisseur constante
    c=n-np.median(n);gx=(np.roll(c,-1,1)-np.roll(c,1,1))/2;gy=(np.roll(c,-1,0)-np.roll(c,1,0))/2
    return abs(c)/(np.hypot(gx,gy)+.006)
def doux(a):
    for _ in range(2): a=(a*2+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/6
    return a
e=fbm(280,8,8,2);l1=ligne(doux(n2),1);l2=ligne(doux(warp(fbm(290,3,9,3),wx,wy)),1);l3=ligne(doux(n3),1)
im[(l1<1.35*e)]=hx('#a3a892');im[(l1<.95*e)&(e>.40)]=hx('#c9c3ad')
im[(l2<.6*e)&(e>.53)]=hx('#b9b7a1')
gate=fbm(260,3,3,2)>.5
im[(l3<1.25*e)&gate]=hx('#93796a');im[(l3<.6*e)&gate]=hx('#ae8d7c')
save('campan',im)

def bois(s,col=0,larg=None):
    a=fbm(s,24,2,3);f=noise(s+20,128,6);w=(fbm(s+30,3,3,2)-.5)*7
    m=warp(fbm(s+50,64,3,2),w,0);v=.52+(warp(a,w,0)-.5)*.42+(m-.5)*.55+(warp(f,w,0)-.5)*.34
    if larg:
        rr=np.random.default_rng(s)
        for i in range(N//larg):
            o=int(rr.integers(0,N));c=[0,int(rr.integers(100,156))]
            for j in range(2):
                yy=(o+np.arange(c[j],c[1] if j==0 else N))%N
                sl=v[yy][:,i*larg:(i+1)*larg]+rr.normal(0,.09);v[np.ix_(yy,range(i*larg,(i+1)*larg))]=sl
                v[yy[0],i*larg:(i+1)*larg]=.02
        v[:,::larg]=.02
    return v
save('parquet',ramp(np.clip(bois(340,larg=8)+.04,0,.999),['#3a2318','#472c1e','#543524','#613e2b','#6e4833','#7b533c']))
USURES=['lisse','patinee','usee','moellons_assises','moellons','tout_venant']
# neuf teintes a pas regulier ; six degres d'usure sur UN SEUL dessin de joints, deforme peu a peu
PT=[(0,'#7d7160'),(.55,'#c0ab87'),(1,'#e0d5bf')]
def teinte(i):
    t=i/8
    for (a,x),(b,y) in zip(PT,PT[1:]):
        if t<=b: return hx(x)+(hx(y)-hx(x))*(t-a)/(b-a)
r=np.random.default_rng(5);C=[]            # (y,x,w,h,niveau a partir duquel la pierre existe, jusqu'a)
for row in range(N//16):
    while True:
        w=list(r.choice([26,30,34,38,42,46,50],6))
        if sum(w)>=N-50 and 26<=N-sum(w)<=50: w.append(N-sum(w));break
    x=int(r.integers(0,N))
    for k in w: C.append((row*16,x%N,k,16,r.random(),r.random(),r.random()));x+=k
def dessin(p):
    seuil=[0,0,.12,.62,.9,1][p];A=[0,1.5,3.5,7,10,14][p];R=[0,1.5,3,5,6,7][p];J=[1,1,1.2,1.4,1.5,1.6][p]
    rr=np.random.default_rng(77);cells=[]
    for (y,x,w,h,s,m,q) in C:
        z=rr.random(4);tn=rr.normal(0,1,4);o=rr.random(4)
        if s<seuil:
            c=int(w*(.36+.28*m))
            if q<.55: ps=[(y,x,c,h),(y,x+c,w-c,h)]
            else:
                hh=int(6+4*m);ps=[(y,x,c,h),(y,x+c,w-c,hh),(y+hh,x+c,w-c,h-hh)]
        else: ps=[(y,x,w,h)]
        for i,a in enumerate(ps): cells.append((*a,tn[i],o[i]))
    ID=np.zeros((N,N),int);D=np.zeros((N,N))
    for n,(y,x,w,h,_,_) in enumerate(cells):
        yy=np.arange(h);xx=np.arange(w);dx=np.minimum(xx+.5,w-xx-.5)[None]+0*yy[:,None];dy=np.minimum(yy+.5,h-yy-.5)[:,None]+0*dx
        rc=min(R,h/2);d=np.minimum(dx,dy);cn=(dx<rc)&(dy<rc)
        d=np.where(cn,rc-np.hypot(rc-dx,rc-dy),d) if rc else d
        ix=np.ix_((y+yy)%N,(x+xx)%N);ID[ix]=n;D[ix]=d
    wx=(fbm(901,11,11,2)-.5)*A;wy=(fbm(911,11,11,2)-.5)*A
    yg,xg=np.mgrid[:N,:N];iy=(yg+np.round(wy).astype(int))%N;ixx=(xg+np.round(wx).astype(int))%N
    ID=ID[iy,ixx];D=D[iy,ixx]
    tn=np.array([c[4] for c in cells])[ID];oc=np.array([c[5] for c in cells])[ID]
    J=J+(fbm(921,30,30,2)-.5)*[0,2,2.6,2.4,2,2][p]
    return tn,oc,D,D<J
G=(noise(40,128,128)-.5);M1=(fbm(11,16,16,4)-.5);M2=(fbm(60,5,5,3)-.5)
def peindre(p,i):
    tn,oc,D,j=dessin(p);k=p/5
    v=tn*(8+6*k)+M1*(26+26*k)+G*(12+5*k)+M2*(14+10*k)            # en niveaux de gris, autour de la teinte
    v-=((D<3)&~j)*(3+5*k);v-=(noise(81,64,64)>.90)*(8+8*k)
    v-=np.clip(warp(fbm(931,24,5,3),M1*8,0)-.60,0,1)*60*k        # coulures verticales douces
    c=teinte(i);v[j]=(-24-14*k+G*20+M1*24)[j]
    v=np.round(v/6)*6
    im=c[None,None]+v[...,None]*np.array([1.0,.97,.88])
    # quelques pierres plus rousses ou plus grises, partout les memes
    f=(.45+.55*k);ro=(oc<.13)&~j;gr=(oc>.88)&~j
    im[ro]+=np.array([6,0,-9])*f;im[gr]+=np.array([-11,-8,-2])*f
    save(f'pierre_{USURES[p]}_{i+1}',im)
for p in range(6):
    for i in range(9): peindre(p,i)

def fil(s,cont):
    w=(fbm(s+30,2,3,2)-.5)*14
    a=warp(fbm(s,20,1,2),w,0);m=warp(fbm(s+50,48,2,2),w,0);f=warp(noise(s+20,128,4),w,0)
    return .5+((a-.5)*.9+(m-.5)*.7+(f-.5)*.18)*cont
def cl(cs,k): return ['#%02x%02x%02x'%tuple(int(min(255,q)) for q in hx(c)*k+np.array([6,4,2])*(k>1)) for c in cs]
for n,cs in {'brun_cire':['#41291d','#4a3022','#533727','#5d3f2d','#674733'],'noyer_dore':['#4f3521','#5b3e27','#67482d','#735235','#7f5d3e']}.items():
    save(f'bois_{n}',ramp(np.clip(fil(800,.75),0,.999),cs));T[f'bois_{n}_h']=T[f'bois_{n}'].transpose(1,0,2)
    save(f'bois_{n}_champ',ramp(np.clip(fil(840,.95)+.05,0,.999),cl(cs,1.12)))
# --- a partir d'ici, motifs plus petits (4 x 4 blocs)
_n=noise
N=128
def noise(s,fx,fy): return _demi(s,fx,fy)
def _demi(seed,fx,fy):
    r=np.random.default_rng(seed);g=r.random((fy,fx))
    x=np.arange(N)*fx/N;y=np.arange(N)*fy/N;x0=x.astype(int);y0=y.astype(int)
    sx=x-x0;sy=y-y0;sx=sx*sx*(3-2*sx);sy=(sy*sy*(3-2*sy))[:,None]
    a=g[y0][:,x0];b=g[y0][:,(x0+1)%fx];c=g[(y0+1)%fy][:,x0];d=g[(y0+1)%fy][:,(x0+1)%fx]
    return (a*(1-sx)+b*sx)*(1-sy)+(c*(1-sx)+d*sx)*sy
for i in range(9):
    v=(fbm(500,16,16,3)-.5)*34+(noise(510,128,128)-.5)*12+(fbm(520,4,4,2)-.5)*16
    save(f'pierre_moulure_{i+1}',teinte(i)[None,None]+(np.round(v/6)*6)[...,None]*np.array([1.,.97,.88]))
for n,cs in {'brun_cire':['#41291d','#4a3022','#533727','#5d3f2d','#674733'],'noyer_dore':['#4f3521','#5b3e27','#67482d','#735235','#7f5d3e']}.items():
    save(f'bois_{n}_creux',ramp(np.clip(fil(870,.5),0,.999),cl(cs,.72)))
    ar=ramp(np.clip(fil(890,.6)+(fbm(895,12,12,3)-.5)*.9,0,.999),cl(cs,1.42));save(f'bois_{n}_arete',ar);T[f'bois_{n}_arete_h']=T[f'bois_{n}_arete'].transpose(1,0,2)
# --- papier peint : rinceau dessine pour le mod, se repete tous les 4 blocs
def papier():
    from PIL import Image,ImageDraw
    K=8;S=N*K;im=Image.new('L',(S*3,S*3),0);d=ImageDraw.Draw(im)
    def courbe(P,e):
        for (a,b),(c,g) in zip(P,P[1:]): d.line((a,b,c,g),fill=255,width=e)
        for a,b in P: d.ellipse((a-e/2,b-e/2,a+e/2,b+e/2),fill=255)
    def feuille(x,y,an,l,w):
        P=[];
        for s in(1,-1):
            r=np.linspace(0,1,14);r=r if s==1 else r[::-1]
            for q in r:
                e=np.sin(np.pi*q**.8)*w*s*(1+.25*np.sin(q*18));P.append((x+np.cos(an)*q*l-np.sin(an)*e,y+np.sin(an)*q*l+np.cos(an)*e))
        d.polygon(P,fill=255)
    def fleur(x,y,r0):
        for k in range(5): feuille(x,y,k*2*np.pi/5-np.pi/2,r0,r0*.34)
        d.ellipse((x-r0*.26,y-r0*.26,x+r0*.26,y+r0*.26),fill=90)
    for ox in range(-1,4):
        for oy in range(-1,4):
            X=ox*S;Y=oy*S
            for cx,cy in((.5,.75),(0,.25)):
                x0=X+cx*S;y0=Y+cy*S
                for sg in(1,-1):
                    for an,l,w in((.52,.150,.020),(1.02,.135,.019),(1.52,.110,.017),(2.02,.080,.014)):
                        g=-np.pi/2+sg*an;feuille(x0+np.cos(g)*S*.040,y0+np.sin(g)*S*.040,g,l*S,w*S)
                feuille(x0,y0-S*.045,-np.pi/2,S*.170,S*.020);d.ellipse((x0-S*.024,y0-S*.024,x0+S*.024,y0+S*.024),fill=255)
                courbe([(x0,y0+S*.05),(x0,y0+S*.13)],6);feuille(x0,y0+S*.12,np.pi/2,S*.06,S*.016)
            for demi in(0,1):
                bx=X+demi*S/2;by=Y+demi*S/2;t=np.linspace(0,1,80)
                courbe([(bx+S*.25+np.sin(q*2*np.pi)*S*.10,by+q*S) for q in t],9)
                for sg,q0 in((1,.12),(-1,.62)):
                    x0=bx+S*.25+np.sin(q0*2*np.pi)*S*.10;y0=by+q0*S;sp=[]
                    for q in np.linspace(0,1,50):
                        an=-np.pi/2+sg*q*4.4;ray=S*.115*(1-q*.72);cx=x0+sg*S*.125;cy=y0-S*.03
                        sp.append((cx-sg*np.cos(q*4.6)*ray,cy-np.sin(q*4.6)*ray))
                    courbe([(x0,y0+S*.05)]+sp,7);fleur(sp[-1][0],sp[-1][1],S*.052)
                    for q in(8,20,32):
                        a=sp[q];b=sp[q+1];an=np.arctan2(b[1]-a[1],b[0]-a[0]);feuille(a[0],a[1],an-sg*1.0,S*.062,S*.018);feuille(a[0],a[1],an+sg*1.2,S*.04,S*.013)
                for q in np.arange(.04,1,.125):
                    x0=bx+S*.25+np.sin(q*2*np.pi)*S*.10;sg=1 if int(q*8)%2 else -1;feuille(x0,by+q*S,-np.pi/2+sg*1.05,S*.07,S*.02)
    return np.asarray(im.crop((S,S,2*S,2*S)).resize((N,N),Image.LANCZOS),float)/255
m=papier();fond=ramp(np.clip(.5+(fbm(610,16,16,4)-.5)*1.1,0,.999),['#12313f','#163847','#1a404f','#1f4857'])
orr=ramp(np.clip(.5+(fbm(620,20,20,3)-.5)*1.2,0,.999),['#8d7138','#a08345','#b39553','#c2a562'])
im=fond.copy();im[(m>.30)&(m<=.52)]=(fond*.55+orr*.45)[(m>.30)&(m<=.52)];im[m>.52]=orr[m>.52];save('papier_bleu',im)
save('frise_or',ramp(np.clip(.5+(fbm(630,20,20,3)-.5)*1.2,0,.999),['#80652f','#947840','#a88b4c','#b89b5a']))
save('verre',ramp(np.clip(.5+(fbm(410,8,8,3)-.5)*.8,0,.99),['#b9cbc4','#c6d5cd','#d3dfd6']))
