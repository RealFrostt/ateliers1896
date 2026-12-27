"""petits decors en volume leger : 40 faces au plus, textures modelees a 64 px par bloc"""
from sc2 import *
PX=64;Rn=lambda w,h:R(w,h,PX)
LA=(178,138,74);BO=(104,64,42);BF=(70,44,32);PAR=(214,196,154);NO=(40,36,36);FE=(74,72,74)
def tx(r,**k): a,m=r.rendre(TX['ore'],None,None,grain=.035,**k);return a,m
def bruit(H,W,ech,seed,oct=4,per=True):
    q=np.random.default_rng(seed);o=np.zeros((H,W),np.float32)
    for i in range(oct):
        n=ech*2**i;g=q.random((n+1,2*n)).astype(np.float32);g=np.concatenate([g,g[:,:2]],1);y,x=np.mgrid[:H,:W].astype(np.float32);o+=cv2.remap(g,x/W*2*n,y/H*n,cv2.INTER_CUBIC)*.52**i
    return (o-o.min())/(o.max()-o.min())
def reduit(A,W,H,crans=0): return np.clip(cv2.resize(A.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA),0,255).astype('uint8')
def monde(genre='terre',W=128,H=64,s=5):
    """carte peinte a l'ancienne : cotes, relief, meridiens, routes, taches. Continents inventes"""
    w,h=W*s,H*s;n=bruit(h,w,3,11 if genre=='terre' else 5);y,x=np.mgrid[:h,:w].astype(np.float32);la=y/h
    mer=np.array((104,128,122) if genre!='creme' else (206,186,142.));ter=[np.array(c,float) for c in((190,164,108),(168,134,82),(140,146,96),(196,176,126))]
    T=n>.50;d=cv2.distanceTransform(T.astype(np.uint8),cv2.DIST_L2,5)/s;e=cv2.distanceTransform((~T).astype(np.uint8),cv2.DIST_L2,5)/s;b=bruit(h,w,4,21,3);A=np.zeros((h,w,3));A[:]=mer
    A=np.where((e<2.6)[...,None],A*(1.20-.07*e[...,None]),A);z=np.digitize(b,[.38,.52,.66]);C=np.array(ter)[z];A=np.where(T[...,None],C,A);r=bruit(h,w,10,31,3);gx=np.gradient(r)[0]*w*.06;A=np.where(T[...,None],A*np.clip(1+gx[...,None]*1.6,.72,1.25),A)
    A=np.where((T&(d<.9))[...,None],np.array((92,62,42.)),A)
    for k in range(12): u=np.abs(((x/w*12)-k+6)%12-6)*w/12/s;A=np.where((u<.34)[...,None],A*.74,A)
    for k in range(1,6): u=np.abs(la*6-k)*h/6/s;A=np.where((u<.34)[...,None],A*(.60 if k==3 else .76),A)
    A*=(.86+.28*bruit(h,w,6,41,4))[...,None];k=1.20-.62*la**1.25;k=np.where(la<.08,1.12,k);A*=k[...,None];return reduit(A,W,H)
def sphere(g,x,y,z,R_,t,n=8,m=4,inc=0.,axe=0.):
    """n x m faces, legerement inclinee"""
    t=nom(t);TW,TH=TX[t].shape[1]/32,TX[t].shape[0]/32;f=1/cos(pi/n)**.5
    def P(i,j):
        a=2*pi*i/n+.39;b=-pi/2+pi*j/m;p=np.array((R_*f*cos(b)*cos(a),R_*f*sin(b),R_*f*cos(b)*sin(a)));c,s=cos(inc),sin(inc);p=np.array((p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]));c,s=cos(axe),sin(axe);return (x+p[0]*c-p[2]*s,y+p[1],z+p[0]*s+p[2]*c)
    for i in range(n):
        for j in range(m):
            a,b,c,d=P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1);u0,u1=(n-i)/n*TW,(n-i-1)/n*TW;v0,v1=(1-j/m)*TH,(1-(j+1)/m)*TH
            mu=((u0+u1)/2)
            if j==0: g.tri(d,c,a,(u0,v1),(u1,v1),(mu,v0),t)
            elif j==m-1: g.tri(a,b,d,(u0,v0),(u1,v0),(mu,v1),t)
            else: g.quad(a,b,c,d,t,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
            C[0]+=1
def tour(g,x,y,z,pr,t,n=8,ph=.39,haut=None):
    """tournage a n pans : pr [(hauteur,rayon)], texture enroulee sur toute la hauteur"""
    t=nom(t);TW,TH=TX[t].shape[1]/32,TX[t].shape[0]/32;h0,h1=pr[0][0],pr[-1][0];L=np.r_[0,np.cumsum([hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pr,pr[1:])])];L/=L[-1]
    for q,(a,b) in enumerate(zip(pr,pr[1:])):
        for i in range(n):
            f=lambda r,h,k:(x+r*cos(2*pi*k/n+ph),y+h,z+r*sin(2*pi*k/n+ph));u0,u1=(n-i)/n*TW,(n-i-1)/n*TW;v0,v1=(1-L[q])*TH,(1-L[q+1])*TH;g.quad(f(a[1],a[0],i),f(a[1],a[0],i+1),f(b[1],b[0],i+1),f(b[1],b[0],i),t,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]);C[0]+=1
    if haut is not None:
        r=pr[-1][1];u=nom(haut);p=[(x+r*cos(2*pi*k/n+ph),y+h1,z+r*sin(2*pi*k/n+ph)) for k in range(n)];s=TX[u].shape[0]/32
        for k in range(1,n-1): ab=lambda q:((.5+.5*(p[q][0]-x)/r)*s,(.5+.5*(p[q][2]-z)/r)*s);g.tri(p[0],p[k],p[k+1],ab(0),ab(k),ab(k+1),u)
        C[0]+=3
