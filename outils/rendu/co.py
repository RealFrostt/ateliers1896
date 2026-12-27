"""colonnes detaillees et balustrades variees : au plus 40 faces par bloc, le reste est peint"""
from eq import *
def octo(g,x,y0,y1,z,r0,r1,t,garde,uvh=None):
    a=.62;P8=lambda r,y:[(x+sx*r,y,z+sz*r) for sx,sz in((-a,1),(a,1),(1,a),(1,-a),(a,-1),(-a,-1),(-1,-a),(-1,a))];A,B=P8(r0,y0),P8(r1,y1)
    for i in range(8):
        j=(i+1)%8;p=(A[i],A[j],B[j],B[i])
        if not garde(p): continue
        l=hypot(A[i][0]-A[j][0],A[i][2]-A[j][2]);m=hypot(B[i][0]-B[j][0],B[i][2]-B[j][2]);h=hypot(y1-y0,r1-r0)
        # deux moities de trapeze autour de l'axe : le milieu de la face reste vertical
        for u0,u1 in((-1,0),(0,1)):
            f=lambda P,Q,u:tuple(P[k]+(Q[k]-P[k])*(u+1)/2 for k in range(3));g.quad(f(A[i],A[j],u0),f(A[i],A[j],u1),f(B[i],B[j],u1),f(B[i],B[j],u0),t,[(.5+u0*l/2,1),(.5+u1*l/2,1),(.5+u1*m/2,1-h),(.5+u0*m/2,1-h)])
        C[0]+=1
def ombre(b,k): return nom(b*k[...,None])
def base_(T,H=32): y,x=np.mgrid[:H,:32];return TX[T].astype(float)[y%256,x%256],x+.5-16,H-(y+.5)
def fut(T,genre):
    b,x,y=base_(T);k=np.ones(x.shape)
    if genre=='cannele': return cannel(T)
    if genre=='faisceau':          # trois joncs par face
        for c,r in((0,3.4),(-5.4,2.4),(5.4,2.4)): u=(x-c)/r;k=np.where(np.abs(u)<1,np.where(u<-.55,.92,np.where(u<-.05,1.26,np.where(u<.45,1.02,.70))),k)
        k=np.where((np.abs(np.abs(x)-3.5)<.6)|(np.abs(np.abs(x)-8.2)<.8),.36,k)
    if genre=='torse': v=((x*1.0+y*.75)%8);k=np.where(v<1.4,.42,np.where(v<3,.8,np.where(v<5,1.05,1.26)))
    return ombre(b,k)
def feuillage(T,h,genre='godrons'):
    """corbeille du chapiteau, sans feuille centrale fendue"""
    b,x,y=base_(T);k=np.full(x.shape,.62);X=x-.0
    if genre=='godrons':       # joncs verticaux arrondis en haut, puis un rang de perles
        u=((X+16)%4)-2;H=h*.66;top=H-1.5*(np.abs(u)/2)**2;M=y<top;k=np.where(M,np.where(np.abs(u)>1.4,.46,np.where(u<-.3,1.20,np.where(u<.7,1.,.78))),.42);k=np.where((y>=top)&(y<top+1.1),.34,k)
        v=((X+16)%4)-2;yy=y-(h*.66+3.2);d=np.hypot(v,yy);k=np.where(d<1.75,np.where(v+(-yy)*1.0<-.2,1.26,np.where(d<1.1,1.02,.70)),np.where((y>h*.66+1.2)&(y<h*.66+5.4),.44,k));k=np.where(y>=h*.66+5.4,np.where(y<h*.66+6.6,1.15,.8),k)
    if genre=='entrelacs':     # ruban croise en losanges, un bouton dans chacun
        for s in(1,-1):
            q=((X*s+y*.9+64)%8)-4;k=np.where(np.abs(q)<1.0,np.where(q<0,1.22,.86),np.where((np.abs(q)<1.9),np.minimum(k,.48),k))
        k=np.where(y<1.6,1.1,np.where(y<2.6,.45,k));k=np.where(y>h-2,1.12,np.where(y>h-3.2,.45,k))
    if genre=='palmes':        # petites palmes etroites cote a cote, nervures en chevrons
        for dy,cl in((0,.80),(-h*.42,1.05)):
            c0=0 if dy==0 else 2.7;u=((X+16+c0)%5.4)-2.7;v=(y-dy*0)/(h*(.96 if dy==0 else .58));w=2.45*np.sqrt(np.clip(1-np.clip(v,0,1)**3.2,0,1));M=(np.abs(u)<w)&(v<1);n=((y+np.abs(u)*1.3)%3.2);q=np.where(n<1,.66,np.where(u<0,1.18,.92))*cl;k=np.where(M,q,np.where((np.abs(u)<w+.9)&(v<1.05),.36,k))
    return ombre(b,k)
