from fin import *
def P(l): return [(a/16,b/16) for a,b in l]
def hor(g,x0,x1,y,z,prof,mats,**k): g.sweep([(x0,y),(x1,y)],P(prof),mats,plan=lambda u,v,w:(u,v,z+w),**k)
def ver(g,x,y0,y1,z,prof,m): g.sweep([(x,y0),(x,y1)],P(prof),m,plan=lambda u,v,w:(u,v,z+w))
CO=[(0,0),(0,1),(1.5,2),(2.5,2.4),(3.5,2.4),(4,3.4),(8,3.4),(8.6,4.6),(10,5.4),(11,7.4),(12.4,8.2),(13,9.4),(16,9.4),(16,0)]
def corniche(g,x0,x1,y,z,m='bois',f='or',dent=True):
    hor(g,x0,x1,y,z,CO,[m,m,f,m,m,m,m,m,m,m,m,m,m,m])
    if dent:
        n=int(round((x1-x0)*4))
        for i in range(n): a=x0+(i+.22)/n*(x1-x0);g.box(a,y+4.6/16,z+3.3/16,a+.14,y+7.6/16,z+4.9/16,m)
def plinthe(g,x0,x1,y,z,m='bois',f='or'): hor(g,x0,x1,y,z,[(0,0),(0,2.4),(8,2.4),(8.4,2.9),(9.4,2.9),(9.8,2.2),(11.5,1.0),(12,0)],[m,m,m,f,m,m,m,m])
def cimaise(g,x0,x1,y,z,m='bois',f='or',d='champ'): hor(g,x0,x1,y,z,[(0,0),(0,1),(1.4,1.6),(2.2,.6),(9,.6),(9.6,1.6),(10.6,1.6),(11.4,2.8),(13,3.8),(14.6,3.8),(15,3),(15,0)],[m,f,m,d,m,f,m,m,m,m,m,m])
PA=[(0,0),(1.6,0,'P'),(2.0,1.0,'F'),(3.0,1.0,'F'),(3.4,0,'F'),(4.6,-1.8,'P'),(5.6,-2.4,'P'),(6.6,-2.4,'P'),(9.4,-.8,'P')]
def panneau(g,x0,y0,x1,y1,z,m='bois',f='or',d='champ',plat=False):
    pr=[(a[0]/16,a[1]/16,*[{'P':m,'F':f}[q] for q in a[2:]]) for a in(PA if not plat else PA[:7]+[(7,-2.4,'P')])];z+=2.6/16;pr=[(0,-2.6/16)]+[(*pr[0],m)]+pr[1:];g.cadre(x0,y0,x1,y1,pr,z,d)
def tr(g,path,l,p,z,m,**k): g.sweep(path,nervure(l,p),m,plan=lambda u,v,w:(u,v,z+w),**k)
def tr2(g,path,l,p,z,m,**k): g.sweep(path,nerv2(l,p),m,plan=lambda u,v,w:(u,v,z+w),**k)
def redents(x0,x1,y,h):
    w=x1-x0;q=lambda a,b,c,n=6:[tuple((1-t)**2*a[k]+2*(1-t)*t*b[k]+t*t*c[k] for k in(0,1)) for t in[i/n for i in range(n+1)]]
    o=[]
    for s in(1,-1):
        X_=lambda u:(x0+u*w) if s==1 else (x1-u*w)
        o.append(q((X_(.05),y),(X_(.03),y+.44*h),(X_(.29),y+.40*h)));o.append(q((X_(.29),y+.40*h),(X_(.24),y+.80*h),(X_(.5),y+.80*h)))
    return o
def gothique(g,x0,n,y0,H,z,m='bois',d='creux',mand=True):
    g.quad((x0,y0,z),(x0+n,y0,z),(x0+n,y0+H,z),(x0,y0+H,z),d);yo=y0+H-(1.9 if mand else 1.05)
    hor(g,x0,x0+n,y0,z,[(0,0),(0,3.4),(2.5,3.4),(4,1.6),(4,0)],m);hor(g,x0,x0+n,y0+H-3/16,z,[(0,0),(0,1.8),(1,3),(3,3),(3,0)],m)
    for i in range(n+1): ver(g,x0+i,y0,y0+H,z,[(-1.3,0),(-1.3,1.2),(-.5,2.4),(.5,2.4),(1.3,1.2),(1.3,0)],m)
    for i in range(n):
        a=x0+i;o=ogive(a,a+1,yo,.95,6);tr(g,o,2.2,2.3,z,m);ya=max(p[1] for p in o)
        for c in redents(a,a+1,yo,ya-yo): tr(g,c,1.3,1.5,z,m,bouts=False)
        if mand:
            t=y0+H-3/16
            for s in(0,1): tr(g,bez((a+.5,ya),(a+.5,ya+.42*(t-ya)),(a+s,ya+.35*(t-ya)),(a+s,t),8),2.0,2.0,z,m)
            g.tour_(a+.5,z+.06,[(ya+.62*(t-ya)-.10,0),(ya+.62*(t-ya),.10),(ya+.62*(t-ya)+.10,0)],m,4,0)
