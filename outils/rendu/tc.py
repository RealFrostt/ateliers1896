"""tapis qui s'adapte : bordure, champ qui se repete, medaillon et coins choisis d'apres la place. Rendu laine."""
import tb,numpy as np,cv2
from tb import *
tb.NIV=1
B32=32
def champ_tuile(c,n=3,seed=4,e=1.5):
    """quart de n x n blocs ; replie, il se raccorde a l'infini. Rendu a tb.K points par pixel"""
    K0=tb.K;tb.K=int(round(K0*e));W=int(round(n*32/e));mg=0;g=T(W,W,c,CH,0,0);rng=np.random.default_rng(seed);m=np.full(g.o.shape,255,np.uint8);m[:3]=m[:,:3]=m[-3:]=m[:,-3:]=0
    # fleurs sur les axes : elles seront completees par le repli
    fleur(g,0,0,7,8,CR,RO);palm(g,W,0,7.5,pi,CR,OR,RO);palm(g,0,W,7.5,-pi/2,RS,OR,RO);fleur(g,W,W,7,8,OR,RO)
    def vol(x,y,r,i):
        a=atan2(y-W/2,x-W/2)+(.6 if i%2 else 2.4);s=1 if i%2 else -1;p=spirale(x,y,r*.93,a,s,1.1);g.l(p,NO,1.7,0);tige(g,p,OR,max(4.8,r*.36),max(3.4,r*.24),.95,(OR,CR,RS));q=p[-1];palm(g,q[0],q[1],max(3.6,r*.38),atan2(p[-1][1]-p[-5][1],p[-1][0]-p[-5][0]),(CR,RS)[i%2],OR,RO)
        for t in(.03,.36): j=int(t*(len(p)-1));fleur(g,p[j][0],p[j][1],max(2.8,r*.18),6,(CR,OR)[int(t>.2)],RO,a)
        if r>9:
            for t in(.17,.52): j=int(t*(len(p)-1));d=atan2(p[j+1][1]-p[j][1],p[j+1][0]-p[j][0]);l=r*.62;saz(g,rot(bz(-l*.45,0,-l*.15,-s*l*.34,l*.15,s*l*.10,l*.60,-s*l*.26),p[j][0],p[j][1],d),r*.066)
    vides(g,m,6.0,15,14,vol,.8)
    def petit(x,y,r,i):
        a=rng.uniform(0,2*pi)
        if r>3.2: palm(g,x,y,r*.85,a,(CR,RS)[i%2],OR,RO)
        else: fleur(g,x+r*.3*cos(a),y+r*.3*sin(a),r*.62,5,(CR,OR,RS)[i%3],RO,a);feuil(g,x-r*.2*cos(a),y-r*.2*sin(a),a+2.6,r*1.0,OR);feuil(g,x,y,a-2.4,r*.9,RS)
    vides(g,m,2.0,5,60,petit,1.1);a=g.a;tb.K=K0;return cv2.resize(a,(n*32*K0,n*32*K0),interpolation=cv2.INTER_AREA)
def champ_libre(tu,W,H,x0,y0):
    """W x H pixels finaux, (x0,y0) : position du coin par rapport au centre du tapis"""
    k=tb.K;n=tu.shape[0];x=np.abs(np.arange(W*k)+.5+x0*k).astype(int)%(2*n);y=np.abs(np.arange(H*k)+.5+y0*k).astype(int)%(2*n);x=np.where(x>=n,2*n-1-x,x);y=np.where(y>=n,2*n-1-y,y);return tu[np.ix_(y,x)]
def plan(w,h):
    """w <= h, en blocs interieurs : (rayon x, rayon y, pas, nombre de medaillons, coin x, coin y) en pixels finaux"""
    if w<2: return (12,12,64,max(1,int(round((h-1)/2.))),0,0)
    r=h/w
    if r>2.15:                                   # couloir : plusieurs medaillons
        n=max(2,int(round(h/(w*1.45))));p=h*32/n;return (w*32*.33,min(w*32*.40,p*.36),p,n,0,0)
    rx=w*32*.27 if w>3 else w*32*.31;ry=min(rx*1.5,rx*(.80+.28*r) if r>1.05 else rx);return (rx,ry,0,1,w*32*.30 if w>=4 else 0,min(h*32*.24,w*32*.40) if w>=4 else 0)
