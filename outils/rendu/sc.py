from pc import *
q=sys.argv[1:] or list('abcdefg');OUT='/tmp/e/f/'
def murp(g,x0,x1,y0,y1,z,m='mur'): g.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),m)
def plan(g,x0,z0,x1,z1,m,y=0): g.quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),m)
if 'a' in q:
    g=G();plan(g,-14,-1,30,14,'parquet');xa,xb=combler(g,ogive(7,9,2.2,.8,8),6,-.02,'mur',.45);murp(g,-14,xa,0,14,-.02);murp(g,xb,30,0,14,-.02);murp(g,xa,xb,6,14,-.02)
    plinthe(g,-4,4,0,0);[panneau(g,-4+2*i,.75,-2+2*i,2.75,0) for i in range(4)];cimaise(g,-4,4,2.75,0);gardecorps(g,-4,4,3.68,.12)
    archivolte(g,7,9,0,2.2,0)
    gothique(g,12,8,0,5,.02);corniche(g,12,20,5,.02,f='bois');crete(g,12,8,6,.35)
    for x in(-4.4,4.4,11.6,20.4): faisceau(g,x,.35,0,6)
    g.rendu(OUT+'a.png',(8,3.3,11.5),(8,3.1,0),58,1600,800)
if 'b' in q:
    g=G();plan(g,-1,-1,13,23,'parquet');murp(g,-1,13,0,2.2,0);xa,xb=combler(g,arc(6,5.2,3,pi,0,14),10,0,'mur',.4);murp(g,-1,xa,2.2,12,0);murp(g,xb,13,2.2,12,0);murp(g,xa,xb,10,12,0)
    for x in(0,12): g.quad((x,0,0),(x,0,23),(x,12,23),(x,12,0),'mur')
    # fenetre cintree
    o=[(3,2.2),(3,5.2)]+arc(6,5.2,3,pi,0,14)[1:]+[(9,2.2)];g.sweep(o,P(OA),'creme',plan=lambda u,v,w:(u,v,w))
    for i in range(1,13): 
        x=3+i*.46;yy=5.2+sqrt(max(0,9-(x-6)**2));g.box(x-.02,2.2,-.2,x+.02,yy,-.14,'plomb')
        y=2.2+i*.46;ww=3 if y<5.2 else sqrt(max(0,9-(y-5.2)**2));g.box(6-ww,y-.02,-.2,6+ww,y+.02,-.14,'plomb')
    murp(g,3,9,2.2,8.2,-.17,'nuit')
    for x in(5,7): ver(g,x,2.2,8.0,-.17,[(-1.4,0),(-1.4,2),(-.6,3),(.6,3),(1.4,2),(1.4,0)],'bois')
    hor(g,3,9,5.1,-.17,[(-1.4,0),(-1.4,2),(-.6,3),(.6,3),(1.4,2),(1.4,0)],'bois')
    for z in(2.5,7.5,12.5,17.5):
        poutre(g,(0,9.2,z),(12,9.2,z))
        for x in(.35,11.65): poutre(g,(x,0,z),(x,9,z));collier(g,x,3.9,z);collier(g,x,7.9,z);g.tour_(x,z,[(0,.42),(.5,.42),(.6,.34)],'bois',4,pi/4)
        for r1,h1,y1 in((5.45,3.4,4.8),(5.75,4.05,5.0)): g.sweep(arc(6,y1,r1,pi,0,20,h1),nerv2(5,8 if r1<5.6 else 9),'bois',plan=lambda u,v,w,z=z:(u,v,z+w))
        for x in(3,6,9):
            yy=4.8+3.4*sqrt(1-((x-6)/5.45)**2);culot(g,x,yy-1.15,z);poutre(g,(x,yy-.2,z),(x,9,z),s=.8);g.tour_(x,z,[(yy+.62,.3),(yy+.68,.42),(yy+.8,.42),(yy+.86,.3)],'bois',4,pi/4)
    for x in(.35,11.65):
        poutre(g,(x,9.2,0),(x,9.2,22))
        for z in(2.5,7.5,12.5): 
            for s in(1,-1): poutre(g,(x,6.2,z),(x,9,z+2.4*s),s=.7)
    for z in range(0,44): g.box(0,9.75,z*.5,12,9.85,z*.5+.42,'champ')
    for x in(3,6,9): poutre(g,(x,9.55,0),(x,9.55,22),s=.8)
    plan(g,0,0,12,22,'sombre',9.95)
    g.rendu(OUT+'b.png',(6.8,2.1,21),(5.9,5.7,6),66,1600,900,sun=(-.15,.35,.9),amb=1.15,sI=.35,aod=1.6)