def volute(T):
    p=Pan(1,1,T,'ore');cx,cy=.70,.66;t=np.linspace(0,1,70);R=.235-.205*t;an=pi*.62-t*4.4*pi
    p.trait([(.16,.80),(.36,.90),(.56,.915)],1.9);p.trait(list(zip(cx+R*np.cos(an),cy+R*np.sin(an))),1.75);p.trait([(.16,.12),(.26,.40),(.42,.56),(.52,.60)],1.6);p.tour(cx,cy-.055,[(0,1.),(1,1.8),(2.6,1.8),(3.6,1.)],1);return p.fini()
def panneauT(T,D='t_d',O='ore'):
    b,x,y=base_(T);d,_,_=base_(D);e=np.minimum(16-np.abs(x),np.minimum(y,32-y));k=np.where(e<5,1.,np.where(e<6.2,.45,np.where(e<7.4,1.22,1.)));A=np.where((e>=6.2)[...,None],d,b);return nom(A*k[...,None])
def col(g,x,y,z,h,garde,T='t_p',D='t_d',genre='cannele',chap='godrons'):
    G_=garde;s=fut(T,genre);b0=y+.80;t1=y+h-1.0;yy=b0;r=.30 if genre!='faisceau' else .33
    while yy<t1-1e-6: e=min(t1,floor(yy+1e-6)+1);octo(g,x,yy,e,z,r,r,s,G_);yy=e
    n1=C[0]
    sb=lambda a,b_,c,d_,e,f,t,fc: [boite(g,a,b_,c,d_,e,f,t,q) for q in fc if G_([(a if q!='e' else d_,b_,c if q!='s' else f),(d_ if q!='w' else a,e,f if q!='n' else c)])]
    sb(x-.5,y,z-.5,x+.5,y+.30,z+.5,panneauT(T,D) if 0 else T,'nsewu');octo(g,x,y+.30,y+.46,z,.47,.47,T,G_);octo(g,x,y+.46,y+.58,z,.47,.39,'ore',G_);octo(g,x,y+.58,y+.80,z,.39,r,T,G_);nb=C[0]-n1;n1=C[0]
    octo(g,x,t1,t1+.12,z,r+.07,r+.07,'ore',G_)
    if chap in('godrons','entrelacs','palmes'):
        octo(g,x,t1+.12,t1+.76,z,r+.01,.42,feuillage(D,21,chap),G_);v=volute(D)
        for q in range(4):
            a=q*pi/2+pi/4;c,s_=cos(a),sin(a);o=np.array((x+c*.12,t1+.02,z+s_*.12));p=[tuple(o),tuple(o+np.array((c*.62,0,s_*.62)))]
            if G_([(p[1][0],0,p[1][2]),(p[1][0],0,p[1][2])]): trous(g,v,o,(c*.62,0,s_*.62),(0,.82,0))
    if chap=='cloches': octo(g,x,t1+.12,t1+.40,z,r,.36,D,G_);octo(g,x,t1+.40,t1+.76,z,.36,.50,feuillage(D,9,'palmes'),G_)
    if chap=='menuise': octo(g,x,t1+.12,t1+.56,z,.36,.36,panneauT(T,D),G_);octo(g,x,t1+.56,t1+.76,z,.38,.50,T,G_)
    sb(x-.53,t1+.76,z-.53,x+.53,t1+.84,z+.53,'ore','nsewd');sb(x-.56,t1+.84,z-.56,x+.56,y+h,z+.56,T,'nsewu');return nb,C[0]-n1