def plan3(g,im,o,X,Y,cote=2): trous(g,im,o,X,Y,cote)
def anneau(D,ep=.055,c=LA,grad=True):
    """cercle gradue, vu de face"""
    r=Rn(D,D);q=np.hypot(r.x-r.W/2,r.y-r.H/2)*1.;R1=r.W/2-.5;e=ep*PX;M=(q<R1)&(q>R1-e);r.pose(M,3*np.sqrt(np.clip(1-((q-R1+e/2)/(e/2))**2,0,1))+2,c);a=np.arctan2(r.y-r.H/2,r.x-r.W/2)
    if grad: r.k0=np.where(M&(np.abs(((a/(pi/18))%1)-.5)<.12)&(q<R1-e*.3),.55,r.k0).astype(np.float32)
    r.t=~M;return tx(r)
def pied_tripode(w=.5,h=.34,c=BO):
    r=Rn(w,h);r.t[:]=True;z0=r.z.copy();r.z[:]=-9;W,H=r.W,r.H;r.jonc([(W/2,H-1),(W/2,H*.45)],2.6,3,c,2.0)
    for e in(-1,1): C_=[(W/2+e*a*W/2,b*H) for a,b in bzz((.04,.62,.42,.72,.46,.10,.84,.09),22)];r.jonc(C_,2.0,2,c,1.5);r.boule(W/2+e*W*.42,2.0,2.6,2.0,2,LA)
    r.boule(W/2,H*.62,3.4,2.6,4,LA);M=r.z>-8;r.z=np.where(M,r.z,0);r.t=~M;return tx(r)
def globe(g,x,y,z,genre='terre',e=1.,tour_=0.):
    r=.235*e;cy=y+.62*e;sphere(g,x,cy,z,r,monde(genre),8,4,-.25,tour_);im=pied_tripode();h=.36*e
    for a in(pi/4+tour_,3*pi/4+tour_): q=.27*e;plan3(g,im,(x-q*cos(a),y,z-q*sin(a)),(2*q*cos(a),0,2*q*sin(a)),(0,h,0))
    D=.62*e;c,s=cos(tour_),sin(tour_);plan3(g,anneau(.62,.045),(x-D/2*c,cy-D/2,z-D/2*s),(D*c,0,D*s),(0,D,0));D=.70*e;plan3(g,anneau(.70,.075,BO),(x-D/2,cy,z+D/2),(D,0,0),(0,0,-D))
def armil(g,x,y,z,e=1.):
    cy=y+.66*e;sphere(g,x,cy,z,.115*e,monde('terre',72,36),6,3,-.2);D=.66*e
    plan3(g,anneau(.66,.05),(x-D/2,cy-D/2,z),(D,0,0),(0,D,0));plan3(g,anneau(.66,.05),(x,cy-D/2,z+D/2),(0,0,-D),(0,D,0))
    for t,d,ep in((.42,.74,.075),(-.35,.58,.04)): D=d*e;c,s=cos(t),sin(t);plan3(g,anneau(d,ep),(x-D/2*c,cy-D/2*s,z+D/2),(D*c,D*s,0),(0,0,-D))
    b=Rn(1,.5);b.profil(b.y,[(0,4,BO),(5,6,BO,'d'),(7,4,LA,'b'),(10,2,BO),(22,2,LA,'b'),(26,4,BO),(32,3)]);t=tx(b)[0];tour(g,x,y,z,[(0,.17*e),(.07*e,.15*e),(.33*e,.035*e)],t,6)
