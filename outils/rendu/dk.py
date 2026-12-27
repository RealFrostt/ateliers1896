"""petits decors en images croisees, couleurs fixes ; et scene avec escalier"""
from co import *
import tc
COLS={'bois':(94,58,38),'laiton':(168,128,66),'fonce':(58,44,34),'mer':(96,112,108),'terre':(168,142,92),'terre2':(134,100,60),'fer':(66,62,58),'rouge':(116,42,38),'vert':(58,76,56),'bleu':(50,64,86),'ocre':(146,108,58),'papier':(206,190,152),'papier2':(178,158,118),'feuille':(70,98,56),'feuille2':(96,124,66),'pot':(196,190,176),'bleupot':(62,86,118),'tige':(120,122,72)}
CI=list(COLS)
class Im(Pan):
    def __init__(s,w=1,h=1): Pan.__init__(s,w,h);s.g=np.zeros(s.X.shape,int);r=np.random.default_rng(2).normal(0,.05,s.X.shape);s.b=[np.ones(s.X.shape+(3,))*np.array(COLS[c],float)*(1+r)[...,None] for c in CI]
    def pose(s,M,k,or_=0,ombre=0): s.k=np.where(M,k,s.k);s.g=np.where(M,CI.index(or_),s.g)
    def fini(s): a=np.zeros(s.X.shape+(3,));[a.__setitem__(s.g==i,b[s.g==i]) for i,b in enumerate(s.b)];return np.clip(a*s.k[...,None],0,255).astype('uint8'),s.k>0
    def t(s,C,r,c): s.trait(C,r,c)
    def tr(s,cx,y,p,c): s.tour(cx,y,p,c)
    def boule(s,cx,cy,R,f):
        u,v=(s.X-cx)*32,(s.Y-cy)*32;M=np.hypot(u,v)<R;s.pose(M,np.clip(1.10-.036*(u*.9-v),.52,1.28),f)
        return u,v,M
    def feuille(s,x,y,l,a,c,w=.16):
        u=(s.X-x)*cos(a)+(s.Y-y)*sin(a);v=-(s.X-x)*sin(a)+(s.Y-y)*cos(a);q=u/l;M=(q>0)&(q<1)&(np.abs(v)<l*w*np.sin(pi*np.clip(q,0,1))**.8);s.pose(M,np.where(v>0,1.18,.80),c)
def arc_(cx,cy,rx,ry,a0,a1,rot_=0,n=40): return [(cx+rx*cos(t)*cos(rot_)-ry*sin(t)*sin(rot_),cy+rx*cos(t)*sin(rot_)+ry*sin(t)*cos(rot_)) for t in np.linspace(a0,a1,n)]
def globe():
    p=Im();[p.t([(.5,.20),(.5+e*.10,.14),(.5+e*.20,.03)],1.3,'bois') for e in(-1,1)];p.tr(.5,.04,[(0,1.4),(3,2.6),(5,1.6),(7,1.6)],'bois');u,v,M=p.boule(.5,.60,9.6,'mer')
    n=np.sin(u*.55+v*.21+1)+np.sin(v*.62-u*.17+2)+.7*np.sin(u*.9+v*.8);k=p.k.copy();p.pose(M&(n>.35),k*1.05,'terre');p.pose(M&(n>1.25),k,'terre2');p.t(arc_(.5,.60,.35,.35,-pi*.62,pi*.62,.35),.95,'laiton');p.t(arc_(.5,.58,.37,.07,pi,2*pi),1.0,'laiton');return p.fini()
def armillaire():
    p=Im();p.tr(.5,0,[(0,6),(1.4,6),(2.4,3),(4,1.6),(8,1.3),(10,2.2),(11.5,1)],'bois');c=(.5,.65)
    p.t(arc_(*c,.33,.09,0,pi,.40),.8,'laiton');p.t(arc_(*c,.33,.33,0,2*pi),1.2,'laiton');p.t([(.36,.34),(.64,.96)],.7,'fonce');p.boule(*c,3.6,'mer');p.t(arc_(*c,.33,.09,pi,2*pi,.40),1.2,'laiton');return p.fini()