def salleC(out):
    g=G();W=17;H=6.4
    g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)]);g.quad((0,0,0),(0,0,6),(0,H,6),(0,H,0),'papier_ovale_vert',[(0,H),(6,H),(6,0),(0,0)]);g.quad((W,0,0),(W,0,6),(W,H,6),(W,H,0),'papier_ovale_vert',[(0,H),(6,H),(6,0),(0,0)])
    import ta
    tp=nom(__import__('cv2').rotate(__import__('tb').tapis(5,13,'Bordeaux et noir','rinceaux'),0));g.quad((0,0,0),(W,0,0),(W,0,6),(0,0,6),'parquet',[(0,0),(W,0),(W,6),(0,6)]);g.quad((2,.05,1),(15,.05,1),(15,.05,6),(2,.05,6),tp,[(0,0),(13,0),(13,5),(0,5)])
    dev=lambda p:max(q[2] for q in p)>.001;cg=lambda p:dev(p) and max(q[0] for q in p)>.001;cd=lambda p:dev(p) and min(q[0] for q in p)<W-.001
    tex('rbr',AP['rose_brun'])
    col(g,0,0,0,5.6,cg,genre='cannele');col(g,4.2,0,0,5.6,dev,genre='faisceau',chap='cloches');col(g,8.5,0,0,5.6,dev,'rbr','bronze','cannele');col(g,12.8,0,0,5.6,dev,genre='torse',chap='menuise');col(g,W,0,0,5.6,cd,genre='cannele')
    g.rendu(out,(8.5,2.9,11.4),(8.5,2.75,0),58,1700,760,sun=(-.4,.6,.7),sI=.35,amb=.98,aod=.8,ss=3)
# ------- balustrades
PR={'Poire':BAL,'Double poire':[(0,3.8),(3,3.8),(4,2),(8,3.9),(11,2.4),(13,1.7),(14.5,3.2),(16,3.2),(17.5,1.7),(19.5,2.4),(22.5,3.9),(26.5,2),(27,3.6),(28,3.6)],'Toupie':[(0,3.8),(2,3.8),(3,1.7),(5,1.5),(8,2.4),(15,4.2),(17,4.2),(18,2.6),(19.5,3.4),(21,1.6),(25,1.6),(26,3.4),(28,3.4)],'Quille':[(0,3.6),(3,3.6),(4,2.4),(24,2.0),(25,3.4),(28,3.4)]}
def balu(n_,D):
    p=Pan(1,1,D,'ore')
    if n_=='Torsadée':
        p.tour(.5,2/16,[(0,3.6),(3,3.6),(4,2.9),(24,2.9),(25,3.4),(28,3.4)]);v=((p.X*32-16)*1.1+p.Y*32*.9)%6;M=(p.k>0)&(p.Y*32>8)&(p.Y*32<28);p.k=np.where(M,p.k*np.where(v<1.6,.5,np.where(v<3.6,1.,1.18)),p.k)
    else: p.tour(.5,2/16,PR[n_])
    a,m=p.fini();return a[:,8:24],m[:,8:24]