CUIR=[(116,42,38),(58,76,54),(46,58,84),(134,96,54),(76,48,38),(86,38,50),(60,56,54)]
def livre(g,x,y,z,w,p,h,a,c,seed=0):
    """un livre couche : plat, dos a nerfs, tranches de papier. 5 faces"""
    r=Rn(p,h);H=r.H;W=r.W;r.pose(r.x>-1,3*np.sqrt(np.clip(1-((r.y-H/2)/(H/2))**2*.8,0,1)),c)
    for q in(.10,.30,.50,.70,.90): r.jonc([(W*q,0),(W*q,H)],1.0,3,LA if q in(.10,.90) else c)
    r.pose((r.x>W*.34)&(r.x<W*.46)&(np.abs(r.y-H/2)<H*.26),3.4,LA);dos=tx(r)[0]
    def tranche(l):
        r=Rn(l,h);r.pose(r.x>-1,0,PAR);r.k0=(.86+.16*np.sin(r.y*2.6+np.sin(r.x*.11)*1.2)).astype(np.float32);b=1.35;r.pose((r.y<b)|(r.y>r.H-b),2.4,c);return tx(r)[0]
    r=Rn(p,w);d=r.dcadre(0,0,r.W,r.H);r.pose(r.x>-1,2,c);r.profil(d,[(0,1.4,c),(1,2,c),(3.0,2,LA),(3.9,2,c),(5.2,2,LA),(5.7,2,c),(99,2)]);r.fleur(r.W/2,r.H/2,5.4,6,2,LA)
    for sx in(-1,1):
        for sy in(-1,1): t=atan2(-sy,-sx);[r.feuille(r.W/2+sx*(r.W/2-6.4),r.H/2+sy*(r.H/2-6.4),6.4,t+k,.22,2,LA) for k in(-.5,.5)]
    n=cv2.resize(np.random.default_rng(seed).random((9,9)).astype(np.float32),r.x.shape[::-1],interpolation=cv2.INTER_CUBIC);r.k0=(.86+.26*n-.16*np.clip(1-d/2.4,0,1)).astype(np.float32);plat_=tx(r)[0]
    ca,sa=cos(a),sin(a);f=lambda u,v,k:(x+u*ca-v*sa,y+k,z+u*sa+v*ca);P_2,W2=p/2,w/2
    F=[(dos,(-P_2,W2),(P_2,W2)),(tranche(w),(P_2,W2),(P_2,-W2)),(tranche(p),(P_2,-W2),(-P_2,-W2)),(tranche(w),(-P_2,-W2),(-P_2,W2))]
    for t,A,B in F: q=nom(t);u,v=TX[q].shape[1]/32,TX[q].shape[0]/32;g.quad(f(*A,0),f(*B,0),f(*B,h),f(*A,h),q,[(0,v),(u,v),(u,0),(0,0)])
    q=nom(plat_);u,v=TX[q].shape[1]/32,TX[q].shape[0]/32;g.quad(f(-P_2,W2,h),f(P_2,W2,h),f(P_2,-W2,h),f(-P_2,-W2,h),q,[(0,v),(u,v),(u,0),(0,0)]);C[0]+=5
def pile2(g,x,y,z,n=7,seed=3,ouvert=False):
    q=np.random.default_rng(seed);Y=y
    for i in range(n):
        h=q.uniform(.075,.125);livre(g,x+q.uniform(-.045,.045),Y,z+q.uniform(-.045,.045),q.uniform(.38,.46),q.uniform(.52,.62),h,q.uniform(-.38,.38),CUIR[(i*3+seed)%7],i);Y+=h
    return Y
def ecrit(w,h,seed=1,plan=False):
    r=Rn(w,h);q=np.random.default_rng(seed);W,H=r.W,r.H;r.pose(r.x>-1,0,PAR);n=cv2.resize(q.random((7,7)).astype(np.float32),r.x.shape[::-1],interpolation=cv2.INTER_CUBIC);bd=r.dcadre(0,0,W,H)+2.0*(cv2.resize(q.random((14,14)).astype(np.float32),r.x.shape[::-1],interpolation=cv2.INTER_CUBIC)-.5)
    k=.92+.16*n-.22*np.clip(1-bd/3,0,1);y=H-5
    while y>5:
        a,b=4+q.uniform(0,1),W-4-q.uniform(0,W*.25);L=(np.abs(r.y-y-.35*np.sin(r.x*2.1+y))<.52)&(r.x>a)&(r.x<b)&(np.sin(r.x*.85+y*3)+np.sin(r.x*.37+y)*.8>-1.05);k=np.where(L,.44,k);y-=2.7
    r.k0=k.astype(np.float32);r.t=bd<.4;return tx(r)
