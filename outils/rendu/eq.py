"""balustrade, colonnes et murs repeints en version legere ; compte les faces reelles"""
from pl import *
from cmpb import bloc
import peintre, formes as F
C=[0]
def nom(a):
    k=f'eq{len(TX)}';TX[k]=np.clip(a,0,255).astype('uint8');return k
def q_(g,a,b,c,d,t,uv=((0,1),(1,1),(1,0),(0,0))): g.quad(a,b,c,d,t,list(uv));C[0]+=1
def trous(g,im,o,X,Y,cote=2):
    """image a trous posee sur un plan : une face par cote dans le jeu"""
    a,m=im;t=nom(a);H,W=m.shape;C[0]+=cote;o,X,Y=[np.array(v,float) for v in(o,X,Y)]
    for j in range(H):
        i=0
        while i<W:
            if m[j,i]:
                e=i
                while e<W and m[j,e]:e+=1
                f=lambda i,j:tuple(o+X*i/W+Y*(1-j/H));g.quad(f(i,j),f(e,j),f(e,j+1),f(i,j+1),t,[(i/32,j/32),(e/32,j/32),(e/32,(j+1)/32),(i/32,(j+1)/32)]);i=e
            else:i+=1
def boite(g,x0,y0,z0,x1,y1,z1,t,faces='nsewud'):
    A={'n':((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)),'s':((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),'e':((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)),'w':((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)),'u':((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)),'d':((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1))}
    for f in faces: g.quad(*A[f],t);C[0]+=1
BAL=[(0,3.8),(3,3.8),(4,2.2),(6,3),(7,1.9),(10,3.2),(13,4.3),(16,3.9),(20,2.2),(22,1.8),(23,3),(24.5,3),(25.5,2),(27,3.6),(28,3.6)]
def baluster(T1='t_d'):
    p=Pan(1,1,T1,'ore');p.tour(.5,2/16,BAL);a,m=p.fini();return a[:,8:24],m[:,8:24]
def balustrade(g,x,y,z,n_,T='t_p',D='t_d',or_='ore'):
    im=baluster(D)
    for i in range(n_):
        boite(g,x+i,y,z-.2,x+i+1,y+2/16,z+.2,T,'nsu');boite(g,x+i,y+13/16,z-.17,x+i+1,y+14/16,z+.17,or_,'nsd');boite(g,x+i,y+14/16,z-.26,x+i+1,y+1,z+.26,T,'nsud')
        for k in range(3):
            c=x+i+(k+.5)/3
            trous(g,im,(c-.25,y,z),(.5,0,0),(0,1,0));trous(g,im,(c,y,z-.25),(0,0,.5),(0,1,0))
def octo(g,x,y0,y1,z,r0,r1,t,garde,uvh=None):
    a=.62;P8=lambda r,y:[(x+sx*r,y,z+sz*r) for sx,sz in((-a,1),(a,1),(1,a),(1,-a),(a,-1),(-a,-1),(-1,-a),(-1,a))];A,B=P8(r0,y0),P8(r1,y1)
    for i in range(8):
        j=(i+1)%8;p=(A[i],A[j],B[j],B[i])
        if not garde(p): continue
        l=hypot(A[i][0]-A[j][0],A[i][2]-A[j][2]);h=y1-y0;g.quad(*p,t,[(.5-l/2,1),(.5+l/2,1),(.5+l/2,1-h),(.5-l/2,1-h)]);C[0]+=1
def cannel(T='t_p'):
    y,x=np.mgrid[:32,:32];b=TX[T].astype(float)[:32,:32];u=np.abs(x-15.5);k=np.ones((32,32))
    for c in(0,5.5): k=np.where(np.abs(u-c)<1.6,.50,k);k=np.where((np.abs((x-15.5)-c-2)<.6)|(np.abs((x-15.5)+c-2)<.6),1.2,k)
    return nom(b*k[...,None])
def colonne(g,x,y,z,h,garde,T='t_p',lisse=False,bas=True):
    s=T if lisse else cannel(T);G_=lambda p:garde(p)
    b0=y+(.8 if bas else 0);t1=y+h-.8
    yy=b0
    while yy<t1-1e-6: e=min(t1,floor(yy+1e-6)+1);octo(g,x,yy,e,z,.30,.30,s,G_);yy=e
    if bas: octo(g,x,y,y+.40,z,.47,.47,T,G_);octo(g,x,y+.40,y+.50,z,.47,.40,T,G_);octo(g,x,y+.50,y+.8,z,.40,.31,T,G_)
    octo(g,x,t1,t1+.12,z,.37,.37,'ore',G_);octo(g,x,t1+.12,t1+.5,z,.32,.42,'t_d' if T=='t_p' else T,G_);octo(g,x,t1+.5,t1+.62,z,.42,.5,T,G_)
    for f in 'nsewud':
        n0=len(g.t);c0=C[0];boite(g,x-.52,t1+.62,z-.52,x+.52,y+h,z+.52,T,f)
def salle(out):
    g=G();tex('brq',X.T['pierre_lisse_9'] if 'pierre_lisse_9' in X.T else TX['mur']);W,H=16,7
    for a,b,c in((0,W,0),):
        g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)])
    g.quad((0,0,0),(0,0,7),(0,H,7),(0,H,0),'papier_ovale_vert',[(0,H),(7,H),(7,0),(0,0)]);g.quad((W,0,0),(W,0,7),(W,H,7),(W,H,0),'papier_ovale_vert',[(0,H),(7,H),(7,0),(0,0)])
    g.quad((0,0,0),(W,0,0),(W,0,7),(0,0,7),'parquet',[(0,0),(W,0),(W,7),(0,7)])
    dev=lambda p:max(q[2] for q in p)>.001;coin=lambda p:max(q[2] for q in p)>.001 and max(q[0] for q in p)>.001;coin2=lambda p:max(q[2] for q in p)>.001 and min(q[0] for q in p)<W-.001
    colonne(g,0,0,0,6,coin);colonne(g,5,0,0,6,dev);colonne(g,8.5,0,3,6,lambda p:1);colonne(g,11.5,0,0,6,dev,lisse=True);colonne(g,W,0,0,6,coin2)
    # meubles devant le bas des colonnes : seule l'image descend
    for x0,x1 in((3.7,6.3),(13.6,16)): g.box(x0,0,0,x1,1.7,.95,'v_champ');g.box(x0-.08,1.7,0,min(W,x1+.08),1.85,1.05,'v_cadre')
    from PIL import ImageDraw
    g.rendu(out,(8.2,2.7,11.6),(8.2,2.85,0),62,1500,760,sun=(-.4,.6,.7),sI=.35,amb=.98,aod=.8,ss=3)
    im=Image.open(out);d=ImageDraw.Draw(im);im.save(out)