def plein_(genre,D):
    """garde-corps en panneau : une image d'un bloc"""
    p=Pan(1,1,D,'ore')
    if genre=='Arcades':
        for i in(0,1):
            for e in(0,1): f=lambda q:[(i*.5+(.5-a*.5 if e else a*.5),b) for a,b in q];p.trait(f([(0,.1),(0,.50)]),2.2);p.trait(f(bzz((0,.48,.02,.68,.25,.78,.5,.82))),2.);p.trait(f(bzz((.12,.46,.12,.6,.3,.62,.5,.70))),1.2)
            for c in(0,1): p.tour((i+c)*.5,.40,[(0,2.6),(1,3.6),(2.6,3.6),(4,2.4)],1)
    if genre=='Fer forgé':
        for e in(-1,1):
            f=lambda q:[(.5+e*a,b) for a,b in q];p.trait(f([(.03,.12),(.03,.86)]),1.0)
            for cy,s in((.30,1),(.66,-1)): p.trait(f([(.25+(.17-.13*t)*cos(3.1+t*8),cy+s*(.17-.13*t)*sin(3.1+t*8)) for t in np.linspace(0,1,40)]),1.3)
            p.trait(f(bzz((.42,.30,.50,.42,.50,.54,.42,.66))),1.3)
        p.tour(.5,.42,[(0,1),(3,3.6),(5,3.6),(8,1)],1)
    if genre=='Entrelacs':
        for i in range(-1,3): p.trait([(i*.5+.25+.30*cos(a),.48+.30*sin(a)) for a in np.linspace(0,2*pi,40)],1.9)
        for i in(0,1): p.tour(i*.5+.25,.42,[(0,1),(2,2.6),(4,2.6),(6,1)],1)
    return p.fini()
def travee(g,x,z,n_,genre,T='t_p',D='t_d'):
    for i in range(n_):
        boite(g,x+i,0,z-.2,x+i+1,2/16,z+.2,T,'nsu');boite(g,x+i,13/16,z-.17,x+i+1,14/16,z+.17,'ore','nsd');boite(g,x+i,14/16,z-.26,x+i+1,1,z+.26,T,'nsud')
        if genre in PR or genre=='Torsadée':
            im=balu(genre,D)
            for k in range(3): c=x+i+(k+.5)/3;trous(g,im,(c-.25,0,z),(.5,0,0),(0,1,0));trous(g,im,(c,0,z-.25),(0,0,.5),(0,1,0))
        else: trous(g,plein_(genre,D),(x+i,0,z),(1,0,0),(0,1,0))
def tourne(g,x,y,z,prof,T,n_=8):
    for a,b in zip(prof,prof[1:]):
        for i in range(n_):
            t0,t1=(i+.5)*2*pi/n_,(i+1.5)*2*pi/n_;l=2*tan(pi/n_)*max(a[1],b[1]);f=lambda r,h,t:(x+r*cos(t)/cos(pi/n_),y+h,z+r*sin(t)/cos(pi/n_));m=b[2] if len(b)>2 else T
            g.quad(f(a[1],a[0],t0),f(a[1],a[0],t1),f(b[1],b[0],t1),f(b[1],b[0],t0),m,[(i*l,1),(i*l+l,1),(i*l+l,1-hypot(b[0]-a[0],b[1]-a[1])),(i*l,1-hypot(b[0]-a[0],b[1]-a[1]))]);C[0]+=1