def adapte(w,h,coul='Bordeaux et noir',seed=4,coin=CR,nu=False):
    """un tapis de w x h blocs, n'importe quelle taille a partir de 2 x 2"""
    if w>h: return cv2.rotate(adapte(h,w,coul,seed,coin,nu),cv2.ROTATE_90_CLOCKWISE)
    c=hx(COUL[coul]);k=tb.K;n=32*k;b,a=bandeau(c);tu=TU.setdefault((coul,seed),None)
    if tu is None: tu=TU[(coul,seed)]=champ_tuile(c,3,seed)
    A=np.zeros((h*n,w*n,3),np.uint8);wi,hi=w-2,h-2
    if wi>0 and hi>0:
        W,H=wi*32,hi*32;A[n:-n,n:-n]=champ_libre(tu,W,H,-W/2,-H/2)
        if not nu:
            rx,ry,pas,nb,ex,ey=plan(wi,hi);W2,H2=W//2,H//2;g=T(W2+20,H2+20,c,CH,20,20);g.a[:]=champ_libre(tu,W2+20,H2+20,-20,-20)
            for i in range(nb):
                y=(i-(nb-1)/2)*pas
                if y<-1: continue
                g.oy=20+y
                if rx<14: fleur(g,0,0,12.5,8,NO,NO);fleur(g,0,0,11,8,CR,RO)
                else: medaillon(g,rx,ry,nb==1 and ry*1.8<H/2 and rx>26)
            g.oy=20
            if ex: ecoin(g,W2,H2,ex,ey,coin)
            q=g.a[20*k:,20*k:];d=np.concatenate([q[:,::-1],q],1);A[n:-n,n:-n]=np.concatenate([d[::-1],d],0)
    for i in range(1,w-1): A[:n,i*n:i*n+n]=b;A[-n:,i*n:i*n+n]=b[::-1]
    for j in range(1,h-1): A[j*n:j*n+n,:n]=b.transpose(1,0,2);A[j*n:j*n+n,-n:]=b.transpose(1,0,2)[:,::-1]
    A[:n,:n]=a;A[:n,-n:]=a[:,::-1];A[-n:,:n]=a[::-1];A[-n:,-n:]=a[::-1,::-1];return laine(A,c)
TU={}
def forme(M,coul,seed=4):
    """tapis de forme libre : M, grille de 0 et 1. Bordure tout autour, champ au milieu"""
    c=hx(COUL[coul]);k=tb.K;n=32*k;b,a=bandeau(c);tu=TU.setdefault((coul,seed),None)
    if tu is None: tu=TU[(coul,seed)]=champ_tuile(c,3,seed)
    M=np.array(M);h,w=M.shape;P=np.pad(M,1);A=np.zeros((h*n,w*n,3),np.uint8);F=champ_libre(tu,w*32,h*32,-w*16,-h*16);rot90=lambda m,q:np.rot90(m,-q)
    # angle rentrant : bandes autour du coin, comme l'angle mais retourne
    B_=b;y,x=np.mgrid[:n,:n];d=np.maximum(x,y);ren=np.where((x<y)[...,None],b[y,x],b.transpose(1,0,2)[y,x])
    for j in range(h):
        for i in range(w):
            if not M[j,i]: continue
            s=np.s_[j*n:j*n+n,i*n:i*n+n];m=[P[j,i+1]==0,P[j+1,i+2]==0,P[j+2,i+1]==0,P[j+1,i]==0];t=sum(m)
            if t==0:
                q=[P[j,i]==0,P[j,i+2]==0,P[j+2,i+2]==0,P[j+2,i]==0];A[s]=F[s]
                for e in range(4):
                    if q[e]: A[s]=rot90(ren,e)
            elif t==1: A[s]=rot90(b,m.index(True))
            else:
                e=[r for r in range(4) if m[r] and m[(r+3)%4]];A[s]=rot90(a,e[0]) if e else b
    r=laine(A,c);z=np.repeat(np.repeat(M,32,0),32,1);return r,z>0