def plume(c=(196,186,166)):
    r=Rn(.5,.62);r.t[:]=True;r.z[:]=-9;W,H=r.W,r.H;C_=np.array([(W*(.30+.46*t+.10*sin(t*3)),2+t*(H-4)) for t in np.linspace(0,1,40)]);d=np.full(r.x.shape,99.);tt=np.zeros(r.x.shape);sg=np.zeros(r.x.shape)
    for i,(a,b) in enumerate(zip(C_,C_[1:])): ab=b-a;t=np.clip(((r.x-a[0])*ab[0]+(r.y-a[1])*ab[1])/(ab@ab),0,1);qx,qy=r.x-a[0]-t*ab[0],r.y-a[1]-t*ab[1];l=np.hypot(qx,qy);m=l<d;d=np.where(m,l,d);tt=np.where(m,(i+t)/39,tt);sg=np.where(m,np.sign(ab[0]*qy-ab[1]*qx),sg)
    l=5.6*np.clip((tt-.24)/.16,0,1)**.6*np.clip((1.02-tt)/.3,0,1)**.55;l=np.where(sg<0,l*.72,l);en=(np.sin(tt*31)>.93)&(d>l*.45);M=(d<l)&~en;r.pose(M,2-d*.12+.5*np.sin((tt*70-d*.75)*2),c);r.k0=np.where(M,np.where(np.sin(tt*26-d*.5)>.35,.62,1.02)*np.where(sg>0,1.06,.86),1).astype(np.float32);r.jonc(C_,.75,2,(222,206,172),.5);T=r.z>-8;r.z=np.where(T,r.z,0);r.t=~T;return tx(r)
def ecritoire(g,x,y,z):
    """parchemin deroule, encrier et plume"""
    a=.16;ca,sa=cos(a),sin(a);f=lambda u,v,k:(x+u*ca-v*sa,y+k,z+u*sa+v*ca);im=ecrit(.60,.50,2);w,p=.60,.50;o=f(-.42,p/2,.012);trous(g,im,o,(w*ca,0,w*sa),(p*sa,0,-p*ca),1);R_=.045
    for sx,u in((-1,-.42),(1,-.42+w)):
        r=Rn(p+.02,.3);r.pose(r.x>-1,2,PAR);r.k0=(.80+.34*np.sin(np.clip(r.y/r.H,0,1)*pi)-.18*(np.minimum(r.x,r.W-r.x)<1.2)).astype(np.float32);t=nom(tx(r)[0]);tw,th=TX[t].shape[1]/32,TX[t].shape[0]/32
        for i in range(6):
            b0,b1=[2*pi*(i+q)/6 for q in(0,1)];g.quad(f(u+R_*cos(b0),p/2+.01,R_+R_*sin(b0)),f(u+R_*cos(b0),-p/2-.01,R_+R_*sin(b0)),f(u+R_*cos(b1),-p/2-.01,R_+R_*sin(b1)),f(u+R_*cos(b1),p/2+.01,R_+R_*sin(b1)),t,[(0,th*(i+1)/6),(tw,th*(i+1)/6),(tw,th*i/6),(0,th*i/6)]);C[0]+=1
        b=nom(tx((lambda r:(r.pose(r.x>-1,1+.8*np.sin(np.hypot(r.x-8,r.y-8)*2.2+np.arctan2(r.y-8,r.x-8)),(176,152,108)),r)[1])(Rn(.25,.25)))[0]);q=[f(u+R_*cos(k*pi/3),p/2+.01,R_+R_*sin(k*pi/3)) for k in range(6)];uv=[(.25+.25*cos(k*pi/3),.25-.25*sin(k*pi/3)) for k in range(6)];g.quad(*q[:4],b,uv[:4]);g.quad(q[0],q[3],q[4],q[5],b,[uv[0],uv[3],uv[4],uv[5]]);C[0]+=2
    r=Rn(.8,.25);r.profil(r.y,[(0,2,(44,50,66)),(4,4,(44,50,66),'d'),(9,2,(44,50,66)),(11,3,LA,'b'),(16,2)]);X0,Y0,Z0=f(.36,.02,0);tour(g,X0,y,Z0,[(0,.085),(.07,.10),(.115,.05),(.15,.058)],tx(r)[0],6);plan3(g,plume(),(X0-.075,y+.10,Z0+.03),(.5*.92,0,-.5*.38),(0,.62,0))