def poteau(g,x,z,tete,T='t_p',D='t_d'):
    n0=C[0];boite(g,x-.40,0,z-.40,x+.40,.18,z+.40,T,'nsewu');q=.33;b_,xx,yy=base_(T);d_,_,_=base_(D);e=np.minimum(16-np.abs(xx),np.minimum(yy,29-yy));k=np.where(e<5,1.,np.where(e<6.2,.45,np.where(e<7.4,1.22,1.)));A=np.where((e>=6.2)[...,None],d_,b_)*k[...,None];o_,_,_=base_('ore');A=np.where((yy>29)[...,None],o_*np.where(yy>31,.7,1.)[...,None],A);p=nom(A)
    for a,b in(((x-q,z+q),(x+q,z+q)),((x+q,z+q),(x+q,z-q)),((x+q,z-q),(x-q,z-q)),((x-q,z-q),(x-q,z+q))): g.quad((a[0],.18,a[1]),(b[0],.18,b[1]),(b[0],1.06,b[1]),(a[0],1.06,a[1]),p,[(0,1),(1,1),(1,0),(0,0)]);C[0]+=1
    boite(g,x-.42,1.06,z-.42,x+.42,1.18,z+.42,T,'nsewu');y=1.18
    if tete=='Tablette':
        boite(g,x-.30,y,z-.30,x+.30,y+.07,z+.30,'ore','nsew');boite(g,x-.35,y+.07,z-.35,x+.35,y+.15,z+.35,T,'nsewud');b_,xx,yy=base_(T);d_,_,_=base_(D);e=np.minimum(16-np.abs(xx),np.minimum(yy,32-yy));k=np.where(e<4,1.,np.where(e<5.2,.45,np.where(e<6.4,1.22,1.)));A=np.where((e>=5.2)[...,None],d_,b_)*k[...,None];t=nom(A);q=.35;g.quad((x-q,y+.151,z+q),(x+q,y+.151,z+q),(x+q,y+.151,z-q),(x-q,y+.151,z-q),t,[(0,1),(1,1),(1,0),(0,0)]);return C[0]-n0
    if tete in ND: deco(g,tete,x,y,z,D);return C[0]-n0
    if tete=='':return C[0]-n0
    if tete=='Gradins':
        for i,(q,h) in enumerate(((.34,.10),(.25,.10),(.16,.10))): boite(g,x-q,y+i*.10,z-q,x+q,y+i*.10+h,z+q,'ore' if i==1 else T,'nsewu')
        return C[0]-n0
    b_,xx,yy=base_(D);u=((xx+16)%4)-2;gk=np.where(np.abs(u)>1.35,.68,np.where(u<-.3,1.10,np.where(u<.7,1.,.88)))
    if tete=='Coussin':
        boite(g,x-.30,y,z-.30,x+.30,y+.05,z+.30,'ore','nsewu');tourne(g,x,y+.05,z,[(0,.27),(.10,.33,ombre(b_,gk)),(.21,.24,ombre(b_,gk*1.08))],T);p=[(x+.26*cos(pi/8+i*pi/4),y+.26,z+.26*sin(pi/8+i*pi/4)) for i in range(8)]
        for i in range(0,6,2): g.quad(p[0],p[i+1],p[i+2],p[(i+3)%8] if i<5 else p[0],T);C[0]+=1
        return C[0]-n0
    if tete=='Boule':
        ry=lambda k0,k1:ombre(b_,gk*(k1+(k0-k1)*np.clip((32-yy)/10,0,1)));tourne(g,x,y,z,[(0,.15),(.13,.275,ombre(b_,gk*.80)),(.32,.275,ombre(b_,gk)),(.47,.05,ombre(b_,gk*1.12))],T);return C[0]-n0
def deco(g,n_,x,y,z,D,h=1.,plans=4):
    im=tete_(n_,D);q=h/2
    for i in range(plans): a=i*pi/plans;trous(g,im,(x-q*cos(a),y,z-q*sin(a)),(2*q*cos(a),0,2*q*sin(a)),(0,h,0))