def livres_(h=1,s=1):
    p=Im(1,h);r=np.random.default_rng(s);y=0
    while y<h-.16:
        t=r.choice([3,4,4,5])/32;w=r.uniform(.50,.72);x=.5+r.uniform(-.07,.07);c=('rouge','vert','bleu','ocre','fonce','bois')[r.integers(6)];M=lambda a,b,c_,d:(p.X>a)&(p.X<b)&(p.Y>c_)&(p.Y<d)
        p.pose(M(x-w/2,x+w/2,y,y+t),1.0,c);p.pose(M(x-w/2,x+w/2,y+t-1/32,y+t),1.25,c);p.pose(M(x-w/2,x+w/2,y,y+1/32),.6,c)
        if r.random()<.55: p.pose(M(x-w/2+.05,x+w/2+.0,y+1/32,y+t-1/32),np.where((p.iy_ if hasattr(p,'iy_') else (p.Y*32).astype(int))%2,.95,.80),'papier');p.pose(M(x-w/2,x-w/2+.05,y,y+t),.85,c)
        else: [p.pose(M(a,a+.035,y+1/32,y+t-1/32),1.0,'laiton') for a in(x-w*.32,x+w*.26)]
        y+=t
    if h==1: p.t([(.34,y+.05),(.66,y+.05)],1.7,'papier')
    return p.fini()
def rouleaux():
    p=Im()
    for x0,y0,x1,y1,c in((.14,.07,.80,.07,'papier'),(.24,.10,.90,.13,'papier2'),(.22,.20,.76,.21,'papier'),(.30,.31,.72,.30,'papier2')): p.t([(x0,y0),(x1,y1)],2.4,c);[p.t([(x,y-.01),(x,y+.01)],2.3,'terre2') for x,y in((x0,y0),(x1,y1))]
    p.t([(.50,.02),(.50,.26)],.9,'rouge');return p.fini()
def plante():
    p=Im(1,2);p.tr(.5,0,[(0,6),(2,6.6),(8,9.4),(13,9.8),(15,8.8),(16.4,10),(18,10)],'pot');v=p.Y*32;u=(p.X-.5)*32;M=(p.k>0)&(v>4)&(v<13)&(np.sin(u*.9+np.sin(v*.9)*1.6)>.25);p.pose(M,p.k,'bleupot');M=(p.k>0)&(((v>14.4)&(v<15.6))|((v>2.4)&(v<3.4)));p.pose(M,p.k,'bleupot')
    r=np.random.default_rng(6)
    for i in range(6): x=.36+i*.056;p.t([(x,.55),(x+(x-.5)*.6,1.35+.09*(i%3))],.8,'tige')
    for i in range(46): x=.5+r.uniform(-.24,.24);y=r.uniform(.82,1.62);a=(0 if x>.5 else pi)+r.uniform(-.75,.75)*(1 if x>.5 else -1);p.feuille(x,y,r.uniform(.18,.32),a,('feuille','feuille2')[i%2],.13)
    return p.fini()
def lunette():
    p=Im()
    for x in(.20,.80): p.t([(.5,.52),(x,.02)],1.2,'bois')
    p.t([(.5,.52),(.52,.02)],1.1,'bois');p.tr(.5,.48,[(0,2),(2,2.4),(4,1.4)],'laiton');p.t([(.20,.52),(.52,.66)],1.9,'laiton');p.t([(.46,.635),(.84,.80)],2.9,'fonce');p.t([(.80,.785),(.88,.82)],3.4,'laiton');p.t([(.45,.63),(.48,.643)],3.2,'laiton');p.t([(.15,.50),(.19,.516)],1.4,'fonce');return p.fini()
DK={'Globe':globe,'Sphère armillaire':armillaire,'Pile de livres':livres_,'Parchemins':rouleaux,'Lunette':lunette,'Plante':plante}
def pose_(g,n_,x,y,z,e=1.,plans=4,tour=0.):
    im=DK[n_]();h=im[1].shape[0]/32*e;q=e/2
    P0=1 if n_=='Lunette' else 2 if n_ in('Parchemins','Pile de livres') else plans
    for i in range(P0): a=tour+i*pi/P0;trous(g,im,(x-q*cos(a),y,z-q*sin(a)),(2*q*cos(a),0,2*q*sin(a)),(0,h,0))
