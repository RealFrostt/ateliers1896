from so import *
import v3
S=256
tex('lapis',X.G['enduit']*hx('#222d4d'));calme('lapis',.55);tex('minium',X.G['enduit']*hx('#6e2b24'));calme('minium',.5);tex('nuit',X.G['enduit']*hx('#1c2238'));calme('nuit',.5)
def etoile(u,v,n,R,ri=.42,rot=0,onde=0):
    """etoile heraldique a facettes ; onde : rayons ondoyants"""
    r=np.hypot(u,v);a=np.arctan2(-v,u)-pi/2-rot+onde*np.sin(r/R*2*pi)*.16;t=(a/(2*pi)*n+.5)%1-.5;w=np.abs(t)*2*pi/n;x,y=r*np.cos(w),r*np.sin(w);xi,yi=R*ri*cos(pi/n),R*ri*sin(pi/n)
    M=(x-R)*(yi)-(xi-R)*y*1.<=1e-9;M=((R-x)*yi-(R-xi)*y)>=0;return M&(r<R),np.where(t>0,1.24,.74)
def disque(u,v,R):
    r=np.hypot(u,v);l=(-u*.6-v*.8)/R;return r<R,np.where(r>R-1.1,np.where(l>0,1.34,.62),np.where(l>.3,1.2,np.where(l>-.35,1.04,.84)))
def visage(u,v,k,R,o=.48):
    x=np.floor(np.abs(u)+.01);y=np.floor(v);s=R/8;f=((y==-round(2*s))&(x>=round(2*s))&(x<=round(4*s)))|((x==0)&(y>=-round(1*s))&(y<=round(1*s)))|((y==round(4*s))&(x<=round(2*s)));c=(y>=round(1*s))&(y<=round(2*s))&(x>=round(3*s))&(x<=round(5*s));return np.where(f,o,np.where(c,k*1.12,k))