def epi(g,x,y,z,m='bois',f='or',k=1): 
    g.tour_(x,z,[(y+a*k/16,r*k/16,*q) for a,r,*q in[(0,1.9),(4,1.9),(4.5,2.5),(5.4,2.5),(5.8,1.3,f),(6.6,1.0),(8,2.1),(9.6,2.3),(11,1.6),(11.6,.8),(12.4,1.3),(13.2,1.1),(15,0)]],m,8)
def gardecorps(g,x0,x1,y,z,m='bois',f='or'):
    n=int(x1-x0);hor(g,x0,x1,y+5/16,z,[(0,-1),(0,1),(.6,1.6),(2.4,1.6),(3,1),(3,-1),(2.4,-1.6),(.6,-1.6)],m)
    for i in range(n): a=x0+i+.5;g.box(a-.1,y,z-.1,a+.1,y+9/16,z+.1,m);epi(g,a,y+8.6/16,z,m,f,.85)
def crete(g,x0,n,y,z,m='bois'):
    hor(g,x0,x0+n,y,z,[(0,-1.6),(0,1.6),(1.6,1.6),(2.2,.8),(2.2,-.8),(1.6,-1.6)],m)
    for i in range(n): tr2(g,ogive(x0+i,x0+i+1,y+.12,.62,5),1.6,2.4,z,m)
    for i in range(n+1): epi(g,x0+i,y+.1,z,m,m,.85)
    for i in range(n): g.tour_(x0+i+.5,z,[(y+.55,.05),(y+.72,.05),(y+.76,.11),(y+.84,.05),(y+1.0,0)],m,4,0)
def feuille(g,x,y,z,th,pts,l,m):
    c,s=cos(th),sin(th);g.sweep(pts,[(-.025,-l/32),(.02,-l/40),(.045,0),(.02,l/40),(-.025,l/32)],m,plan=lambda u,v,w:(x+c*u-s*w,y+v,z+s*u+c*w))
def chapiteau(g,x,y,z,m='rouge',d='bronze',f='rouge',k=1):
    q=lambda l:[(y+a*k/16,r*k/16,*e) for a,r,*e in l]
    g.tour_(x,z,q([(0,5.2),(.6,6.2,f),(1.6,6.4,f),(2.2,5.4,f),(7,5.2,d),(11,6.4,d),(12,7.6,d)]),m,8)
    B=lambda *a:bez(*[(u*k/16,v*k/16) for u,v in a],8)
    for i in range(8): feuille(g,x,y,z,i*pi/4,B((5.4,2),(5.6,5),(5.6,7),(7.6,6.6) if i%2 else (7.4,7.4)),4.2*k,d)
    for i in range(4):
        th=pi/4+i*pi/2;c,s=cos(th),sin(th);sp=[((8.6+(2.3-2.0*t)*cos(-pi*.9+t*2.9*pi))*k/16,(9.6+(2.3-2.0*t)*sin(-pi*.9+t*2.9*pi))*k/16) for t in[j/18 for j in range(19)]]
        feuille(g,x,y,z,th,B((5.4,4),(5.6,8),(5.8,11.6),(8.4,11.9)),3*k,d);g.sweep(sp,[(-.03*k,-.09*k),(-.03*k,.09*k),(.03*k,.09*k),(.03*k,-.09*k)],d,plan=lambda u,v,w:(x+c*u-s*w,y+v,z+s*u+c*w))
    g.tour_(x,z,q([(11.9,7.2),(12.6,8.4),(14,8.8),(14.4,9.6),(16,9.6),(16,0)]),m,4,pi/4)
