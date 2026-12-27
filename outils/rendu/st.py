from sp import *
# ---------- gothique peint : 32 pixels par bloc, comme toutes les textures
def bz(p,n=24): return np.array(bez(*[tuple(p[i:i+2]) for i in(0,2,4,6)],n))
def dist(P,C):
    d=np.full(P.shape[:2],9.);gy=np.zeros(P.shape[:2])
    for a,b in zip(C,C[1:]):
        ab=b-a;t=np.clip(((P-a)@ab)/max(1e-9,ab@ab),0,1);q=P-(a+t[...,None]*ab);l=np.hypot(q[...,0],q[...,1]);m=l<d;d=np.where(m,l,d);gy=np.where(m,q[...,1]/np.maximum(l,1e-6),gy)
    return d,gy
def peint(H=4,W=8,seed=3):
    """mur gothique de W x H blocs : renvoie l'image finie (bois et ombres)"""
    n=32;y,x=np.mgrid[:H*n,:n];P=np.stack([(x+.5)/n,H-(y+.5)/n],-1);yo=H-1.95;t=H-.13
    C=[]
    for s in(0,1):
        f=lambda c:np.stack([c[:,0] if s==0 else 1-c[:,0],c[:,1]+yo],1)
        C+=[(f(bz((0,0,0,.42,.2,.62,.5,.86))),2.35),(f(bz((.5,.86,.38,1.02,0,1.04,0,1.32))),2.2),(f(bz((0,1.32,0,1.58,.38,1.6,.5,1.82))),2.2),(f(bz((.03,-.05,.07,.28,.19,.36,.3,.28))),1.45),(f(bz((.3,.28,.19,.48,.33,.62,.5,.66))),1.45),(np.array([(s,-1.),(s,yo+.05)]),2.35)]
        # la meme chose chez le voisin, pour que l'ombre se raccorde
        C+=[(c+np.array([1. if s else -1.,0]),e) for c,e in C[-6:]]
    C+=[(np.array([(-1.,.2),(2.,.2)]),1.6),(np.array([(-1.,H-.1),(2.,H-.1)]),1.6)]
    h=np.full(x.shape,-9.);gy=np.zeros(x.shape)     # h : pixels a l'interieur de la nervure
    for c,e in C:
        d,g=dist(P,c);v=e-d*n;m=v>h;h=np.where(m,v,h);gy=np.where(m,g,gy)
    rib=h>0;k=np.ones(x.shape)
    # nervure : arete claire du cote haut, sombre du cote bas, dos uni
    bord_=h<1.15;k=np.where(rib&bord_&(gy>.35),1.34,k);k=np.where(rib&bord_&(gy<-.35),.62,k);k=np.where(rib&bord_&(np.abs(gy)<=.35),.86,k)
    # fond : ombre portee sous chaque nervure, puis degrade par paliers
    dn=lambda q:np.vstack([rib[:1].repeat(q,0),rib[:-q]])
    prof=np.where(-h<1.1,.32,np.where(-h<2.1,.46,np.where(-h<3.2,.66,np.where(-h<4.6,.84,1.))))
    for q,v in((1,.28),(2,.36),(3,.50),(4,.70)): prof=np.where(dn(q)&~rib,np.minimum(prof,v),prof)
    up=np.vstack([rib[1:],rib[-1:]]);prof=np.where(up&~rib,np.maximum(prof,.66),prof)      # le bas du creux reprend la lumiere
    k=np.where(rib,k,prof)
    # losange
    cx,cy=.5,yo+1.31;r=(np.abs(P[...,0]-cx)/.085+np.abs(P[...,1]-cy)/.125);los=r<1;k=np.where((r<1.45)&~los,.45,k)
    kl=np.where(P[...,1]>cy,np.where(P[...,0]<cx,1.2,1.0),np.where(P[...,0]<cx,.8,.62))
    A=np.zeros((H*n,W*n,3));mo=TX['v_cadre'].astype(float);ch=TX['v_champ'].astype(float);o=TX['ore'].astype(float)
    for w in range(W):
        X_=(x+w*n)%256;Y_=y%256;b=np.where(rib[...,None],mo[Y_,X_],ch[Y_,X_]);A[:,w*n:w*n+n]=np.where(los[...,None],o[Y_,X_]*kl[...,None],b*k[...,None])
    return np.clip(A,0,255)