if 'c' in q:
    g=G();TX['dal']=np.clip(sol(s_opus,8,8,('creme','brune','fonce')),0,255).astype('uint8');plan(g,-14,-14,24,20,'dal');murp(g,-14,24,0,16,-6)
    n=4
    for i in range(n):
        g.box(4+i,0,-1,5+i,i+.44,5,'creme')if 0 else None
        for a,h in((0,.5),(.5,1)):
            x=4+i+a;y=i+h;g.box(x,0,0,9 if 0 else x+.5,y-.1,4,'brune');g.box(x-.06,y-.1,-.0,x+.5,y,4,'creme')
    g.box(8,0,-5,16,3.9,4,'brune');g.box(8,3.9,-5,16.05,4,4.05,'creme')
    def rampe(z,m='bois',d='bois',f='or'):
        L_=[(-.2,1.12),(.0,1.12),(4,5.12),(4.2,5.12)]
        with g.at(4,0,z):
            g.sweep([(0,1.28),(4.05,5.33)],P(MC),m);g.sweep([(0,1.13),(4.05,5.18)],P([(-.7,-1),(-.7,1),(.5,1),(.5,-1)]),f)
            g.sweep([(-.05,.12),(4.05,4.22)],P([(-2.6,-1.4),(-2.6,1.4),(4.2,1.4),(4.8,2.2),(6,2.2),(6.6,1.4),(6.6,-1.4),(6,-2.2),(4.8,-2.2),(4.2,-1.4)]),m)
            for i in range(12): x=(i+.6)/3;b=x+.58;balustre(g,x,b-.06,0,d,1,.80)
    for z in(.25,3.75): rampe(z);poteau(g,3.65,0,z);poteau(g,8.35,4,z)
    def droit(x0,x1,y,z,tour=0,m='bois',d='bois',f='or',pas=3,k=1,bh=1):
        l=x1-x0;hor(g,x0,x1,y+1.12,z,MC,m);hor(g,x0,x1,y,z,[(0,-2.4),(0,2.4),(1.4,2.4),(2.2,1.6),(3,1.6),(3,-1.6),(2.2,-1.6),(1.4,-2.4)],m);hor(g,x0,x1,y+.97,z,[(-.6,-1),(-.6,1),(.6,1),(.6,-1)],f)
        nb=int(round(l*pas))
        for i in range(nb): balustre(g,x0+(i+.5)*l/nb,y+.18,z,d,k,.88)
    droit(8.7,15,4,3.75);poteau(g,15.4,4,3.75)
    with g.at(15.4,0,3.75,1): droit(.35,6,4,0)
    with g.at(8.35,0,0,1): droit(.1,5,4,0)
    # balustrade de pierre a arcades
    def pierre(x0,x1,y,z,m='rouge',d='creme'):
        hor(g,x0,x1,y,z,[(0,-4.4),(0,4.4),(2,4.4),(3,3.4),(4,3.4),(4,-3.4),(3,-3.4),(2,-4.4)],m);hor(g,x0,x1,y+1.0,z,[(0,-3),(0,3),(1,4.4),(2.6,4.8),(4,4.2),(4.6,3),(4.6,-3),(4,-4.2),(2.6,-4.8),(1,-4.4)],m)
        nb=int(round(x1-x0))
        for i in range(nb):
            a=x0+i*(x1-x0)/nb;w=(x1-x0)/nb;balustre(g,a+w/2,y+.24,z,d,1.55,.62);g.box(a+w/2-.13,y+.78,z-.12,a+w/2+.13,y+1.0,z+.12,d)
        for i in range(nb+1):
            c=x0+i*(x1-x0)/nb;A=arc(c,y+.72,.37,pi,0,8,.22);A=[p for p in A if x0<=p[0]<=x1]
            for u,v in zip(A,A[1:]):
                for s in(-.10,.10): g.quad((u[0],u[1],z+s),(v[0],v[1],z+s),(v[0],y+1.0,z+s),(u[0],y+1.0,z+s),d)
                g.quad((u[0],u[1],z-.1),(v[0],v[1],z-.1),(v[0],v[1],z+.1),(u[0],u[1],z+.1),d)
    pierre(-3.6,3.3,0,0.25);poteau(g,-4,0,.25,'rouge','creme','creme',True,20)
    with g.at(-4,0,.25,3): pierre(.4,6,0,0)
    poteau(g,-4,0,6.6,'rouge','creme','creme',True,20)
    for i,x in enumerate(range(8,16)): pass
    [panneau(g,8.6+i*1.85,.6,8.6+i*1.85+1.85,3.7,4.0) for i in range(4)];hor(g,8.2,16,0,4.0,[(0,0),(0,2.4),(8,2.4),(9.6,0)],'bois')
    g.rendu(OUT+'c.png',(4.6,4.4,14.6),(6.2,2.7,2),46,1600,900)