def faisceau(g,x,z,y0,h,m='bois',d='bois',f='bois',bague=True):
    y1=y0+h-1;g.tour_(x,z,[(y0,.28),(y1+.2,.28)],m,8)
    for i in range(4): a=pi/4+i*pi/2;g.tour_(x+.27*cos(a),z+.27*sin(a),[(y0,.115),(y1+.2,.115)],m,8)
    for i in range(4): a=i*pi/2;g.tour_(x+.29*cos(a),z+.29*sin(a),[(y0,.06),(y1+.2,.06)],m,6)
    g.tour_(x,z,[(y0+a/16,r/16,*q) for a,r,*q in[(0,9),(5,9),(6,8.2),(9,8.2),(10,7.2),(11,7.6,f),(12,7.2,f),(13.5,6.2),(14.5,5.4)]],m,8)
    if bague: 
        y=y0+h*.5;g.tour_(x,z,[(y+a/16,r/16) for a,r in[(0,5.8),(.8,7),(1.8,7.3),(2.8,7),(3.6,5.8)]],f,8)
    chapiteau(g,x,y1,z,m,d,f)
OA=[(0,-4),(0,1),(.7,1.8),(1.6,1.8),(2.2,.8),(3,1.6),(3.6,3),(4.8,3.8),(6,3),(6.4,2.2),(7.2,3.4),(8,5),(9.6,5.6),(10.4,5),(10.8,3.4),(10.8,-4)]
def archivolte(g,x0,x1,y,ys,z,m='creme',f=.8,porte=True):
    o=ogive(x0,x1,ys,f,8);g.sweep([(x0,y)]+o+[(x1,y)],P(OA),m,plan=lambda u,v,w:(u,v,z+w))
    if porte:
        c=(x0+x1)/2
        for i in range(len(o)-1): g.quad((o[i][0],ys,z-.22),(o[i+1][0],ys,z-.22),(o[i+1][0],o[i+1][1],z-.22),(o[i][0],o[i][1],z-.22),'champ')
        g.quad((x0,y,z-.22),(x1,y,z-.22),(x1,ys,z-.22),(x0,ys,z-.22),'champ')
        tr(g,[(x0+.06,y+.04)]+[(c+(p[0]-c)*.93,ys+(p[1]-ys)*.93) for p in o]+[(x1-.06,y+.04)],2.4,2,z-.22,'bois');ver(g,c,y,max(p[1] for p in o),z-.22,[(-1,0),(-1,1.6),(1,1.6),(1,0)],'bois')
        for yy in(.35,1.55): hor(g,x0+.05,x1-.05,y+yy,z-.22,[(0,0),(0,1),(.4,1.4),(1.4,1.4),(1.8,1),(1.8,0)],'fonce')
        for s in(-1,1): g.tour_(c+s*.16,z-.10,[(y+1.0,0),(y+1.02,.05),(y+1.10,.05),(y+1.12,0)],'laiton',8)
        g.box(x0,y,z-.24,x1,y+.05,z+.1,m)
def culot(g,x,y,z,m='bois',d='champ',k=1):
    q=lambda l:[(y+a*k/16,r*k/16,*e) for a,r,*e in l]
    g.tour_(x,z,q([(0,0),(0,1.6),(.6,2.2),(2.4,2.2),(3,1.8),(3.6,3),(4.4,3.2),(5.4,3.4),(7,4.4),(9,5.4),(11,6),(12,6.2),(12.6,7.2),(14,7.6),(14,8.2),(16,8.2),(16,0)]),m,4,pi/4)
    for i in range(4):
        a=i*pi/2;c,s=cos(a),sin(a)
        for e in(-1,0,1): feuille(g,x,y,z,a,[((r+.0)*k/16,v*k/16) for v,r in((4.4,3.2),(5.4,3.45),(7,4.45),(9,5.45),(11,6.05))],1.1*k,d) if e==0 else g.sweep([(e*1.0*k/16*t*3.2,(4.6+6*t)*k/16) for t in(.0,.25,.5,.75,1)],[(-.03,0),(0,.035),(.03,0)],d,plan=lambda u,v,w,c=c,s=s:(x+c*((3.2+max(0,(v/k*16-4.6))*.47)*k/16+w)-s*u,y+v,z+s*((3.2+max(0,(v/k*16-4.6))*.47)*k/16+w)+c*u))
