"""colonnes detaillees et balustrades variees : au plus 40 faces par bloc, le reste est peint"""
from eq import *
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
def feuillage(T,h):
    """acanthe : une grande feuille par face, deux petites derriere. h en pixels"""
    b,x,y=base_(T);k=np.full(x.shape,.42);H=h
    def f(cx,r,ht,cl):
        nonlocal k
        v=y/ht;w=r*np.sin(np.clip(v,0,1)**.8*pi*.86+.32)*(1+.17*np.abs(np.sin(v*11)));M=(np.abs(x-cx)<w)&(v<1)&(v>=0);u=np.abs(x-cx)/np.maximum(w,.1)
        q=np.where(np.abs(x-cx)<.8,.62,np.where(u<.45,1.22,np.where(u<.75,1.0,.72)));q=np.where(v>.84,1.26,q);q=np.where((np.sin(v*22+u*3)>.75)&(u>.3),q*.72,q);k=np.where(M,q*cl,np.where((np.abs(x-cx)<w+1.1)&(v<1.06),.34,k))
    f(-7.5,4.6,H*1.0,.82);f(7.5,4.6,H*1.0,.82);f(0,5.4,H*.80,1.);return ombre(b,k)
def volute(T):
    p=Pan(1,1,T,'ore');c=(.70,.68)
    s=[(c[0]+(.20-.17*t)*cos(2.2+t*8.6)*1.,c[1]+(.20-.17*t)*sin(2.2+t*8.6)*-1.) for t in np.linspace(0,1,40)]
    p.trait([(.30,.10),(.36,.40),(.44,.62),(.52,.80)],2.4);p.trait(s,2.1);p.tour(c[0],c[1]-.05,[(0,1.6),(3,1.6)],1);return p.fini()
def panneauT(T,D='t_d',O='ore'):
    b,x,y=base_(T);d,_,_=base_(D);e=np.minimum(16-np.abs(x),np.minimum(y,32-y));k=np.where(e<5,1.,np.where(e<6.2,.45,np.where(e<7.4,1.22,1.)));A=np.where((e>=6.2)[...,None],d,b);return nom(A*k[...,None])
def col(g,x,y,z,h,garde,T='t_p',D='t_d',genre='cannele',chap='acanthe'):
    G_=garde;s=fut(T,genre);b0=y+.80;t1=y+h-1.0;yy=b0;r=.30 if genre!='faisceau' else .33
    while yy<t1-1e-6: e=min(t1,floor(yy+1e-6)+1);octo(g,x,yy,e,z,r,r,s,G_);yy=e
    n1=C[0]
    sb=lambda a,b_,c,d_,e,f,t,fc: [boite(g,a,b_,c,d_,e,f,t,q) for q in fc if G_([(a if q!='e' else d_,b_,c if q!='s' else f),(d_ if q!='w' else a,e,f if q!='n' else c)])]
    sb(x-.5,y,z-.5,x+.5,y+.30,z+.5,panneauT(T,D) if 0 else T,'nsewu');octo(g,x,y+.30,y+.46,z,.47,.47,T,G_);octo(g,x,y+.46,y+.58,z,.47,.39,'ore',G_);octo(g,x,y+.58,y+.80,z,.39,r,T,G_);nb=C[0]-n1;n1=C[0]
    octo(g,x,t1,t1+.12,z,r+.07,r+.07,'ore',G_)
    if chap=='acanthe':
        octo(g,x,t1+.12,t1+.76,z,r,.44,feuillage(D,20),G_);v=volute(D)
        for q in range(4):
            a=q*pi/2+pi/4;c,s_=cos(a),sin(a);o=np.array((x+c*.12,t1+.02,z+s_*.12));p=[tuple(o),tuple(o+np.array((c*.62,0,s_*.62)))]
            if G_([(p[1][0],0,p[1][2]),(p[1][0],0,p[1][2])]): trous(g,v,o,(c*.62,0,s_*.62),(0,.82,0))
    if chap=='cloches': octo(g,x,t1+.12,t1+.40,z,r,.36,D,G_);octo(g,x,t1+.40,t1+.76,z,.36,.50,feuillage(D,11),G_)
    if chap=='menuise': octo(g,x,t1+.12,t1+.56,z,.36,.36,panneauT(T,D),G_);octo(g,x,t1+.56,t1+.76,z,.38,.50,T,G_)
    sb(x-.53,t1+.76,z-.53,x+.53,t1+.84,z+.53,'ore','nsewd');sb(x-.56,t1+.84,z-.56,x+.56,y+h,z+.56,T,'nsewu');return nb,C[0]-n1