if 'd' in q:
    g=G();plan(g,-14,-8,32,14,'parquet');murp(g,-14,32,0,16,-6);murp(g,-1.2,19.2,7.9,16,-.02)
    gothique(g,-1,19,5.9,1.6,.0,mand=False);corniche(g,-1.2,18.2,7.45,0,f='bois');g.box(-1,5.7,-.3,18,5.92,.3,'bois')
    for x in(-.6,8.5,17.6): faisceau(g,x,.0,0,5.9)
    # dentelle : grand arc et lobes
    W,H_=8.2,3.5;x0,y0=-.1+.0,2.2;hf=bez((0,0),(0,.62*H_),(.20*W,.90*H_),(W/2,H_),40);L_=[0]
    for a,b in zip(hf,hf[1:]): L_.append(L_[-1]+hypot(b[0]-a[0],b[1]-a[1]))
    def pos(s,dp):
        s=min(max(s,0),1)*L_[-1];i=max(1,min(40,int(np.searchsorted(L_,s))));t=(s-L_[i-1])/(L_[i]-L_[i-1]);a,b=np.array(hf[i-1]),np.array(hf[i]);p=a+(b-a)*t;v=(b-a)/np.linalg.norm(b-a);return (p[0]+v[1]*dp,p[1]-v[0]*dp)
    for mir in(0,1):
        with g.at(x0+(W if mir else 0),y0,0,0,mir):
            tr2(g,hf[::2],5,8,0,'sombre');T_=[(0,.12),(.34,.98),(.68,.98),(1.0,.20)]
            for (s0,d0),(s1,d1) in zip(T_,T_[1:]):
                def cu(f,ex=0): 
                    li=d0+(d1-d0)*f;return pos(s0+(s1-s0)*f,li-(li-.16)*sin(pi*f)**.62+ex)
                F_=[i/18 for i in range(19)];tr2(g,[cu(f) for f in F_],2.6,5,0,'sombre')
                re=lambda f:.10+.22*max(0,1-abs(f-1/3)/.17,1-abs(f-2/3)/.17)**2 if .04<f<.96 else 0
                tr2(g,[cu(f,re(f)) for f in[i/30 for i in range(31)]],1.5,3,0,'sombre')
            for s,dp in T_[1:3]:
                a=pos(s,dp)
                for e in(-.075,.075): b=pos(s+e,.05);c=pos(s+e*.25,.5);tr2(g,bez(b,c,c,a,8),1.7,3.4,0,'sombre')
                g.tour_(a[0],0,[(a[1]-.26,0),(a[1]-.2,.06),(a[1]-.1,.14),(a[1]+.02,.15),(a[1]+.1,.08)],'bois',8)
    g.tour_(4.0,0,[(5.0,0),(5.08,.08),(5.2,.17),(5.35,.17),(5.45,.12),(5.9,.12)],'bois',8)
    # claustra
    X0=9;gothique(g,X0,8,0,1.3,.0,mand=False,m='bois');hor(g,X0,X0+8,1.3,0,[(0,-3),(0,3),(1,4),(2.4,4),(3,3),(3,-3),(2.4,-4),(1,-4)],'bois')
    for i in range(9):
        g.tour_(X0+i,0,[(1.48,.14),(1.56,.14),(1.62,.075),(2.3,.075),(2.34,.11),(2.42,.11),(2.46,.07),(3.0,.07),(3.05,.12),(3.13,.12),(3.17,.06),(5.8,.05)],'bois',8)
    for i in range(8):
        o=ogive(X0+i,X0+i+1,3.12,.95,7);tr2(g,o,2.2,4,0,'bois');[tr2(g,c,1.4,2.6,0,'bois') for c in redents(X0+i,X0+i+1,3.12,.8)]
    for k in(0,4):
        for m_ in(0,1):
            with g.at(X0+k+(4 if m_ else 0),0,0,0,m_): tr2(g,bez((0,3.4),(0,4.35),(1.0,4.55),(1.45,4.72),9)+bez((1.45,4.72),(1.8,4.85),(1.98,5.05),(2,5.5),7)[1:],3.4,6,0,'bois')
        fleuron(g,X0+k+2,5.35,0,'bois',1.1)
    for i in range(16): tr2(g,arc(X0+.25+i*.5,5.62,.2,0,2*pi,12),1.2,2.4,0,'bois',ferme=True)
    g.rendu(OUT+'d.png',(8.5,3.5,11),(8.5,4,0),56,1600,860)