def laine(A,c,s=32):
    """noeuds de laine : chaque pixel prend une vraie couleur de la palette, puis varie un peu"""
    k=32*tb.K//s;h,w=A.shape[0]//k,A.shape[1]//k;r=cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA).astype(float);f=cv2.GaussianBlur(r,(0,0),.9);r=r+(r-f)*.55
    P=np.array(c,float);P=np.concatenate([P,[(P[CR]+P[OR])/2,(P[OR]+P[BR])/2,(P[CH]*1.35),(P[CH]+P[RO])/2,(P[BO]+P[BR])/2]]);d=((r[:,:,None]-P[None,None])**2*np.array([.8,1.2,.7])).sum(-1);z=P[d.argmin(-1)]
    R=np.random.default_rng(3);z=z*.80+r*.20;y,x=np.mgrid[:h,:w];n=R.normal(0,.055,(h,w));fil=.030*np.where((x+y)%2,1,-1);ab=np.repeat(R.normal(0,.030,h//4+1),4)[:h][:,None]
    us=cv2.resize(R.random((h//40+2,w//40+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);z=z*(1+n+fil+ab)[...,None];g=z.mean(2,keepdims=True);u=np.clip((us-.5)*.9,0,.28)[...,None];z=z*(1-u*.55)+(g*.75+38)*u*.55
    return np.clip(z,0,255).astype('uint8')
if __name__=='__main__':
    from PIL import Image,ImageDraw,ImageFont
    P_=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
    W=Image.new('RGB',(1900,1500),(222,217,206));d=ImageDraw.Draw(W);e=1.25;L=[(9,13,'Bordeaux et noir',30,50),(6,9,'Vert sapin et noir',430,50),(7,7,'Bleu nuit et bordeaux',710,50),(4,6,'Brun tabac et noir',1030,50),(3,5,'Sarcelle et brun',1230,50),(2,3,'Bordeaux et noir',1390,50),(5,5,'Ivoire et bordeaux',1510,50),
      (13,4,'Bordeaux et noir',710,380),(13,3,'Bleu nuit et bordeaux',1270,380),(11,8,'Ivoire et bordeaux',430,620),(8,12,'Sarcelle et brun',930,620)]
    for w,h,c,x,y in L:
        i=Image.fromarray(adapte(w,h,c,coin=BO if c in('Vert sapin et noir','Ivoire et bordeaux') else CR));i=i.resize((int(i.width*e),int(i.height*e)),Image.LANCZOS);W.paste(i,(x,y));d.text((x,y-26),f'{w} × {h}',font=P_(18),fill=(40,34,30))
    M=np.ones((9,13),int);M[:4,8:]=0;r,m=forme(M,'Bordeaux et noir');i=Image.fromarray(r);k=Image.fromarray((m*255).astype('uint8'));z=(int(i.width*e),int(i.height*e));W.paste(i.resize(z,Image.LANCZOS),(1300,620),k.resize(z,0));d.text((1300,594),'Forme en L',font=P_(18),fill=(40,34,30))
    M=np.ones((8,11),int);M[3:5,4:7]=0;r,m=forme(M,'Vert sapin et noir');i=Image.fromarray(r);k=Image.fromarray((m*255).astype('uint8'));z=(int(i.width*e),int(i.height*e));W.paste(i.resize(z,Image.LANCZOS),(1300,1040),k.resize(z,0));d.text((1300,1014),"Autour d'un escalier ou d'un pilier",font=P_(18),fill=(40,34,30))
    W.save('/tmp/e/f/X1.png');Image.fromarray(adapte(9,13)).resize((864,1248),0).save('/tmp/e/f/X0.png')