def tete_(n_,D):
    p=Pan(1,1,D,'ore');H=lambda q:p.tour(.5,0,q)
    if n_=='Boule ciselée':
        H([(0,6),(1.4,6),(2,4.2),(3,3)]);p.tour(.5,2/32,[(0,3),(1.2,4),(2,3)],1);cy,R=.36,8.2;u,v=(p.X-.5)*32,(p.Y-cy)*32;d=np.hypot(u,v);l=np.arcsin(np.clip(v/R,-1,1));lo=np.arcsin(np.clip(u/np.maximum(R*np.cos(l),.1),-1,1));M=d<R
        k=np.clip(1.12-.045*(u*.9-v*1.0)*1.,.50,1.30);cote_=np.abs(np.sin(lo*4));k=k*np.where(cote_<.22,.62,1);p.pose(M,k,0);B=np.abs(v)<1.5;p.pose(M&B,np.clip(1.15-.05*u,.6,1.28),1);p.tour(.5,cy+R/32-.02,[(0,2.4),(1.2,2.4),(2,1.2),(3.4,1.8),(5,.6)],1)
    if n_=='Fleuron':
        H([(0,5),(1.4,5),(2.4,2.4),(5,2)]);p.tour(.5,4.4/32,[(0,2.2),(1,3.6),(2.2,3.6),(3.2,2)],1)
        for e in(-1,1):
            f=lambda q:[(.5+e*a,b) for a,b in q];p.trait(f(bzz((.02,.24,.12,.26,.28,.30,.25,.46))),2.3);p.trait(f(bzz((.25,.46,.24,.53,.16,.52,.17,.45))),1.5);p.trait(f(bzz((.02,.40,.08,.44,.17,.50,.14,.62))),1.7)
        p.tour(.5,.26,[(0,1.8),(5,2.9),(12,2.2),(19,.5)]);p.tour(.5,.56,[(0,1.4),(1,2.2),(2.2,2.2),(3.2,1.2)],1)
    if n_=='Vase couvert':
        H([(0,5.6),(1.4,5.6),(2.4,2.6),(4,1.8)]);p.tour(.5,4/32,[(0,2),(1,3),(2,2)],1);H2=[(6,2.2),(8,4.6),(12,7),(16,7.6),(18,7.2)];H(H2);u,v=(p.X-.5)*32,p.Y*32;r=np.interp(v,[a for a,_ in H2],[b for _,b in H2],left=0,right=0);lo=np.arcsin(np.clip(u/np.maximum(r,.1),-1,1));G=(np.abs(np.sin(lo*3.5))<.25)&(np.abs(u)<r)&(v<14.5);p.k=np.where(G,p.k*.62,p.k);p.tour(.5,17/32,[(0,7.4),(.6,8.2),(2,8.2),(2.6,7)],1);p.tour(.5,19.4/32,[(0,6.6),(2,5.4),(3.6,2.4),(4.4,1.6)]);p.tour(.5,23.4/32,[(0,1.4),(1.4,2.6),(3,2.2),(4.6,.7)],1)
    return p.fini()
def ramp(out):
    g=G();L=['Poire','Double poire','Toupie','Quille','Torsadée','Arcades','Fer forgé','Entrelacs'];Tt=['Boule ciselée','Fleuron','Vase couvert','Tablette'];lab=[];S=[]
    for r in(0,1):
        yy=2.75*(1-r);h=G();x=0
        for k in range(4):
            i=r*4+k;n0=C[0];travee(h,x+.5,0,2,L[i]);S.append((L[i],(C[0]-n0)/2));n1=poteau(h,x,0,Tt[k]);S.append((Tt[k],n1));lab.append((x+1.5,yy,L[i]));lab.append((x,yy+2.42,Tt[k])) if r==0 else None;x+=3
        poteau(h,x,0,Tt[r*0]);
        g.t+=[tuple(c+yy if j in(1,4,7) else c for j,c in enumerate(t)) if True else t for t in h.t]
    # poteau libre, pose seul a l'equerre
    print(S)
    f=2*degrees(atan(3.15/26));g.rendu(out,(6,4.2,26),(6,2.3,0),f,1700,760,sun=(0,1,0),sI=0,amb=1.12,aod=.01,ss=3,ao=1)
    im=Image.open(out);d=ImageDraw.Draw(im);e=np.array((6,4.2,26.));F_=np.array((6,2.3,0))-e;F_/=np.linalg.norm(F_);R_=np.cross(F_,(0,1,0));R_/=np.linalg.norm(R_);U_=np.cross(R_,F_);k=380/tan(radians(f/2))
    for x,y,t in lab: v=np.array((x,y-.22,0.2))-e;w=v@F_;d.text((850+v@R_/w*k,380-v@U_/w*k),t,font=P_(17),fill=(40,34,30),anchor='mm')
    im.save(out)