def soleil(u,v,R,n=16,face=True,style=0):
    q=R*.44;M,k=etoile(u,v,n//2,R,.50);A,ka=etoile(u,v,n//2,R*.90,.50,pi/(n//2),1 if style==0 else 0);k=np.where(M,k,ka);M=M|A;r=np.hypot(u,v)
    if style==2: M,k=etoile(u,v,n,R,.62)
    M=M&(r>q+1);D,kd=disque(u,v,q)
    if face: kd=visage(u,v,kd,q)
    return M|D,np.where(D,kd,k)
def croissant(u,v,R,ph=.5,rot=0,face=False):
    c,s=cos(rot),sin(rot);a,b=u*c+v*s,-u*s+v*c;r=np.hypot(a,b);q=np.hypot(a-R*ph,b);M=(r<R)&(q>R*(.80 if ph<.6 else .92));l=(-u*.6-v*.8)/R;d=edt(M);k=np.where(l>.45,1.22,np.where(l>-.1,1.06,.82));k=np.where(M&(d<=1),np.where(l>.1,1.36,.60),k);k=np.where(M&(d>2.2)&(d<=3.1)&(R>9),.72,k);return M,k
def pleine(u,v,R):
    M,k=disque(u,v,R);k=visage(u,v,k,R*.95)
    for x,y,p in((-.45,.55,.16),(.5,-.5,.13),(.55,.45,.10)): k=np.where(np.hypot(u-x*R,v-y*R)<p*R,k*.78,k)
    return M,k
LYS="""X........
XX.......
XX.......
XXX......
XXX......
XXX..XXX.
XXX.XXXXX
XXX.XX.XX
XX..XX..X
XX..XXX..
XX...XX..
XXXXXXX..
XXXXXXX..
XX..XX...
XX.XXX...
XXX.XX...
XX..X....
XX.......
X........""".split()
def lys(u,v,R):
    B=np.array([[c=='X' for c in l] for l in LYS]);x=np.abs(np.round(u)).astype(int);y=(np.round(v)+9).astype(int);z=(x<9)&(y>=0)&(y<19);M=z&B[np.clip(y,0,18),np.clip(x,0,8)];return M,np.where((y==11)|(y==12),np.where(y==11,1.32,.70),np.where(u<0,1.18,np.where(np.round(u)==0,1.34,.82)))
def place(tailles,g,marge=3):
    """places reparties sur un carre qui se repete : les grands d'abord"""
    R=np.random.default_rng(g);P=[]
    for r,n in tailles:
        for _ in range(n):
            m=None
            for _ in range(400):
                x,y=R.integers(0,S,2);d=min([hypot(min(abs(x-a),S-abs(x-a)),min(abs(y-b),S-abs(y-b)))-r-q for a,b,q in P] or [99])
                if d>=marge and (m is None or d<m[0]) and r<6: m=(d,x,y);break
                if r>=6 and (m is None or d>m[0]): m=(d,x,y)
            if m and m[0]>=marge: P.append((m[1],m[2],r))
    return P
_o=T_('or_p');tex('orv',_o/_o.mean((0,1))*np.array([184,142,64.]))
yy,xx=np.mgrid[:S,:S]
def ciel(st,fond='lapis'):
    or_=T_('orv');M=np.zeros((S,S),bool);k=np.ones((S,S))
    def met(x,y,F,*a,**b):
        nonlocal M,k
        u,v=(xx-x+S//2)%S-S//2+0.,(yy-y+S//2)%S-S//2+0.;m,q=F(u,v,*a,**b);M=M|m;k=np.where(m,q,k)
    def petites(P,i0=0):
        for i,(x,y,r) in enumerate(P):
            if r>=8: met(x,y,etoile,*[(6,r,.40),(8,r,.42),(5,r,.45)][(i+i0)%3])
            elif r>=5: met(x,y,etoile,*[(5,r,.46),(6,r,.42),(4,r,.30)][(i+i0)%3])
            elif r>=3: met(x,y,etoile,4,r,.34)
            else: met(x,y,disque,1.6)
            if 3<=r<5: met(x,y,disque,1.2)
    if st=='etoiles':
        P=place([(15,7),(11,11),(7,20),(4,26),(1.6,34)],5,4)
        for i,(x,y,r) in enumerate(P):
            if r==15: [lambda:met(x,y,etoile,8,16,.40),lambda:met(x,y,etoile,6,16,.40,0,1),lambda:met(x,y,etoile,16,14,.62)][i%3]();
            elif r==11: met(x,y,etoile,*[(6,12,.40),(5,12,.45),(8,12,.40),(6,12,.45,0,1)][i%4])
            else: petites([(x,y,r)],i)
    elif st=='lunes':
        P=place([(17,7),(11,5),(8,9),(5,20),(3.4,24),(1.6,30)],11,5);T=[(.42,.0),None,(.55,.5),(.34,pi),(.45,-.6),None,(.6,pi+.4)]
        for i,(x,y,r) in enumerate(P):
            if r==17: met(x,y,pleine,14) if T[i%7] is None else met(x,y,croissant,16.5,*T[i%7])
            elif r==11: met(x,y,croissant,9.5,.48,i*1.9)
            else: petites([(x,y,r)],i)
    elif st=='soleils':
        P=place([(26,5),(14,5),(8,8),(5,16),(3.4,22),(1.6,26)],8,5)
        for i,(x,y,r) in enumerate(P):
            if r==26: met(x,y,soleil,26,16,True,i%2)
            elif r==14: met(x,y,soleil,14,12,False,2)
            else: petites([(x,y,r)],i)
    else:
        for j in range(8):
            for i in range(8): met(i*32+(16 if j%2 else 0),j*32+16,lys,11.5)
    f=T_(fond);im=f[yy%256,xx%256].copy();kk=np.ones((S,S));N=np.roll(M,1,0)|np.roll(M,1,1)|np.roll(M,(1,1),(0,1));kk[N&~M]=.55
    o=or_[yy%or_.shape[0],xx%or_.shape[1]];o=o.mean((0,1))*.55+o*.45;im=np.where(M[...,None],o,im);return np.clip(im*np.where(M,k,kk)[...,None],0,255)
def frise():
    """bande rouge a quatre-feuilles d'or, 16 px de haut, se repete tous les 32"""
    y,x=np.mgrid[:16,:256];c=T_('minium')[y,x].copy();o=T_('orv')[y%32,x%32];b=T_('lapis')[y,x];e=np.minimum(y,15-y);u,v=(x%32)-15.5,y-7.5
    q=quatref(u,v,6.2);p=quatref(u,v,4.6);w=(np.abs(u+0)>8);t=np.abs(np.abs(v)-np.abs(((x+16)%32-15.5))*.62)<.75;c=np.where((t&w)[...,None],o,c);c=np.where(q[...,None],o,c);c=np.where(p[...,None],b,c);z=np.hypot(u,v)<1.9;c=np.where(z[...,None],o,c);c=np.where((e<1)[...,None],o*.9,np.where((e==1)[...,None],c*.6,c));return c
NOM=dict(etoiles='1. Ciel étoilé',lunes='2. Lunes',soleils='3. Soleils',lys='4. Semé de lys')
def pro(q,c=.55): R=1+c;return np.sqrt(np.maximum(R*R-(np.abs(q)+c)**2,0))/sqrt(R*R-c*c)
def voute(st,out):
    g=G();n='C_'+st;tex(n,ciel(st));f=frise();tex('fr',f);A,B,H,h0=5.,3.5,4.2,4.;N=12;z0=0
    q=np.linspace(-1,1,N*2+1)
    def lg(r,a): p=[(a*t,H*pro(t)) for t in np.linspace(0,1,60)];L=np.r_[0,np.cumsum([hypot(b[0]-c[0],b[1]-c[1]) for b,c in zip(p,p[1:])])];return np.sign(r)*np.interp(abs(r),np.linspace(0,1,60),L)
    def ruban(P,Q,m,u=0):
        L=0
        for i in range(len(P)-1): d=np.linalg.norm(np.subtract(P[i+1],P[i]));g.quad(P[i],P[i+1],Q[i+1],Q[i],m,[(L,0),(L+d,0),(L+d,.5),(L,.5)]);L+=d
    def nerf(P,w,h,mat):
        P=[np.array(p,float) for p in P];R=[]
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);s=np.cross(t,[0,1,0]);s=s/np.linalg.norm(s) if np.linalg.norm(s)>.05 else np.array([1,0,0]);b=np.cross(s,t);b=b if b[1]<0 else -b
            R.append([p+s*a*w+b*c*h for a,c in((-1,0),(-.95,.35),(-.45,.55),(-.40,.9),(0,1.05),(.40,.9),(.45,.55),(.95,.35),(1,0))])
        L=0
        for a,b,p,q_ in zip(R,R[1:],P,P[1:]):
            d=np.linalg.norm(q_-p)
            for j in range(8): g.quad(a[j],b[j],b[j+1],a[j+1],mat[1] if j in(3,4) else mat[0],[(j*.1,L),(j*.1,L+d),(j*.1+.1,L+d),(j*.1+.1,L)])
            L+=d
    for t in range(3):
        zc=-t*2*B-B;P=lambda x,z,y:(x,h0+y,zc+z)
        for s in(-1,1):
            for i in range(N):
                for j in range(N*2):
                    a,b=i/N,(i+1)/N;c,d=q[j],q[j+1];C=[(a,c),(b,c),(b,d),(a,d)]
                    g.quad(*[P(s*k*A,k*l*B,H*pro(k*l)) for k,l in C],n,[(s*k*A,lg(k*l,B)+t*3.3) for k,l in C]);g.quad(*[P(k*l*A,s*k*B,H*pro(k*l)) for k,l in C],n,[(lg(k*l,A)+t*2.7,s*k*B) for k,l in C])
        S_=np.linspace(0,1,17)
        for sx in(-1,1):
            for sz in(-1,1):
                D=[P(sx*a*A,sz*a*B,H*pro(a)-.03) for a in S_];e=.62
                ruban(D,[P(sx*a*A,sz*max(a*B-e,0),H*pro(max(a*B-e,0)/B)-.03) for a in S_],'fr');ruban(D,[P(sx*max(a*A-e,0),sz*a*B,H*pro(max(a*A-e,0)/A)-.03) for a in S_],'fr')
                nerf([P(sx*a*A,sz*a*B,H*pro(a)) for a in S_],.20,.30,('orv','blonde'))
        for zz in((-B,B) if t==0 else (-B,)):
            u=np.linspace(-1,1,33);D=[P(a*A,zz,H*pro(a)-.03) for a in u];nerf([P(a*A,zz,H*pro(a)) for a in u],.26,.36,('orv','blonde'))
            for sg in(-1,1): ruban(D,[P(a*A,zz+sg*.72,H*pro(a)-.03) for a in u],'fr')
        for s in(-1,1):
            u=np.linspace(-1,1,33);nerf([P(s*(A-.05),a*B,H*pro(a)) for a in u],.14,.2,('orv','blonde'))
            for a,b in zip(u,u[1:]): g.quad(P(s*A,a*B,-h0),P(s*A,b*B,-h0),P(s*A,b*B,H*pro(b)),P(s*A,a*B,H*pro(a)),'blonde')
            g.tour_(s*(A-.12),zc-B,[(0,.32),(h0-.45,.26),(h0-.4,.36,'orv'),(h0-.1,.42,'orv'),(h0,.45,'orv')],'blonde')
        g.tour_(0,zc,[(h0+H-.42,.05),(h0+H-.40,.28,'orv'),(h0+H-.25,.46,'orv'),(h0+H-.05,.40,'orv')],'orv')
    z=-6*B;u=np.linspace(-1,1,33);tex('vit',np.asarray(v3.image('gothique',8,11,'Losanges','Bleu profond',v3.BL)).astype(float));
    for a,b in zip(u,u[1:]): g.quad((a*A,0,z),(b*A,0,z),(b*A,h0+H*pro(b),z),(a*A,h0+H*pro(a),z),'blonde')
    # la baie s'arrete a l'arc
    for a,b in zip(u,u[1:]):
        a2,b2=max(-3.4,a*3.4),min(3.4,b*3.4);y=lambda v:min(h0+H*pro(v/A)*.86,7.3);U=lambda v:(v+3.4)/6.8*8;V=lambda t:11-(t-.8)/6.6*11
        g.quad((a2,.8,z+.05),(b2,.8,z+.05),(b2,y(b2),z+.05),(a2,y(a2),z+.05),'vit',[(U(a2),V(.8)),(U(b2),V(.8)),(U(b2),V(y(b2))),(U(a2),V(y(a2)))])
    g.quad((-A,0,0),(A,0,0),(A,0,-6*B),(-A,0,-6*B),'parquet',[(-A,0),(A,0),(A,-6*B),(-A,-6*B)])
    g.rendu(out,(0.6,1.7,-.6),(0.1,6.6,-8.2),84,1000,1150,sI=0,amb=1.25,aod=.35,ss=2,ao=14)
def bandeau(d,x,y,w,t): d.rectangle((x,y,x+w,y+48),fill=(29,28,27));d.text((x+14,y+9),t,font=ft(26),fill=(236,232,220))
if __name__=='__main__':
    L=list(NOM);I=Image.new('RGB',(2060,2*1210+20),(204,201,192));d=ImageDraw.Draw(I)
    i0=int(sys.argv[1]) if len(sys.argv)>1 else None
    if i0 is not None: voute(L[i0],f'cv{i0}.png');sys.exit()
    for i,s in enumerate(L):
        x,y=20+(i%2)*1020,i//2*1220;bandeau(d,x,y+10,1000,NOM[s]);I.paste(Image.open(f'cv{i}.png'),(x,y+58))
    I.save('ciels.png');I=Image.new('RGB',(2160,2160),(204,201,192));d=ImageDraw.Draw(I)
    for i,s in enumerate(L): x,y=20+(i%2)*1070,10+i//2*1080;bandeau(d,x,y,1050,NOM[s]);I.paste(Image.fromarray(ciel(s).astype('uint8')).resize((1024,1024),0),(x+13,y+50))
    I.save('ciels-plat.png')