def lunette2(g,x,y,z):
    """longue-vue de laiton et de cuir sur trepied : tube a 6 pans"""
    A=np.array((-.40,.50,.03));B=np.array((.42,.86,-.03));u=(B-A)/np.linalg.norm(B-A);v=np.cross(u,(0,1,0));v/=np.linalg.norm(v);w=np.cross(v,u);L=np.linalg.norm(B-A);r=Rn(L,.5);W=r.W
    r.profil(r.x,[(0,3,NO),(3,3,LA,'b'),(6,2,LA),(18,2,LA,'b'),(21,3.4,BF),(24,3,BF),(40,3,LA,'b'),(43,3.6,LA),(W-6,3.4,LA,'b'),(W-3,4.6,LA),(W+1,4)]);r.k0=(.62+.62*np.sin(np.clip((r.y/r.H)*1.0,0,1)*pi)**.9).astype(np.float32);r.haut((r.x>24.5)&(r.x<39.5)&((r.x+r.y)%2.6<.5),3.3,BF);t=nom(tx(r)[0]);TW=TX[t].shape[1]/32;TH=TX[t].shape[0]/32
    S_=[(0,.034),(.30,.042),(.31,.058),(1,.080)];n=6
    for (a,ra),(b,rb) in((S_[0],S_[1]),(S_[2],S_[3])):
        for i in range(n):
            f=lambda s,rr,k:tuple(np.array((x,y,z))+A+u*L*s+(v*cos(2*pi*k/n)+w*sin(2*pi*k/n))*rr);ec=[abs(((k/n-.25+.5)%1)-.5)*2 for k in(i,i+1)];vv=[(.5+.46*(e if 1 else 0))*TH if 0 else (.10+.80*e)*TH for e in ec];vv=[(.5-.42*(1-2*e))*TH if False else TH*(.30+.62*e) for e in ec];g.quad(f(a,ra,i),f(b,rb,i),f(b,rb,i+1),f(a,ra,i+1),t,[(a*TW,vv[0]),(b*TW,vv[0]),(b*TW,vv[1]),(a*TW,vv[1])]);C[0]+=1
    q=Rn(.25,.25);e=np.hypot(q.x-8,q.y-8);q.pose(q.x>-1,3,LA);q.pose(e<6.4,1,(70,92,104));q.k0=np.where(e<6.4,.8+.5*((q.x-q.y)>1),1).astype(np.float32);b_=nom(tx(q)[0]);c=np.array((x,y,z))+B;p=[tuple(c+(v*cos(k*pi/3)+w*sin(k*pi/3))*.080) for k in range(6)];uv=[(.25+.25*cos(k*pi/3),.25-.25*sin(k*pi/3)) for k in range(6)];g.quad(*p[:4],b_,uv[:4]);g.quad(p[0],p[3],p[4],p[5],b_,[uv[0],uv[3],uv[4],uv[5]]);C[0]+=2
    # trepied : trois jambes tournees, une image chacune, et la tete
    m=Rn(.14,.70);m.t[:]=True;m.z[:]=-9;W,H=m.W,m.H
    for a,b,rr,c_ in((H*.0,H*.06,1.5,LA),(H*.06,H*.40,1.6,BO),(H*.40,H*.46,2.4,LA),(H*.46,H*.94,2.2,BO),(H*.94,H,2.6,LA)): m.jonc([(W/2,a+1),(W/2,b)],rr,2,c_)
    T=m.z>-8;m.z=np.where(T,m.z,0);m.t=~T;j=tx(m);top=np.array((x,y+.60,z))
    for k in range(3):
        a=k*2*pi/3+pi/2;ft=np.array((x+.32*cos(a),y,z+.32*sin(a)));d=top-ft;s=np.array((-sin(a),0,cos(a)))*.14;o=ft-s/2;trous(g,j,tuple(o),tuple(s),tuple(d));rad=np.cross(d,s);rad=rad/np.linalg.norm(rad)*.14;trous(g,j,tuple(ft-rad/2),tuple(rad),tuple(d))
    r=Rn(.5,.2);r.profil(r.y,[(0,2,LA),(4,4,LA,'b'),(8,2,LA),(13,2)]);tour(g,x,y+.55,z,[(0,.055),(.05,.07),(.12,.03)],tx(r)[0],5)