def gros_plan(out):
    g=G();tex('rbr',AP['rose_brun']);x=0
    for T,D,a,b in(('t_p','t_d','cannele','godrons'),('rbr','bronze','cannele','palmes'),('t_p','t_d','faisceau','entrelacs'),('creme','creme','faisceau','godrons'),('t_p','t_d','torse','menuise')): C[0]=0;print(b,col(g,x,0,0,3,lambda p:1,T,D,a,b));x+=1.7
    g.rendu(out,(3.4,2.6,9.8),(3.4,1.5,0),24,1700,760,sun=(-.5,.55,.65),sI=.45,amb=.9,aod=.8,ss=3)
tex('rbr',AP['rose_brun'])
ND=('Boule ciselée','Fleuron','Vase couvert')
def etiq(out,lab,e,v,f,W_,H_):
    im=Image.open(out);d=ImageDraw.Draw(im);e=np.array(e,float);F_=np.array(v,float)-e;F_/=np.linalg.norm(F_);R_=np.cross(F_,(0,1,0));R_/=np.linalg.norm(R_);U_=np.cross(R_,F_);k=H_/2/tan(radians(f/2))
    for p,t in lab: w=np.array(p,float)-e;s=w@F_;d.text((W_/2+w@R_/s*k,H_/2-w@U_/s*k),t,font=P_(18),fill=(40,34,30),anchor='mm')
    im.save(out)
def tetes(out):
    g=G();x=0;lab=[]
    for M in(('t_d','t_p'),('creme','creme'),('bronze','rbr'),('ore','t_p')):
        for t in ND:
            poteau(g,x,0,'',M[1],M[0] if M[0]!='ore' else 't_d');deco(g,t,x,1.18,0,M[0]);
            if M[0]=='t_d': pass
            lab.append(((x,-.22,.4),t));x+=1.35
    e,v,f=(7.4,2.8,22),(7.4,1.05,0),9.6;g.rendu(out,e,v,f,1900,420,sun=(0,1,0),sI=0,amb=1.12,aod=.01,ss=3,ao=1);etiq(out,lab,e,v,f,1900,420)
def decor(out):
    """les memes, seuls, comme blocs de decoration"""
    import tb;tb.NIV=2
    g=G();W,Z,H=15,6,6;tp=nom(__import__('cv2').rotate(tb.tapis(5,11,'Bordeaux et noir','rinceaux'),0));g.quad((0,0,0),(W,0,0),(W,0,Z),(0,0,Z),'parquet',[(0,0),(W,0),(W,Z),(0,Z)]);g.quad((2,.004,1),(13,.004,1),(13,.004,6),(2,.004,6),tp,[(0,0),(11,0),(11,5),(0,5)])
    g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)])
    # cheminee ou buffet garni
    g.box(4.6,0,0,10.4,1.8,.95,'v_champ');g.box(4.5,1.8,0,10.5,2,1.05,'v_cadre')
    for x,n_,m,h in((5.1,'Vase couvert','bronze',1),(6.3,'Boule ciselée','creme',1),(7.5,'Vase couvert','ore',1.5),(8.7,'Boule ciselée','creme',1),(9.9,'Vase couvert','bronze',1)): deco(g,n_,x,2,.52,m,h)
    dev=lambda p:1
    for x in(1.3,13.7): col(g,x,0,1.2,3.4,dev,'rbr','bronze','cannele','godrons');deco(g,'Boule ciselée' if x<5 else 'Fleuron',x,3.4,1.2,'ore' if x<5 else 'creme')
    for x in(2.9,12.1): poteau(g,x,1.0,'');deco(g,'Fleuron',x,1.18,1.0,'t_d')
    g.rendu(out,(7.5,3.0,12),(7.5,2.1,0),36,1900,820,sun=(0,1,0),sI=0,amb=1.12,aod=.12,ss=3)