def hall(out):
    g=G();W,Z,H=17,11,9;g.quad((0,0,3),(W,0,3),(W,0,Z),(0,0,Z),'parquet',[(0,3),(W,3),(W,Z),(0,Z)])
    # escalier de 6 marches pleines, 7 de large
    n0=6;zb=5.0
    for i in range(12):
        y,z=i*.5,zb-i*.5;boite(g,5,0 if i==0 else y,z-.5,12,y+.5,z,'v_cadre','su');g.quad((0,y,z-.5),(5,y,z-.5),(5,y+.5,z-.5),(0,y+.5,z-.5),'papier_ovale_vert') if 0 else None
    g.quad((0,0,3),(5,0,3),(5,H,3),(0,H,3),'papier_ovale_vert',[(0,H),(5,H),(5,0),(0,0)]);g.quad((12,0,3),(W,0,3),(W,H,3),(12,H,3),'papier_ovale_vert',[(0,H),(5,H),(5,0),(0,0)])
    for x in(5,12): g.quad((x,0,3),(x,0,-1),(x,H,-1),(x,H,3),'papier_ovale_vert',[(0,H),(4,H),(4,0),(0,0)])
    g.quad((5,6,-1),(12,6,-1),(12,H,-1),(5,H,-1),'papier_ovale_vert',[(0,3),(7,3),(7,0),(0,0)])
    # chemin de 4 de large, qui suit les marches : 2 blocs de tapis par bloc d'escalier
    L=12;t=nom(tc.adapte(4,L,'Bordeaux et noir'));x0,x1=6.5,10.5;s=0.
    for i in range(12):
        y,z=i*.5,zb-i*.5;e=.03;v=L-s;g.quad((x0,y,z+e),(x1,y,z+e),(x1,y+.5+e,z+e),(x0,y+.5+e,z+e),t,[(0,v),(4,v),(4,v-.5),(0,v-.5)]);s+=.5;v=L-s;g.quad((x0,y+.5+e,z+e),(x1,y+.5+e,z+e),(x1,y+.5+e,z-.5+e),(x0,y+.5+e,z-.5+e),t,[(0,v),(4,v),(4,v-.5),(0,v-.5)]);s+=.5
    t2=nom(cv2_rot(tc.adapte(4,9,'Vert sapin et noir',coin=tc.BO)));g.quad((4,.03,6.2),(13,.03,6.2),(13,.03,10.2),(4,.03,10.2),t2,[(0,0),(9,0),(9,4),(0,4)])
    for x in(5.6,11.4): poteau(g,x,5.6,'Boule ciselée')
    for a,b in((.6,4.4),(12.6,16.4)):
        g.box(a+.1,0,3.05,b-.1,.98,4.0,'v_champ');g.box(a,.98,3.0,b,1.1,4.1,'v_cadre')
    for n_,x in(('Globe',1.2),('Sphère armillaire',3.7),('Lunette',13.3),('Globe',15.8)): pose_(g,n_,x,1.1,3.55)
    pile(g,2.4,1.1,3.55);rouleau(g,14.5,1.1,3.5,.8,.1);rouleau(g,14.5,1.1,3.7,.7,-.1);rouleau(g,14.5,1.23,3.6,.75,.2)
    pose_(g,'Plante',4.45,0,4.9);pose_(g,'Plante',12.6,0,4.9)
    g.rendu(out,(8.5,3.4,17.5),(8.5,2.7,3),42,1900,980,sun=(0,1,0),sI=0,amb=1.12,aod=.15,ss=3)
import cv2
cv2_rot=lambda a:cv2.rotate(a,cv2.ROTATE_90_CLOCKWISE)
def face_livres(ep,cote):
    """un cote de la pile : dos des livres (cote=1) ou tranches de papier"""
    r=np.random.default_rng(5);A=np.zeros((sum(e for e,_ in ep),32,3));y=0
    for e,c in ep:
        q=np.array(COLS[c],float);z=A[y:y+e];z[:]=q;
        if cote: z[0]=q*1.3;z[-1]=q*.6;z[1:-1,[4,5,26,27]]=np.array(COLS['laiton'])*1.1;z[1:-1,11:21]=q*.72
        else: z[1:-1]=np.array(COLS['papier'],float);z[1:-1:2]*=.86;z[-1]=q*.6;z[1:-1,0]=q
        y+=e
    return np.clip(A[::-1]*(1+r.normal(0,.04,A.shape[:2]))[...,None],0,255).astype('uint8')
def plat(c):
    q=np.array(COLS[c],float);A=np.zeros((32,32,3));A[:]=q;l=np.array(COLS['laiton'],float);A[3:29,3:29]=l;A[4:28,4:28]=q;A[13:19,13:19]=l*.9;A[15:17,15:17]=q;return np.clip(A*(1+np.random.default_rng(1).normal(0,.04,(32,32)))[...,None],0,255).astype('uint8')