def potbleu(W=2.4,H=.9):
    r=Rn(W,H);B1,B2=(46,74,124),(82,112,160);BL=(222,222,212);w,h=r.W,r.H;r.pose(r.x>-1,1,BL);n=8;p=w/n
    r.k0=(1.10-.35*(1-r.y/h)).astype(np.float32);f=lambda M,c:r.pose(M,1.06,c)
    f(np.abs(r.y-h+3)<1.6,B1);f(np.abs(r.y-h+7)<.6,B1);f(np.abs(r.y-3)<1.4,B1);f(np.abs(r.y-6.5)<.5,B1)
    u=(r.x%p)-p/2;fr=(r.y-(h-13))
    f((np.hypot(u,fr)<3.4)&(np.hypot(u,fr)>2.4),B2);f(np.hypot(u,fr)<1.1,B1);f(np.abs(r.y-h+18.5)<.55,B1)
    for i in range(4):       # rinceaux de fleurs bleues
        c=(i+.5)*w/4;q=Rn(W,H);q.z[:]=-9;y0=h*.36;q.fleur(c,y0,8.2,8,2,B1);a=q.z>-8;f(a,B2);q.z[:]=-9;q.fleur(c,y0,5.2,8,2,B1);f(q.z>-8,B1);f(np.hypot(r.x-c,r.y-y0)<1.5,BL)
        for e in(-1,1):
            q.z[:]=-9;C_=[(c+e*(8+a),y0+b) for a,b in bzz((0,-2,4,9,9,-9,11.5,3),24)];q.jonc(C_,.75,0,B1)
            for j,l in((6,5.5),(12,6),(18,5)): q.feuille(*C_[j],l,(1 if j!=12 else -1)*1.3 if e>0 else pi-(1 if j!=12 else -1)*1.3,.26,0,B1)
            f(q.z>-8,B1)
    return tx(r,force=.6)[0]
def fronde(seed=1,L=1.1,l=.62):
    """palme de fougere arborescente : une nervure, des folioles serrees, trois verts"""
    r=Rn(l,L);r.z[:]=-9;W,H=r.W,r.H;q=np.random.default_rng(seed);V=[(62,96,52),(84,122,62),(48,78,46),(104,136,72)];n=int(H/3.6)
    for i in range(n):
        t=.16+.84*i/n;y=t*H;lg=W*.52*sin(pi*min(1,t*.86+.10))**.8+1.5
        for e in(-1,1): r.feuille(W/2,y-2,lg*q.uniform(.86,1.04),(pi/2-e*(1.05-.35*t)),.105,1+q.uniform(0,.8),V[q.integers(4)],e*.16)
    r.jonc([(W/2,0),(W/2,H*.97)],1.1,1.6,(112,120,66),.5);T=r.z>-8;r.z=np.where(T,r.z,0);r.t=~T;return tx(r)
def plante2(g,x,y,z):
    t=Rn(.8,.8);n=np.random.default_rng(2).random((60,60)).astype(np.float32);t.pose(t.x>-1,3*cv2.resize(n,t.x.shape[::-1]),(66,48,36));tour(g,x,y,z,[(0,.22),(.32,.37),(.62,.34)],potbleu(),8,haut=tx(t)[0])
    # 5 palmes, chacune pliee en deux : montante puis retombante
    for k in range(5):
        im=fronde(k+1);a=k*2*pi/5+.3;a_,m=im;H=m.shape[0];d=np.array((cos(a),0,sin(a)));s=np.array((-sin(a),0,cos(a)))*.62;p0=np.array((x,y+.58,z))+d*.05;p1=p0+d*.26+np.array((0,.62+.10*(k%2),0));p2=p1+d*.44+np.array((0,.10-.10*(k%3),0));h=H*52//100
        trous(g,(a_[H-h:],m[H-h:]),tuple(p0-s/2),tuple(s),tuple(p1-p0));trous(g,(a_[:H-h],m[:H-h]),tuple(p1-s/2),tuple(s),tuple(p2-p1))