TT=('creme','brune','fonce');TR=('creme','rouge','fonce')
if 'e' in q:
    g=G();plan(g,-2,-2,42,16,'fonce',-.05)
    for i,(f,m) in enumerate(((s_hexa,TT),(s_los,TT),(s_opus,TT),(s_ecail,TT),(s_chev,('bois','champ','sombre')),(s_vers,('bois','champ','sombre')))): poser_sol(g,f'S{i}',sol(f,6,6,m),i*6.5,0)
    for i,k in enumerate(('entrelacs','losanges','tresse','grecque','filets')): poser_sol(g,f'F{i}',sol(s_frise(k),6,6,TR),i*6.5,6.5)
    A=sol(s_med,6,6,TR);z,x=np.mgrid[:192,:192];A=np.where((np.hypot(x-95.5,z-95.5)>96)[...,None],TX['fonce'][np.arange(192)%128][:,np.arange(192)%128],A);poser_sol(g,'M',A,32.5,6.5)
    g.rendu(OUT+'e.png',(19.25,30,6.26),(19.25,0,6.25),24.6,1920,640,aod=.4,ss=3,ao=6)
if 'f' in q:
    g=G();H=26;A=sol(s_los,12,H,TT)
    def met(k,x,z,w,h,fn): 
        B=sol(fn,w,h,TT,seed=k);A[z*32:(z+h)*32,x*32:(x+w)*32]=B
    met(5,3,15,6,8,s_frise('entrelacs'));met(6,3,1,6,7,s_frise('entrelacs'));B=sol(s_med,8,5,TT);zz,xx=np.mgrid[:160,:256];ma=(np.hypot((xx-127.5)/128,(zz-79.5)/80)<1)[...,None];A[9*32:14*32,2*32:10*32]=np.where(ma,B,A[9*32:14*32,2*32:10*32])
    fi=TX['fonce'].astype(float)
    for x in(40,46,338,344): A[:,x:x+2]=fi[np.arange(H*32)%128][:,:2]
    poser_sol(g,'GAL',A,0,0);murp(g,-1,18,0,12,0);g.quad((17,-5,0),(17,-5,H),(17,12,H),(17,12,0),'mur')
    with g.at(0,0,H,1):
        murp(g,0,H,2.6,12,0,'creme');plinthe(g,0,H,0,0,'rouge','fonce');cimaise(g,0,H,2.6,0,'rouge','fonce','breche')
        for i in range(8): panneau(g,i*3.25,.75,3.25+i*3.25,2.6,-.1,'rouge','fonce','breche')
    for z in(4,10.4,16.8): faisceau(g,.5,z,0,9,'rouge','bronze','rouge')
    def pierre(x0,x1,y,z,m='rouge',d='creme'):
        hor(g,x0,x1,y,z,[(0,-4.4),(0,4.4),(2,4.4),(3,3.4),(4,3.4),(4,-3.4),(3,-3.4),(2,-4.4)],m);hor(g,x0,x1,y+1.0,z,[(0,-3),(0,3),(1,4.4),(2.6,4.8),(4,4.2),(4.6,3),(4.6,-3),(4,-4.2),(2.6,-4.8),(1,-4.4)],m);nb=int(round(x1-x0));w=(x1-x0)/nb
        for i in range(nb): a=x0+i*w;balustre(g,a+w/2,y+.24,z,d,1.55,.62);g.box(a+w/2-.13,y+.78,z-.12,a+w/2+.13,y+1.0,z+.12,d)
        for i in range(nb+1):
            c=x0+i*w;AA=[p for p in arc(c,y+.72,w/2-.13,pi,0,8,.22) if x0<=p[0]<=x1]
            for u,v in zip(AA,AA[1:]):
                for s in(-.10,.10): g.quad((u[0],u[1],z+s),(v[0],v[1],z+s),(v[0],y+1.0,z+s),(u[0],y+1.0,z+s),d)
                g.quad((u[0],u[1],z-.1),(v[0],v[1],z-.1),(v[0],v[1],z+.1),(u[0],u[1],z+.1),d)
    with g.at(11.5,0,H,1):
        for i in range(4): pierre(i*6.4+.4,i*6.4+6,0,0)
    for i in range(5): poteau(g,11.5,0,H-i*6.4,'rouge','creme','rouge',True,21)
    g.rendu(OUT+'f.png',(6.4,3.7,25.6),(5.7,.5,14),64,1600,900)