def scene_tapis(out):
    """le tapis en blocs pleins : on pose les meubles dessus"""
    import ta
    g=G();W,Z,H=15,9,5;g.quad((0,0,0),(W,0,0),(W,0,Z),(0,0,Z),'parquet',[(0,0),(W,0),(W,Z),(0,Z)]);t=nom(__import__('cv2').rotate(__import__('tb').tapis(7,11,'Bordeaux et noir','medaillon'),0));g.quad((2,.004,1),(13,.004,1),(13,.004,8),(2,.004,8),t,[(0,0),(11,0),(11,7),(0,7)])
    g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)])
    for x0,z0,x1,z1,h in((3,1.6,5.6,2.8,.9),(9.4,1.6,12,2.8,.9)): g.box(x0+.1,0,z0+.1,x1-.1,h-.12,z1-.1,'v_champ');g.box(x0,h-.12,z0,x1,h,z1,'v_cadre')
    for x,z in((4,5.4),(10,5.4)): g.box(x,.42,z,x+1,.54,z+1,'v_cadre');[g.box(x+a,0,z+b,x+a+.13,.42,z+b+.13,'v_cadre') for a in(.02,.85) for b in(.02,.85)];g.box(x,.54,z,x+1,1.3,z+.12,'v_cadre')
    g.rendu(out,(7.5,4.6,13.2),(7.5,.5,3.6),50,1700,800,sun=(-.4,.7,.6),sI=.35,amb=.98,aod=.8,ss=3)
def planche():
    import ta
    PL=list(ta.PAL);W=Image.new('RGB',(1700,1010),(222,217,206));d=ImageDraw.Draw(W)
    for k,p in enumerate(PL):
        i=Image.fromarray(ta.teindre(ta.tapis(9,6,'rinceaux',k%2,3,1),p)).resize((390,260),Image.LANCZOS);x,y=25+k%4*418,40+k//4*310;W.paste(i,(x,y));d.text((x,y-26),p,font=P_(16),fill=(40,34,30))
    y0=690;d.text((25,y0-32),'LES PIÈCES (en tapis mince ou en bloc plein)',font=P_(20),fill=(40,34,30));pq='Rouge et bleu nuit';b,a=ta.bordure(0);f=ta.CH['rinceaux']();E=[('Bord',b),('Angle',a),('Champ',f[:32,:32]),('Écoinçon 2×2',np.where(ta.ecoincon(2)<255,ta.ecoincon(2),np.tile(f,(1,1)))),('Médaillon 3×3',ta.medaillon(3)),('Médaillon 5×5',ta.medaillon(5)),('Médaillon long 5×3',ta.medaillon(5,3))];x=25
    for t,c in E:
        F=np.tile(f,(4,4))[:c.shape[0],:c.shape[1]];c=np.where(c<255,c,F).astype(np.uint8);im=Image.fromarray(ta.teindre(c,pq));e=1.7 if c.shape[0]>64 or c.shape[1]>64 else 2.6;im=im.resize((int(im.width*e),int(im.height*e)),0);W.paste(im,(x,y0));d.text((x,y0+im.height+6),t,font=P_(14),fill=(40,34,30));x+=max(im.width,110)+22
    W.save('T2.png')
if __name__=='__main__':
    from math import degrees,atan
    q=sys.argv[1:] or list('tgsrp')
    if 'g' in q: gros_plan('c3.png')
    if 'p' in q: tetes('c4.png');decor('c5.png')
    if 't' in q: scene_tapis('c0.png')
    if 's' in q: salleC('c1.png')
    if 'r' in q: ramp('c2.png')