def cloche(g,x,y,z,c=((196,112,52),(70,96,140))):
    r=Rn(1.4,.4);r.profil(r.y,[(0,4,BO),(5,6,BO,'d'),(8,4,LA,'b'),(11,3,BO),(19,3,BO),(22,6,LA,'b'),(26,5)]);h=Rn(.5,.5);h.profil(16-np.hypot(h.x-16,h.y-16),[(-9,3,LA),(1,4,LA,'b'),(3.4,3,BO),(20,3)]);tour(g,x,y,z,[(0,.24),(.05,.24),(.09,.10),(.16,.12),(.20,.25)],tx(r)[0],8,haut=tx(h)[0]) if 0 else tour(g,x,y,z,[(0,.25),(.10,.22),(.12,.25)],tx(r)[0],8,haut=tx(h)[0])
    # verre : seulement les reflets et le contour, le reste est vide
    q=Rn(.5,.72);W,H=q.W,q.H;ys=H-W*.5;d=np.where(q.y>ys,W/2-np.hypot(q.x-W/2,q.y-ys),W/2-np.abs(q.x-W/2));VR=(206,222,222);q.pose(q.x>-1,1,VR);M=(d>0)&(d<.95);M|=(d>3.2)&(d<5.2)&(q.x<W/2)&(q.y>H*.22)&(q.y<H*.86);M|=(d>6.2)&(d<7.1)&(q.x<W/2)&(q.y>H*.40)&(q.y<H*.80);M|=(d>3)&(d<4)&(q.x>W/2)&(q.y>H*.15)&(q.y<H*.5);q.t=~M;im=tx(q,force=.3);D=.46
    for a in(0,pi/2): plan3(g,im,(x-D/2*cos(a),y+.12,z-D/2*sin(a)),(D*cos(a),0,D*sin(a)),(0,.70,0))
    b=Rn(.3,.24);b.profil(b.y,[(0,2,LA),(3,4,LA,'b'),(6,2,LA),(9,4,LA,'d'),(16,3)]);tour(g,x,y+.81,z,[(0,.04),(.05,.045),(.11,.008)],tx(b)[0],4)
    # papillon : deux ailes en V, brindille
    def aile(c1,sd):
        r=Rn(.22,.26);r.z[:]=-9;W,H=r.W,r.H;r.feuille(0,H*.42,W*1.0,.62,.42,2,c1);r.feuille(0,H*.46,W*.86,-.62,.40,1.6,tuple(v*.86 for v in c1));T=r.z>-8;d=cv2.distanceTransform(T.astype(np.uint8),cv2.DIST_L2,5)/S;an=np.arctan2(r.y-H*.44,r.x);r.pose(T&(d<1.0),r.z,NO);r.k0=np.where(T&(np.abs((an*4.5)%1-.5)<.07),.5,r.k0).astype(np.float32);r.pose(np.hypot(r.x-W*.62,r.y-H*.70)<1.3,3,(230,210,160));r.pose(np.hypot(r.x-W*.56,r.y-H*.20)<1.1,3,c[1]);r.z=np.where(T,r.z,0);r.t=~T;return tx(r)
    A=aile(c[0],1)
    for (py,sc,an) in((.44,1.,.5),):
        for e in(-1,1): o=np.array((x+.02,y+py,z));X_=np.array((cos(an)*e*.20,.05,sin(an)*.13+.10))*sc;plan3(g,A,tuple(o),tuple(X_),(0,.25*sc,.03))
    r=Rn(.3,.5);r.z[:]=-9;r.jonc([(r.W/2+a*r.W,b*r.H) for a,b in bzz((0,0,-.2,.4,.15,.6,.02,1),20)],1.0,1,(96,74,50),.7);[r.feuille(r.W/2+a*r.W,b*r.H,6,t,.28,1,(92,112,62)) for a,b,t in((-.07,.35,2.4),(.05,.55,.6),(.0,.75,2.6))];T=r.z>-8;r.z=np.where(T,r.z,0);r.t=~T;im=tx(r);plan3(g,im,(x-.15,y+.12,z),(.3,0,0),(0,.42,0));plan3(g,im,(x,y+.12,z-.15),(0,0,.3),(0,.42,0))