CH=[(-5,-3.4),(-5,3.4),(-3.4,5),(3.4,5),(5,3.4),(5,-3.4),(3.4,-5),(-3.4,-5)]
def poutre(g,a,b,m='bois',s=1):   # a,b : points 3D, dans un plan vertical
    a=np.array(a,float);b=np.array(b,float);h=b-a;l=hypot(h[0],h[2]);e=np.array([h[0]/l,0,h[2]/l]) if l>1e-6 else np.array([1,0,0]);n=np.array([-e[2],0,e[0]])
    g.sweep([(0,0),(l,h[1])],[(u*s/16,v*s/16) for u,v in CH],m,plan=lambda u,v,w:tuple(a+e*u+np.array([0,v,0])+n*w))
def collier(g,x,y,z,m='bois',f='bois'):
    g.tour_(x,z,[(y+a/16,r/16) for a,r in[(0,5),(.6,7.6),(2,7.6),(3,6.2),(12,6.2),(13,7.6),(14.6,8.2),(16,8.2),(16,5)]],m,4,pi/4)
    for t in range(4):
        with g.at(x,y,z,t): g.cadre(-5/16,3.4/16,5/16,11.6/16,[(0,0),(1/16,.7/16,m),(1.6/16,0,m)],6.2/16,None);g.sweep([(0,4.6/16),(2.6/16,7.5/16),(0,10.4/16),(-2.6/16,7.5/16),(0,4.6/16)],[(-.03,0),(0,.05),(.03,0)],f,ferme=True,plan=lambda u,v,w:(u,v,6.2/16+w))
BB_=[(0,2),(1.2,2),(1.6,1.2),(2.4,1.7),(3,1.7),(3.4,1.0),(5,1.5),(6.6,2.1),(7.8,2.0),(9.6,1.2),(11,.95),(11.6,1.5),(12.2,1.5),(12.6,1.0),(13.4,1.7),(14.4,1.9)]
def balustre(g,x,y,z,m,k=1,h=1): g.tour_(x,z,[(y+a*h/16,r*k/16) for a,r in BB_],m,8)
MC=[(-1.8,-1.5),(-1.8,1.5),(-1,2.6),(.4,3),(1.5,2.3),(2.1,1),(2.1,-1),(1.5,-2.3),(.4,-3),(-1,-2.6)]
def poteau(g,x,y,z,m='bois',f='or',d='champ',boule=False,h=22):
    g.tour_(x,z,[(y+a/16,r/16,*q) for a,r,*q in[(0,6.4),(3,6.4),(3.6,5.8,f),(4.4,5.2,f),(h-3,5.2),(h-2.4,6,f),(h-1.6,6.4,f),(h-.6,6.8),(h,6.4),(h,0)]],m,4,pi/4)
    for t in range(4):
        with g.at(x,y,z,t): g.cadre(-4/16,5.6/16,4/16,(h-4)/16,[(0,0),(.7/16,.6/16,m),(1.4/16,0,m),(2/16,-.0/16,m)],5.25/16,d)
    Y=y+h/16
    if boule: g.tour_(x,z,[(Y+a/16,r/16) for a,r in[(0,3.6),(1,3.4),(1.4,2.2),(2.2,2.4)]+[(6.6-4.6*cos(t*pi/9),4.6*sin(t*pi/9)) for t in range(2,10)]],m,12)
    else: g.tour_(x,z,[(Y+a/16,r/16,*q) for a,r,*q in[(0,4.4),(1,4.6),(1.6,3,f),(2.4,2.8,f),(3.6,4.6),(5.4,5.4),(7.4,5),(9.2,3.4),(10.2,2),(11,1.7),(11.6,2.2),(12.4,1.8),(14,0)]],m,8)
def fleuron(g,x,y,z,m,k=1):
    g.tour_(x,z,[(y,.05*k),(y+.12*k,.05*k),(y+.15*k,.10*k),(y+.2*k,.05*k),(y+.42*k,0)],m,8)
    for a in range(4): feuille(g,x,y,z,a*pi/2,bez((.04*k,.10*k),(.16*k,.12*k),(.22*k,.26*k),(.12*k,.30*k),6),2*k,m)