def goth4(out,W0=4):
    st(2);tex('gp',peint(4,8));w=Mo();B=('v_cadre','v_champ','v_champ','x')
    for x in range(10):
        for y in range(4):
            if x<3 or x>6: w.p('LAMBRIS',x,y,-1,B)
            else: w.p('LAMBRIS',x,y,-1,B) # seules la plinthe et la cimaise restent visibles
    g=w.g
    def apres():
        g.t[:]=[t for t in g.t if not(3-1e-6<=min(t[0],t[3],t[6]) and max(t[0],t[3],t[6])<=7+1e-6 and max(t[2],t[5],t[8])<.001 and max(t[1],t[4],t[7])<=4.01 and min(t[2],t[5],t[8])>-.5)]
        g.quad((3,0,.0),(7,0,.0),(7,4,.0),(3,4,.0),'gp',[(0,4),(4,4),(4,0),(0,0)])
    g.quad((-1,0,0),(11,0,0),(11,0,4),(-1,0,4),'parquet',[(0,0),(12,0),(12,4),(0,4)]);w.emet();apres()
    g.rendu(out,(5,2.2,6.0),(5,1.95,0),64,1300,680,sun=(-.5,.45,.7),sI=.45,amb=.88,aod=.8,ss=3)
# ---------- grandes arches : troncons a repeter
def qb(a,b,c,n=10): return [tuple((1-t)**2*a[k]+2*(1-t)*t*b[k]+t*t*c[k] for k in(0,1)) for t in[i/n for i in range(n+1)]]
T_={'depart':((1,2),qb((J,0),(J,.38),(1,2))),'raide':((1,2),[(0,0),(1,2)]),'coude haut':((2,3),qb((0,0),(1,2),(2,3))),'diagonale':((1,1),[(0,0),(1,1)]),'coude bas':((3,2),qb((0,0),(1,1),(3,2))),'douce':((2,1),[(0,0),(2,1)]),'arrivee':((2,1),qb((0,0),(2*CR,CR),(2,CR)))}
def gros(g,c):   # bande large, pour les grandes portees
    for d in(1,-1): g.sweep(c,[(a/16,b/16*d) for a,b in((-1,-2),(-1,1.6),(0,2.6),(3,2.6),(3.6,1.6),(5,1.6),(5.6,.9),(5.6,0),(6.2,.08))],['t_p','t_p','t_p','v_creux','t_p','t_p','t_p','v_creux',None],bouts=True,plan=lambda u,v,w,d=d:(u,v,d*E_+w))
def tronc(g,x,y,nom,mir=0,m='t_d',b=True):
    (w,h),c=T_[nom];s=-1 if mir else 1
    with g.at(x,y,0):
        cc=[(s*a,q) for a,q in c][::s];top=h
        # remplit, cellule par cellule, ce qui est au-dessus de la courbe
        fin_=[]
        for a,q in zip(c,c[1:]):
            k=max(1,int(ceil((q[0]-a[0])*4)));fin_+=[(a[0]+(q[0]-a[0])*i/k,a[1]+(q[1]-a[1])*i/k) for i in range(k)]
        fin_.append(c[-1])
        for a,q in zip(fin_,fin_[1:]):
            for z in(-E_,E_): g.quad((s*a[0],a[1],z),(s*q[0],q[1],z),(s*q[0],h,z),(s*a[0],h,z),m,[(x+s*a[0],-y-a[1]),(x+s*q[0],-y-q[1]),(x+s*q[0],-y-h),(x+s*a[0],-y-h)])
            g.quad((s*a[0],a[1],-E_),(s*q[0],q[1],-E_),(s*q[0],q[1],E_),(s*a[0],a[1],E_),'t_p')
        if nom=='depart':
            for z in(-E_,E_): g.quad((0,0,z),(s*J,0,z),(s*J,h,z),(0,h,z),m,[(x,-y),(x+s*J,-y),(x+s*J,-y-h),(x,-y-h)])
        if b: gros(g,cc)
    return w,h
def arche(g,x,y,suite,n,mt=0,m='creme',haut=None):
    """suite : troncons du bas vers le haut ; n : linteaux au sommet. Renvoie largeur et sommet"""
    W2=sum(T_[s][0][0] for s in suite);L=2*W2+n;top=y+mt+sum(T_[s][0][1] for s in suite);haut=haut or top
    for mir in(0,1):
        s=-1 if mir else 1;cx=x if not mir else x+L;cy=y
        for i in range(mt):
            with g.at(cx,cy,0):
                for z in(-E_,E_): g.quad((0,0,z),(s*J,0,z),(s*J,1,z),(0,1,z),m)
                gros(g,[(s*J,0),(s*J,1)][::s])
            cy+=1
        for nom in suite:
            (w,h)=tronc(g,cx,cy,nom,mir,m)
            a=min(cx,cx+s*w);carre(g,a,cy+h,w,haut-cy-h,m) if haut>cy+h else None
            cx+=s*w;cy+=h
    for i in range(n):
        with g.at(x+W2+i,top-1,0):
            for z in(-E_,E_): g.quad((0,CR,z),(1,CR,z),(1,1,z),(0,1,z),m)
            gros(g,[(0,CR),(1,CR)])
    if haut>top and n: carre(g,x+W2,top,n,haut-top,m)
    return L,top