def sablier(g,x,y,z):
    r=Rn(1.2,.3);r.profil(r.y,[(0,3,BO),(4,5,BO,'d'),(8,3,LA,'b'),(11,3,BO),(20,3)]);h=Rn(.4,.4);h.profil(12.8-np.hypot(h.x-12.8,h.y-12.8),[(-9,3,BO),(1,4,LA,'b'),(3,3,BO),(20,3)]);t,hh=tx(r)[0],tx(h)[0]
    tour(g,x,y,z,[(0,.19),(.07,.18)],t,6,haut=hh);tour(g,x,y+.63,z,[(0,.18),(.07,.19)],t,6,haut=hh)
    q=Rn(.36,.56);W,H=q.W,q.H;v=np.abs(q.y-H/2)/(H/2);l=1.0+(W*.36)*np.sin(np.clip(v,0,1)*pi*.62)**.85;d=l-np.abs(q.x-W/2);M=d>0;VR=(200,216,214);SA=(206,160,92);q.z[:]=0;q.pose(M,1,VR);sb=M&(((q.y<H*.20+3.4*np.clip(1-np.abs(q.x-W/2)/7,0,1))&(q.y>.5))|((q.y>H/2)&(q.y<H*.72))|((np.abs(q.x-W/2)<.5)&(q.y<H/2)));q.pose(sb&(d>.8),1.4,SA);bo=(d<.9)&M;rf=M&(d>1.6)&(d<2.6)&(q.x<W/2)&(v>.25);q.t=~(bo|rf|(sb&(d>.4)));im=tx(q,force=.35);D=.36
    for a in(pi/4,-pi/4): plan3(g,im,(x-D/2*cos(a),y+.07,z-D/2*sin(a)),(D*cos(a),0,D*sin(a)),(0,.56,0))
    m=Rn(.12,.56);m.z[:]=-9;W,H=m.W,m.H
    for y0 in range(0,int(H),1): pass
    rr=[(0,2.4),(.08,1.4),(.2,2.2),(.35,1.3),(.5,2.6),(.65,1.3),(.8,2.2),(.92,1.4),(1,2.4)]
    for (a,ra),(b,rb) in zip(rr,rr[1:]): m.jonc([(W/2,a*H),(W/2,b*H)],ra,2,LA if .35<=a<.65 else BO,rb)
    T=m.z>-8;m.z=np.where(T,m.z,0);m.t=~T;j=tx(m)
    for k in range(3): a=k*2*pi/3+pi/2;c=(x+.15*cos(a),z+.15*sin(a));s=(-sin(a)*.12,cos(a)*.12);plan3(g,j,(c[0]-s[0]/2,y+.07,c[1]-s[1]/2),(s[0],0,s[1]),(0,.56,0))
LST=[('Globe',globe),('Sphère armillaire',armil),('Pile de livres',pile2),('Longue-vue',lunette2),('Écritoire',ecritoire),('Cloche à papillon',cloche),('Sablier',sablier),('Plante',plante2)]
def etagere(out):
    g=G();lab=[];x=.8
    for n_,f in LST: C[0]=0;f(g,x,1. if n_!='Plante' else .55,0);print(n_,C[0]);lab.append(((x,.72 if n_!='Plante' else .30,.8),n_));x+=1.22 if n_!='Sablier' else 1.4
    g.box(0,.86,-.6,8.7,1.,.6,'v_cadre');g.box(8.72,.42,-.6,10.6,.55,.6,'v_cadre');g.quad((-3,-2,-.62),(14,-2,-.62),(14,4,-.62),(-3,4,-.62),'papier_ovale_vert',[(0,6),(17,6),(17,0),(0,0)])
    e,v,f=(5.15,3.2,11.5),(5.15,1.42,0),14.2;g.rendu(out,e,v,f,1900,520,sun=(-.35,.75,.55),sI=.28,amb=1.0,aod=.35,ss=4);etiq2(out,lab,e,v,f,1900,520)
def etiq2(out,lab,e,v,f,W_,H_):
    im=Image.open(out);d=ImageDraw.Draw(im);e=np.array(e,float);F_=np.array(v,float)-e;F_/=np.linalg.norm(F_);R_=np.cross(F_,(0,1,0));R_/=np.linalg.norm(R_);U_=np.cross(R_,F_);k=H_/2/tan(radians(f/2))
    for p,t in lab: w=np.array(p,float)-e;s=w@F_;d.text((W_/2+w@R_/s*k,H_/2-w@U_/s*k),t,font=P_(19),fill=(240,232,214),anchor='mm',stroke_width=3,stroke_fill=(24,20,18))
    im.save(out)
def bureau(out):
    """de pres, sur un bureau"""
    g=G();g.quad((-3,-2,-1.4),(9,-2,-1.4),(9,5,-1.4),(-3,5,-1.4),'papier_ovale_vert',[(0,7),(12,7),(12,0),(0,0)]);g.box(-1,-.2,-1.2,5.6,0,.9,'v_cadre')
    globe(g,.45,0,-.25,'terre',1.25,.5);pile2(g,1.55,0,-.55,8,3);livre(g,1.75,0,.22,.40,.54,.10,.5,CUIR[1],4);ecritoire(g,2.55,0,.25);armil(g,2.55,0,-.65,1.1);cloche(g,3.45,0,-.45);sablier(g,4.05,0,.12);lunette2(g,4.75,0,-.45)
    g.rendu(out,(2.45,1.75,5.3),(2.45,.42,-.2),25,1900,820,sun=(-.35,.75,.55),sI=.28,amb=1.0,aod=.35,ss=4)
if __name__=='__main__': etagere('/tmp/e/f/S4.png');bureau('/tmp/e/f/S5.png')