# ---------- sols : dessin net, texture melangee, chaque dalle a sa nuance
SS=4
def sol(fn,w,h,noms,seed=3,usure=.10):
    N=32*SS;z,x=np.mgrid[:h*N,:w*N];x=(x+.5)/N;z=(z+.5)/N;mat,cle=fn(x,z,w,h);rr=np.random.default_rng(seed).normal(0,1,4096)
    A=np.zeros((h*N,w*N,3),'float32')
    lx=np.arange(w*N)//SS;lz=np.arange(h*N)//SS
    for i,n in enumerate(noms):
        t=TX[n].astype('float32');q=t[np.ix_(lz%t.shape[0],lx%t.shape[1])];A=np.where((mat==i)[...,None],q,A)
    nu=1+usure*rr[(cle.astype(int)*7919)%4096]*(mat!=len(noms)-1);A*=nu[...,None]
    return A.reshape(h*32,SS,w*32,SS,3).mean((1,3))
def bd(v): return np.abs(v-np.rint(v))
J=.035
def s_hexa(x,z,w,h):
    a,b=1.0,.88;best=np.full(x.shape,9.);sec=best.copy();c=np.zeros(x.shape);
    for j in range(-1,int(h/(b*.866))+2):
        for i in range(-1,w+2):
            d=np.hypot(x-(i+(j%2)*.5),(z-j*b)*1.0);m=d<best;sec=np.where(m,best,np.minimum(sec,d));c=np.where(m,(i+50)*61+(j+50),c);best=np.where(m,d,best)
    return np.where(sec-best<J*1.6,2,np.where((c*13)%7<1,1,0)),c
def s_los(x,z,w,h):
    u=x/1.5;v=z/1.0;a=bd(u)*2;b=bd(v)*2;q=a+b;i=np.rint(u);j=np.rint(v);k=np.where(q<.8,1,0);c=np.where(q<.8,i*31+j*7+900,np.floor(u)*57+np.floor(v)*3+77)
    return np.where((np.abs(q-.8)<.045)|((q>.8)&((np.abs(bd(u-.5)*1.5)<J/2)|(bd(v-.5)<J/2)&False)|((q>.8)&(bd(u)*1.5<J/2))|((q>.8)&(bd(v)<J/2))),2,k),c
def s_opus(x,z,w,h):
    X_=x%2;Z_=z%2;R=[(0,0,1.25,1.25,0),(1.25,0,.75,.75,1),(1.25,.75,.75,1.25,0),(0,1.25,.75,.75,1),(.75,1.25,.5,.75,0)];m=np.full(x.shape,0);c=np.zeros(x.shape);e=np.full(x.shape,9.)
    for n,(a,b,p,q,k) in enumerate(R):
        s=(X_>=a)&(X_<a+p)&(Z_>=b)&(Z_<b+q);m=np.where(s,k,m);c=np.where(s,np.floor(x/2)*97+np.floor(z/2)*13+n*5,c);e=np.where(s,np.minimum(np.minimum(X_-a,a+p-X_),np.minimum(Z_-b,b+q-Z_)),e)
    return np.where(e<J/2,2,m),c
def s_ecail(x,z,w,h):
    m=np.zeros(x.shape,int);c=np.zeros(x.shape)
    for j in range(h*2+2,-3,-1):
        i=np.rint(x-(j%2)*.5);d=np.hypot(x-(j%2)*.5-i,z-j*.5);s=(d<.56)&(z>=j*.5-.02);m=np.where(s,np.where(d>.52,2,np.where((d>.27)&(d<.33),1,0)),m);c=np.where(s,i*41+j*17+300,c)
    return m,c
def s_chev(x,z,w,h):
    k=np.floor(x);u=x-k;v=z+np.where(k%2==0,u,1-u)*.8;l=np.floor(v/.25);return np.where((v/.25-l<.10)|(u<.02)|(u>.98),2,(l+k)%2),k*71+l*3+500
def s_vers(x,z,w,h):
    X_=x%2;Z_=z%2;e=np.minimum(np.minimum(X_,2-X_),np.minimum(Z_,2-Z_));a=(X_+Z_)/.62;b=(X_-Z_)/.62;ta=bd(a)*.62;tb=bd(b)*.62;m=np.where(e<.16,0,np.where((ta<.10)|(tb<.10),0,1));j=(np.abs(e-.16)<.018)|((e>.16)&((np.abs(ta-.10)<.014)&(tb>.10)|(np.abs(tb-.10)<.014)))
    return np.where(j,2,m),np.floor(x/2)*9+np.floor(z/2)*31+np.where(e<.16,0,np.rint(a)*3+np.rint(b)*11+60)