def rampes(out):
    w=Nv();g=w.g;sol(w,-2,-3,20,5)
    for i in range(4): w.p('RAMPE',i,0,0,T)
    tp={'p':'t_p','m':'t_p'}
    for i in range(5):
        for q in(1,3): bloc(g,'balustrade','bras',7+i,0,0,tp,q)
        if i in(0,4): bloc(g,'balustrade','de',7+i,0,0,tp)
    C[0]=0;balustrade(g,14,0,.5,4);print('balustrade legere, faces par bloc',C[0]/4)
    for x in(13.5,18): boite(g,x,0,.12,x+.5,1.0,.88,'t_p');boite(g,x-.06,1.0,.06,x+.56,1.14,.94,'t_p')
    w.rendu(out,(9.2,2.6,15),(9.2,.45,0),21,1500,480,sun=(-.5,.6,.65),sI=.45,amb=.9,aod=.8,ss=3)
def murs(out):
    g=G();t=peintre.gothique(4);k=t.K;L=[('v_cadre','v_champ','ore'),('blanc_veine','rouge_royal','ore'),('bv2','papier','ore')]
    TX['blanc_veine']=AP['blanc_veine'].astype('uint8');TX['rouge_royal']=AP['rouge_royal'].astype('uint8');TX['bv2']=TX['creme'];TX['papier']=TX['papier_ovale_vert'];L[2]=('creme','papier_ovale_vert','ore')
    for n_,(a,b,c) in enumerate(L):
        W=4;A=np.zeros((128,W*32,3));y,x=np.mgrid[:128,:W*32]
        for i,m in enumerate((a,b,c)):
            src=TX[m].astype(float);src=src[y%src.shape[0],x%src.shape[1]];M=np.tile(t.M==i,(1,W));A[M]=(src*np.tile(k,(1,W))[...,None])[M]
        z=nom(A);x0=n_*5;g.quad((x0,0,0),(x0+4,0,0),(x0+4,4,0),(x0,4,0),z,[(0,4),(4,4),(4,0),(0,0)])
    g.quad((-2,0,0),(16,0,0),(16,0,4),(-2,0,4),'parquet',[(0,0),(18,0),(18,4),(0,4)])
    g.rendu(out,(7,2.1,12),(7,1.95,0),24,1500,560,sun=(-.5,.45,.7),sI=.4,amb=.95,aod=.8,ss=3)
if __name__=='__main__':
    for lab,f,h in(('colonne au centre, 6 blocs',lambda p:1,6),('au mur',lambda p:max(q[2] for q in p)>.001,6),('dans le coin',lambda p:max(q[2] for q in p)>.001 and max(q[0] for q in p)>.001,6)): g=G();C[0]=0;colonne(g,0,0,0,h,f);print(lab,C[0],C[0]/h)
    salle('e1.png');rampes('e2.png');murs('e3.png')
    W=Image.new('RGB',(1500,760+480+560+3*56),(30,28,26));d=ImageDraw.Draw(W);y=0
    for f,t in(('e1.png','COLONNES LÉGÈRES : coin, mur, centre, et le bas prolongé derrière des meubles'),('e2.png','BALUSTRADES : 0.12.0 (250 faces), bloc de base (108), proposition (22)'),('e3.png','MÊME MUR GOTHIQUE, 1 FACE : trois mélanges de blocs au choix')):
        i=Image.open(f);d.text((16,y+12),t,font=P_(26),fill=(235,228,214));W.paste(i,(0,y+56));y+=i.height+56
    W.save('eq.png')