def caisse(g,x,y,z,w,p,h,a,fx,fz,ft):
    """petite boite tournee : 5 faces"""
    C=[(x+u*cos(a)-v*sin(a),z+u*sin(a)+v*cos(a)) for u,v in((-w/2,p/2),(w/2,p/2),(w/2,-p/2),(-w/2,-p/2))]
    for i in range(4):
        (x0,z0),(x1,z1)=C[i],C[(i+1)%4];g.quad((x0,y,z0),(x1,y,z1),(x1,y+h,z1),(x0,y+h,z0),fx if i%2 else fz,[(0,1),(1,1),(1,0),(0,0)])
    q=[(c[0],y+h,c[1]) for c in C];g.quad(*q,ft,[(0,1),(1,1),(1,0),(0,0)])
def pile(g,x,y,z,sous=((( 'rouge',4),('bois',3),('vert',4)),(('ocre',3),('bleu',5)),(('fonce',4),('rouge',3)))):
    r=np.random.default_rng(4)
    for i,l in enumerate(sous):
        ep=[(e,c) for c,e in l];h=sum(e for e,_ in ep)/32;caisse(g,x+r.uniform(-.03,.03),y,z+r.uniform(-.03,.03),.66-.05*i,.48-.03*i,h,(.10,-.22,.30)[i],nom(face_livres(ep,0)),nom(face_livres(ep,1)),nom(plat(l[-1][0])));y+=h
def bout():
    y,x=np.mgrid[:32,:32]-15.5;d=np.hypot(x,y);t=np.arctan2(y,x);A=np.zeros((32,32,3));A[:]=COLS['papier'];A[(np.sin(d*.95+t)>.2)]=np.array(COLS['terre2']);return A.astype('uint8')
def rouleau(g,x,y,z,l,a,R=.075):
    ux,uz=cos(a),sin(a);A=np.zeros((32,32,3));A[:]=COLS['papier'];A[:,14:18]=COLS['rouge'];A[:,:2]=A[:,-2:]=COLS['terre2'];n=6
    for i in range(n):
        t0,t1=[2*pi*(i+q)/n for q in(0,1)];k=.80+.34*max(0,sin((t0+t1)/2));T_=nom(np.clip(A*k,0,255).astype('uint8'));P=lambda s,t:(x+s*l/2*ux-R*cos(t)*uz,y+R+R*sin(t),z+s*l/2*uz+R*cos(t)*ux);g.quad(P(-1,t0),P(1,t0),P(1,t1),P(-1,t1),T_,[(0,1),(1,1),(1,0),(0,0)])
    b=nom(bout())
    for s in(-1,1): e=s*(l/2);g.quad(*[(x+e*ux-R*c*uz,y+R+R*d,z+e*uz+R*c*ux) for c,d in((-1,-1),(1,-1),(1,1),(-1,1))],b,[(0,1),(1,1),(1,0),(0,0)])
def table_(out):
    g=G();W=8.4;H=4.4;g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),'papier_ovale_vert',[(0,H),(W,H),(W,0),(0,0)]);g.quad((0,0,0),(W,0,0),(W,0,7),(0,0,7),'parquet',[(0,0),(W,0),(W,7),(0,7)])
    g.box(.2,0,.1,6.9,.92,1.35,'v_champ');g.box(.1,.92,.02,7.0,1.04,1.45,'v_cadre')
    y=1.04;pose_(g,'Globe',.85,y,.75);pile(g,2.05,y,.75);pose_(g,'Sphère armillaire',3.25,y,.75);rouleau(g,4.4,y,.62,.8,.10);rouleau(g,4.42,y,.80,.7,-.06);rouleau(g,4.40,y+.13,.71,.75,.22);pose_(g,'Lunette',5.5,y,.75);pose_(g,'Plante',7.6,0,.8,1.0)
    deco(g,'Vase couvert','or',6.35,y,.75) if 0 else None
    g.rendu(out,(4.5,2.35,7.0),(4.2,1.35,.6),44,1900,860,sun=(0,1,0),sI=0,amb=1.12,aod=.12,ss=3)
def planche_d(out):
    W=Image.new('RGB',(1900,560),(222,217,206));d=ImageDraw.Draw(W);x=40
    for n_,f in DK.items():
        a,m=f();i=Image.fromarray(np.dstack([a,(m*255).astype('uint8')]));e=8 if a.shape[0]==32 else 7;i=i.resize((i.width*e,i.height*e),0);W.paste(i,(x,500-i.height),i);d.text((x+i.width/2,524),n_,font=P_(20),fill=(40,34,30),anchor='mm');x+=i.width+56
    W.save(out)
if __name__=='__main__': hall('d1.png');table_('d3.png')