def salleC(out):
    g=G();W=17;H=6.4
    g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)]);g.quad((0,0,0),(0,0,6),(0,H,6),(0,H,0),'papier_ovale_vert',[(0,H),(6,H),(6,0),(0,0)]);g.quad((W,0,0),(W,0,6),(W,H,6),(W,H,0),'papier_ovale_vert',[(0,H),(6,H),(6,0),(0,0)])
    import ta
    tp=nom(ta.teindre(ta.tapis(13,5,'herati',0,0,0),'Rouge et bleu nuit'));g.quad((0,0,0),(W,0,0),(W,0,6),(0,0,6),'parquet',[(0,0),(W,0),(W,6),(0,6)]);g.quad((2,.05,1),(15,.05,1),(15,.05,6),(2,.05,6),tp,[(0,0),(13,0),(13,5),(0,5)])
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
    if tete=='Boule': tourne(g,x,y,z,[(0,.12),(.13,.27),(.35,.27),(.52,.05)],T)
    if tete=='Pomme de pin':
        b_,xx,yy=base_('ore');v=(np.abs(((xx+16)%8)-4)+(yy%8)*.9);k=np.where((yy//8)%2==0,1.,1.);w=((xx+16+4*((yy//6)%2))%8)-4;h=yy%6;k=np.where(np.abs(w)>3.2-h*.28,.50,np.where(h>3.4,1.2,.92));t=ombre(b_,k);tourne(g,x,y,z,[(0,.11),(.14,.25,t),(.40,.21,t),(.68,.02,t)],T)
    if tete=='Urne': tourne(g,x,y,z,[(0,.17),(.12,.07),(.40,.29),(.50,.24,'ore')],T);boite(g,x-.2,y+.49,z-.2,x+.2,y+.495,z+.2,'ore','u')
    if tete=='Pyramide': tourne(g,x,y,z,[(0,.30),(.08,.30),(.38,0)],T,4)
    return C[0]-n0
def ramp(out):
    g=G();L=['Poire','Double poire','Toupie','Quille','Torsadée','Arcades','Fer forgé','Entrelacs'];Tt=['Boule','Pomme de pin','Urne','Pyramide'];lab=[];S=[]
    for r in(0,1):
        yy=2.75*(1-r);h=G();x=0
        for k in range(4):
            i=r*4+k;n0=C[0];travee(h,x+.5,0,2,L[i]);S.append((L[i],(C[0]-n0)/2));n1=poteau(h,x,0,Tt[k]);S.append((Tt[k],n1));lab.append((x+1.5,yy,L[i]));lab.append((x,yy+2.28,Tt[k])) if r==0 else None;x+=3
        poteau(h,x,0,Tt[r*0]);
        g.t+=[tuple(c+yy if j in(1,4,7) else c for j,c in enumerate(t)) if True else t for t in h.t]
    # poteau libre, pose seul a l'equerre
    print(S)
    f=2*degrees(atan(3.15/26));g.rendu(out,(6,4.2,26),(6,2.3,0),f,1700,760,sun=(-.5,.6,.65),sI=.45,amb=.9,aod=.8,ss=3)
    im=Image.open(out);d=ImageDraw.Draw(im);e=np.array((6,4.2,26.));F_=np.array((6,2.3,0))-e;F_/=np.linalg.norm(F_);R_=np.cross(F_,(0,1,0));R_/=np.linalg.norm(R_);U_=np.cross(R_,F_);k=380/tan(radians(f/2))
    for x,y,t in lab: v=np.array((x,y-.22,0.2))-e;w=v@F_;d.text((850+v@R_/w*k,380-v@U_/w*k),t,font=P_(17),fill=(40,34,30),anchor='mm')
    im.save(out)
def gros_plan(out):
    g=G();tex('rbr',AP['rose_brun']);x=0
    for T,D,a,b in(('t_p','t_d','cannele','acanthe'),('rbr','bronze','cannele','acanthe'),('t_p','t_d','faisceau','cloches'),('creme','creme','faisceau','acanthe'),('t_p','t_d','torse','menuise')): col(g,x,0,0,3,lambda p:1,T,D,a,b);x+=1.7
    g.rendu(out,(3.4,2.6,9.8),(3.4,1.5,0),24,1700,760,sun=(-.5,.55,.65),sI=.45,amb=.9,aod=.8,ss=3)
def scene_tapis(out):
    """le tapis en blocs pleins : on pose les meubles dessus"""
    import ta
    g=G();W,Z,H=15,9,5;g.quad((0,0,0),(W,0,0),(W,0,Z),(0,0,Z),'parquet',[(0,0),(W,0),(W,Z),(0,Z)]);t=nom(ta.teindre(ta.tapis(11,7,'rinceaux',0,3,1),'Rouge et bleu nuit'));g.quad((2,.004,1),(13,.004,1),(13,.004,8),(2,.004,8),t,[(0,0),(11,0),(11,7),(0,7)])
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
    scene_tapis('c0.png');planche();gros_plan('c3.png');salleC('c1.png');ramp('c2.png')