def kit3(out):
    st(2);g=G();y=.6;lab=[];x=.3
    for nom,t in(('depart','Départ'),('raide','Raide ↻'),('coude haut','Coude haut'),('diagonale','Diagonale ↻'),('coude bas','Coude bas'),('douce','Douce ↻'),('arrivee','Arrivée')):
        w,h=tronc(g,x,y,nom,m='t_d');lab.append((x+w/2,t));x+=w+1.25
    with g.at(x,y,0): 
        pleine(g,[(0,CR),(1,CR)],1);gros(g,[(0,CR),(1,CR)])
    lab.append((x+.5,'Linteau ↻'));X=x+1.3
    W,H=2000,440;f=2*degrees(atan(X/2/30*H/W));g.rendu(out,(X/2,2.6,30),(X/2,2.05-.0,0),f,W,H,sun=(-.5,.45,.7),sI=.5,amb=.88,aod=.8,ss=3)
    im=Image.open(out);d=ImageDraw.Draw(im);k=W/X
    for a,t in lab: d.text((W/2+(a-X/2)*k,H-22),t,font=P_(18),fill=(40,34,30),anchor='mm')
    im.save(out)
def grandes(out):
    st(2);g=G();x=0;HT=15
    base=['depart','coude haut','coude bas','arrivee'];pos=[]
    def pil(x):
        g.box(x-1,0,-.5,x,HT,.5,'t_p');g.box(x-1.12,0,-.62,x+.12,.5,.62,'t_p')
    for suite,n,mt in((base,0,2),(base,7,2),(['depart','raide','raide','coude haut','diagonale','coude bas','arrivee'],1,1)):
        pil(x);L,t=arche(g,x,0+0,suite,n,mt,'creme',HT) if 1 else 0;pos.append((x+L/2,L,t));x+=L+1
    pil(x);T=x
    for i in range(int(T)+1): tablette(g,i-1,HT,1)
    # personnage temoin, deux blocs
    for q,_,_ in pos: g.box(q-.25,0,-.15,q+.25,1.8,.15,'plm')
    g.quad((-4,0,-6),(T+4,0,-6),(T+4,0,5),(-4,0,5),'parquet',[(0,0),(T+8,0),(T+8,11),(0,11)]);g.box(-6,0,-6.3,T+6,20,-6,'papier_ovale_vert')
    f=2*degrees(atan((T/2+1)/52*800/2000));g.rendu(out,(T/2,5,52),(T/2,7.3,0),f,2000,800,sun=(-.35,.5,.8),sI=.35,amb=.95,aod=.8,ss=2)
    im=Image.open(out);d=ImageDraw.Draw(im)
    for q,L,t in pos: d.text((1000+(q-T/2)*1000/(T/2+1),664),f'{int(L)} blocs de large, {int(t)} de haut',font=P_(24),fill=(250,244,230),anchor='mm',stroke_width=3,stroke_fill=(30,24,20))
    im.crop((0,40,2000,700)).save(out)
if __name__=='__main__':
    from math import degrees,atan
    q=sys.argv[1:] or list('gk')
    if 'g' in q:
        goth4('k2.png');goth3('k0.png',0,'/tmp/e/k/o');i=[Image.open(f).crop((250,90,1050,540)).resize((1400,788),Image.LANCZOS) for f in('k0.png','k2.png')]
        W=Image.new('RGB',(2820,840),(30,28,26));d=ImageDraw.Draw(W)
        for k in(0,1): W.paste(i[k],(k*1420,52));d.text((k*1420+16,10),('AVANT (0.11.0)','APRÈS : peint dans la texture, aucune 3D')[k],font=P_(26),fill=(235,228,214))
        W.save('R1.png')
    if 'k' in q:
        kit3('n4.png');grandes('n5.png');a,b=Image.open('n4.png'),Image.open('n5.png');W=Image.new('RGB',(2000,112+a.height+b.height),(30,28,26));d=ImageDraw.Draw(W)
        d.text((18,10),'TRONÇONS POUR GRANDES ARCHES (↻ : se répète autant que tu veux)',font=P_(28),fill=(235,228,214));W.paste(a,(0,56));d.text((18,66+a.height),'LES MÊMES PIÈCES, TROIS TAILLES',font=P_(28),fill=(235,228,214));W.paste(b,(0,112+a.height));W.save('R2.png')
    W=Image.new('RGB',(2000,2600));y=0
    for f in('R1','R2'): a=Image.open(f+'.png');a=a.resize((2000,int(a.height*2000/a.width)));W.paste(a,(0,y));y+=a.height+6
    W.crop((0,0,2000,y)).save('fin7.png')