def motif(kind,a,t):
    """bande de 1 bloc : a le long, t en travers (0-1), a compte en motifs entiers"""
    q=np.abs(t-.5);f=a%1-.5
    if kind=='entrelacs':
        c=np.abs(f)*1.25+q*1.5;c2=np.abs((a+.5)%1-.5)*1.25+q*1.5;l=(np.abs(c-.47)<.05)|(np.abs(c2-.47)<.05);v=np.where(l,2,np.where((c<.17)|(c2<.17),1,0))
    elif kind=='losanges': c=np.abs(f)*2+q*3.1;v=np.where(np.abs(c-.86)<.08,2,np.where(c<.30,2,np.where(c<.86,1,0)));v=np.where((c>.94)&(q<.02),2,v)
    elif kind=='tresse':
        s1=.5+.2*np.sin(a*2*np.pi);s2=1-s1;d1=np.abs(t-s1)*.8;d2=np.abs(t-s2)*.8;ov=np.sin(a*2*np.pi+np.pi/2)>0;L1=np.where(d1<.045,1,np.where(d1<.075,2,-1));L2=np.where(d2<.045,1,np.where(d2<.075,2,-1));v=np.where(ov,np.where(L1>=0,L1,L2),np.where(L2>=0,L2,L1));v=np.where(v<0,np.where(np.hypot((a%.5-.25),q)<.05,2,0),v)
    elif kind=='grecque':
        u=(a%1)*9;w_=(t-.19)/.62*9;g=["#########","#.......#","#.#####.#","#.#...#.#","#.#.###.#","#.#.....#","#.#######","#........","########."];M=np.array([[c=='#' for c in l] for l in g]);ui=np.clip(u.astype(int),0,8);wi=np.clip(w_.astype(int),0,8);v=np.where((w_>=0)&(w_<9)&M[wi,ui],2,0)
    else: v=np.where((q>.12)&(q<.16),2,np.where(q<=.12,1,0))
    return np.where((t<.10)|(t>.90),2,np.where((t<.15)|(t>.85),1,v))
def s_frise(kind,plein=0):
    def fn(x,z,w,h):
        dx=np.minimum(x,w-x);dz=np.minimum(z,h-z);t=np.minimum(dx,dz);ho=dz<=dx;a=np.where(ho,x,z);v=motif(kind,a,t);c=np.full(x.shape,3.)
        co=(dx<1)&(dz<1);e=np.maximum(np.abs(dx-.5),np.abs(dz-.5));r=np.hypot(dx-.5,dz-.5);y=np.abs(dx-.5)+np.abs(dz-.5);vc=np.where(e>.40,2,np.where(e>.35,1,np.where(np.abs(r-.27)<.03,2,np.where(y<.14,2,np.where(r<.24,1,0)))));v=np.where(co,vc,v)
        i=t>=1;jx=np.floor((x-1)/2);jz=np.floor((z-1)/2.);return np.where(i,np.where((bd((z-1)/2)*2<J/2)|(bd((x-1)/2)*2<J/2),2,plein),v),np.where(i,jx*37+jz*5+200,c)
    return fn
def s_med(x,z,w,h):
    a=(x-w/2)/(w/2);b=(z-h/2)/(h/2);R=min(w,h)/2;r=np.hypot(a,b);e=(1-r)*R;n=round(pi*(w+h)/2-3);an=(np.arctan2(b,a)/(2*pi)*n)%n;v=motif('losanges',an,np.clip(e,0,1));v=np.where(e>=1,0,v);c=np.where(e>=1,(a>0)*3+(b>0)*7+40,1)
    v=np.where((e>=1)&((np.abs(x-w/2)<J/2)|(np.abs(z-h/2)<J/2)),2,v);v=np.where((e>1.5)&(e<1.56),2,v);return np.where(e<0,-1,v),c
def poser_sol(g,nom,A,x,z,y=0): 
    TX[nom]=np.clip(A,0,255).astype('uint8');h,w=A.shape[0]/32,A.shape[1]/32;g.quad((x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h),nom,[(0,0),(w,0),(w,h),(0,h)])

def combler(g,o,yt,z,m,e=.55):
    """bouche le mur autour d'un arc, sous la moulure"""
    c=(o[0][0]+o[-1][0])/2;y0=o[0][1];q=[(c+(x-c)*(1+e/abs(o[0][0]-c)),y0+(y-y0)*(1+e/2/abs(o[0][0]-c))) for x,y in o]
    for a,b in zip(q,q[1:]): g.quad((a[0],a[1],z),(b[0],b[1],z),(b[0],yt,z),(a[0],yt,z),m)
    return q[0][0],q[-1][0]