if 'g' in q:
    g=G();TX['hx']=np.clip(sol(s_hexa,20,14,TT),0,255).astype('uint8');poser_sol(g,'hx2',TX['hx'].astype(float),-2,0);murp(g,-2,18,0,11,-.02,'creme')
    plinthe(g,-1,17,0,0,'rouge','fonce');cimaise(g,-1,17,.75,0,'rouge','fonce','breche')
    for x0 in(1.1,9.7):
        w=5.2;panneau(g,x0,2,x0+w,4.9,0,'creme','fonce','royal',True);o=arc(x0+w/2,5.1,w/2-.15,pi,0,18);c=(x0+w/2,5.1)
        for a,b in zip(o,o[1:]): g.quad((c[0],c[1],.02),(a[0],a[1],.02),(b[0],b[1],.02),(c[0],c[1],.02),'royal')
        ph=[(x0+.15,5.1)]+o[1:-1]+[(x0+w-.15,5.1)];g.sweep([*o,o[0]],P([(-2.4,-2),(-2.4,1),(-1.6,2),(-.6,2),(0,.9),(.8,.9),(1.4,2.6),(3,2.6),(3.4,0),(3.4,-2)]),['creme','creme','fonce','creme','creme','creme','creme','creme','creme','creme'],ferme=True,plan=lambda u,v,w_:(u,v,w_))
    # miroir ovale et cadre
    cx,cy=3.7,3.45;el=[(cx+.72*cos(t*pi/12),cy+1.0*sin(t*pi/12)) for t in range(25)]
    for a,b in zip(el,el[1:]): g.quad((cx,cy,.12),(a[0],a[1],.12),(b[0],b[1],.12),(cx,cy,.12),'glace')
    g.sweep(el,P([(-3,0),(-3,2),(-2,3.4),(-.8,3.4),(0,2),(.8,1.4),(.8,0)]),['laiton','laiton','laiton','or','laiton','or','laiton'],ferme=True,plan=lambda u,v,w:(u,v,w+.05))
    for s in(1,-1): 
        for e in(-1,1): g.sweep(bez((cx,cy+s*1.05),(cx+e*.1,cy+s*1.45),(cx+e*.5,cy+s*1.4),(cx+e*.42,cy+s*1.12),8),nervure(2.2,3),'laiton',plan=lambda u,v,w:(u,v,w+.05))
        g.tour_(cx,.12,[(cy+s*1.15-.12,0),(cy+s*1.15,.12),(cy+s*1.15+.16,0)],'or',8)
    g.cadre(10.8,2.55,13.8,4.45,[(0,.0),(0,.2,'laiton'),(.05,.28,'laiton'),(.14,.28,'laiton'),(.2,.18,'laiton'),(.24,.22,'or'),(.28,.14,'or')],.0,'vert')
    corniche(g,-1.4,17.4,8,0,'rouge','fonce')
    for x in(0,8,16): faisceau(g,x,.35,0,8,'rouge','bronze','fonce')
    # grand chapiteau suspendu
    k=2.6;chapiteau(g,4.1,6.6,3.4,'rouge','bronze','fonce',k);g.tour_(4.1,3.4,[(6.6+a/16,r/16,*e) for a,r,*e in[(-15,0),(-14.4,2.6),(-12,5.4,'bronze'),(-9,8.6,'bronze'),(-6.6,10.6,'bronze'),(-6,12),(-4.4,12.4),(-3.6,11),(-2.4,10.8),(-1.4,13),(0,14)]],'rouge',12);g.box(2.5,9.2,1.8,5.7,11,5,'rouge')
    poteau(g,11.8,0,6.2,'rouge','fonce','rouge',True,24)
    g.rendu(OUT+'g.png',(8,3.8,13.2),(8,3.9,0),57,1600,900)
