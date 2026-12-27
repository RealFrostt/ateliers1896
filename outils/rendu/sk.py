from sb import *
from PIL import Image,ImageDraw,ImageFont
P_=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
def goth3(out,n=2,ko='/tmp/e/k/o3'):
    st(n);jv.KO=ko;w=Mo();B=('v_cadre','v_champ','or' if n==0 else 'ore','x')
    for x in range(10):
        for y in range(4): w.p('LAMBRIS' if x<3 or x>6 else 'GOTHIQUE',x,y,-1,('v_cadre','v_champ','v_champ','x') if x<3 or x>6 else B)
    w.g.quad((-1,0,0),(11,0,0),(11,0,4),(-1,0,4),'parquet',[(0,0),(12,0),(12,4),(0,4)])
    w.rendu(out,(5,2.2,6.0),(5,1.95,0),64,1300,680,sun=(-.5,.45,.7),sI=.45,amb=.88,aod=.8,ss=3)
def murs(w,L,Z,H,B):
    def mur(p,a,tour):
        for i in range(a):
            x,z=p(i)
            for y in range(H):
                if y<2: w.p('LAMBRIS',x,y,z,B,tour,15)
                elif y==H-1: w.p('CORNICHE',x,y,z,B,tour,15)
                else: w.bloc(x,y,z,x+1,y+1,z+1,'papier_ovale_vert')
    mur(lambda i:(i,-1),L,0);mur(lambda i:(-1,i),Z,3);mur(lambda i:(L,i),Z,1)
def cols(w,style,xs,H,C,pos=None):
    """colonnes engagees : axe dans le plan du mur. xs : abscisse de l'axe"""
    for x in xs:
        v=Mo();v.g=w.g
        for y in range(H-1): v.p('LAMBRIS',5,y,-1,C) if y<2 else v.bloc(0,0,0,0,0,0,'or');v.p('COLONNE',5,y,0,C,0,2)
        r=subprocess.run
        # le mur temoin ne sert qu'a placer la bague
        old=dict(v.m);l=v.g.t;n0=len(l);v.emet(x-5.5,0);
        v.g.t[n0:]=[t for t in v.g.t[n0:] if min(t[2],t[5],t[8])>-.001 or max(t[2],t[5],t[8])>.03]
def salle3(style,out):
    st(style);w=Mo();L=16;H=8;Z=7;B=('v_cadre','v_champ','v_champ','x');C=('t_p','t_d','ore','x')
    w.g.quad((0,0,0),(L,0,0),(L,0,Z),(0,0,Z),'parquet',[(0,0),(L,0),(L,Z),(0,Z)]);murs(w,L,Z,H,B)
    for x in range(L):
        for z in range(Z): w.p('PLAFOND_CAISSONS',x,H,z,B)
    cols(w,style,(0,5.5,10.5,16),H,C);w.rendu(out,(8,2.6,11.2),(8,3.95,0),66,1300,740,sun=(0,1,0),sI=.0,amb=1.12,aod=.8)
def plan(ap,out):
    st(1);w=Mo();B=('v_cadre','v_champ','v_champ','x');C=('t_p','t_d','ore','x');L=6
    for x in range(L):
        for z in range(4):
            pris=not ap and z==0 and x in(0,5) ;tex('sol_ok',np.full((32,32,3),(150,178,128)));tex('sol_non',np.full((32,32,3),(196,92,78)))
            e=.03;w.g.quad((x+e,.0,z+e),(x+1-e,.0,z+e),(x+1-e,.0,z+1-e),(x+e,.0,z+1-e),'sol_non' if pris else 'sol_ok')
    w.g.quad((-1,-.01,-1),(L,-.01,-1),(L,-.01,4),(-1,-.01,4),'v_creux')
    for i in range(-1,L): w.bloc(i,0,-1,i+1,1,0,'papier_ovale_vert')
    for i in range(4): w.bloc(-1,0,i,0,1,i+1,'papier_ovale_vert')
    if ap: 
        v=Mo();v.g=w.g;[v.p('COLONNE',5,y,0,C,0,1) for y in range(3)];v.m={k:q for k,q in v.m.items()};v.l=v.l[:2]+[v.l[2]]
        for x in(0,5.5):
            u=Mo();u.g=w.g
            for y in range(3): u.p('COLONNE',0,y,0,C,0,1)
            n0=len(w.g.t);u.emet(x-.5,-.5);w.g.t[n0:]=[t for t in w.g.t[n0:] if max(t[1],t[4],t[7])<1.3]
    else:
        for x in(0,5):
            u=Mo();u.g=w.g
            for y in range(3): u.p('COLONNE',0,y,0,C,0,2)
            n0=len(w.g.t);u.emet(x,0);w.g.t[n0:]=[t for t in w.g.t[n0:] if max(t[1],t[4],t[7])<1.3]
    w.rendu(out,(2.6,8.4,4.6),(2.6,0,1.35),42,1300,740,sun=(-.4,.8,.4),sI=.35,amb=.9,aod=.6)
# ---------------- kit d'arches
E_=5/32;J=.19;CR=.64
def bord(g,c,p='t_p'):
    for d in(1,-1): g.sweep(c,[(a/16,b/16*d) for a,b in((0,0),(0,1.1),(1.9,1.1),(1.9,0),(2.3,.06))],[p,p,p,'v_creux',None],bouts=True,plan=lambda u,v,w,d=d:(u,v,d*E_+w))
def pleine(g,c,h,m='t_d',e=E_,cote=True):
    for a,b in zip(c,c[1:]):
        g.quad((a[0],a[1],-e),(b[0],b[1],-e),(b[0],b[1],e),(a[0],a[1],e),m)
        if abs(a[0]-b[0])<1e-6: continue
        # par bloc, pour que la texture reste droite
        for z in(-e,e):
            y=max(a[1],b[1]);u0,u1=a[0],b[0];g.quad((a[0],a[1],z),(b[0],b[1],z),(b[0],h,z),(a[0],h,z),m,[(u0,-a[1]),(u1,-b[1]),(u1,-h),(u0,-h)])
def angle(g,x,y,w,h,mir=0,forme='rond',m='t_d',e=E_):
    top=h-1+CR
    if forme=='rond': c=[(w-(w-J)*cos(t*pi/20),top*sin(t*pi/20)) for t in range(11)]
    if forme=='ogive': c=bez((J,0),(J,.55*top),(.45*w+J*.5,.86*top),(w,top),12)
    if forme=='lobe':
        n=max(2,round((w+h)*.8))+.5;c=[]
        for i in range(int(n*8)+1):
            t=i/(n*8);a=t*pi/2;f=1-.16*(1-abs(sin(pi*t*n)))**1.6 if 0<i else 1;c.append((w-(w-J)*cos(a)*f,top*sin(a)*f))
    with g.at(x+(1 if 0 else 0) if not mir else x,y,0,0,0):
        if mir: c=[(-u,v) for u,v in c][::-1]
        n0=len(g.t);pleine(g,c,h,m,e);
        s=-1 if mir else 1
        for z in(-e,e): g.quad((0,0,z),(s*J,0,z),(s*J,h,z),(0,h,z),m)
        if e<.4: bord(g,c)
        else:
            for d in(1,-1): g.sweep(c,[(a/16,b/16*d) for a,b in((0,0),(0,1),(3,1),(3,0))],[m,m,m,None],plan=lambda u,v,q,d=d:(u,v,d*e+q))
def linteau(g,x,y,n,m='t_d',e=E_):
    for i in range(n):
        with g.at(x+i,y,0): 
            c=[(0,CR),(1,CR)];pleine(g,c,1,m,e)
            if e<.4: bord(g,c)
            else:
                for d in(1,-1): g.sweep(c,[(a/16,b/16*d) for a,b in((0,0),(0,1),(3,1),(3,0))],[m,m,m,None],plan=lambda u,v,q,d=d:(u,v,d*e+q))
def pointe(g,x,y):   # deux blocs de large, deux de haut
    c=bez((0,CR),(.45,CR+.02),(.82,.86),(1,1.45),9);c=c+[(2-u,v) for u,v in c[::-1][1:]]
    with g.at(x,y,0): pleine(g,c,2);bord(g,c)
def montant(g,x,y,n,mir=0):
    s=-1 if mir else 1
    for i in range(n):
        with g.at(x,y+i,0):
            g.box(min(0,s*J),0,-E_,max(0,s*J),1,E_,'t_d');c=[(s*J,0),(s*J,1)];bord(g,c if not mir else c[::-1])
def plein(g,x,y,n,h=1):
    for i in range(n):
        for j in range(h): g.box(x+i,y+j,-E_,x+i+1,y+j+1,E_,'t_d')
def pendant(g,x,y):
    g.tour_(x,0,[],'t_p')
    for (a,ra),(b,rb),m in(((0,0),(.12,.05),'ore'),((.12,.05),(.2,.12),'ore'),((.2,.12),(.34,.17),'t_p'),((.34,.17),(.4,.17),'t_p')):
        for k in range(4):
            t0,t1=k*pi/2+pi/4,(k+1)*pi/2+pi/4;q=1.3;g.quad((x+q*ra*cos(t0),y+a,q*ra*sin(t0)),(x+q*ra*cos(t1),y+a,q*ra*sin(t1)),(x+q*rb*cos(t1),y+b,q*rb*sin(t1)),(x+q*rb*cos(t0),y+b,q*rb*sin(t0)),m)
def kit(out):
    st(2);g=G();tex('fond',np.full((32,32,3),(196,190,178)));y=.8
    lab=[]
    def L(x,t): lab.append((x,t))
    montant(g,.4,y,1);L(.6,'Montant');angle(g,1.8,y,1,1);L(2.3,'Angle 1×1');angle(g,3.7,y,2,1);L(4.7,'Angle 2×1');angle(g,6.6,y,2,2);L(7.6,'Angle 2×2');angle(g,9.5,y,2,2,forme='ogive');L(10.5,'Ogive');angle(g,12.4,y,2,2,forme='lobe');L(13.4,'Lobes')
    linteau(g,15.3,y,1);L(15.8,'Linteau');pointe(g,17.2,y);L(18.2,'Pointe');plein(g,20.1,y,1);L(20.6,'Plein');pendant(g,22,y+.3);L(22,'Pendentif')
    W,H=2000,330;g.rendu(out,(11.4,2.2,30),(11.4,1.5,0),7.5,W,H,sun=(-.5,.45,.7),sI=.5,amb=.88,aod=.8,ss=3)
    im=Image.open(out);d=ImageDraw.Draw(im);k=H/2/(30.0*tan(radians(7.5/2)))
    for x,t in lab: d.text((W/2+(x-11.4)*k,H-44),t,font=P_(17),fill=(40,34,30),anchor='mm')
    im.save(out)
def exemples(out):
    st(2);g=G();w=Mo();w.g=g;C=('t_p','t_d','ore','x')
    g.quad((-3,0,-5),(37,0,-5),(37,0,5),(-3,0,5),'parquet',[(0,0),(40,0),(40,8),(0,8)]);g.box(-6,0,-5.2,40,9,-5,'creme')
    def poteau_(x,h): 
        with g.at(x+.5,0,0): 
            for j in range(h): g.box(-.5+.08,j,-.42,.42,j+1,.42,'t_p')
    def baie(x,w_,h): [poteau_(a,h) for a in(x,x+w_+1)]
    # 1 anse de panier, large ; 2 ogive a lobes ; 3 accolade ; 4 mur epais en pierre
    x=0;baie(x,6,5);montant(g,x+1,2,1);montant(g,x+7,2,1,1);angle(g,x+1,3,2,2);angle(g,x+7,3,2,2,1);linteau(g,x+3,4,2);pendant(g,x+4,4.3)
    x=9;baie(x,4,5);angle(g,x+1,2,2,3,forme='lobe');angle(g,x+5,2,2,3,1,forme='lobe')
    x=16;baie(x,6,5);angle(g,x+1,3,2,1);angle(g,x+7,3,2,1,1);pointe(g,x+3,3);plein(g,x+1,4,2);plein(g,x+5,4,2)
    x=25
    for a in(x,x+7):
        for j in range(5): g.box(a,j,-.5,a+1,j+1,.5,'mur')
    angle(g,x+1,3,1,2,m='mur',e=.5);angle(g,x+7,3,1,2,1,m='mur',e=.5);linteau(g,x+2,4,4,'mur',.5)
    g.rendu(out,(16.5,3.0,21),(16.5,2.45,0),25.5,2000,560,sun=(-.45,.5,.75),sI=.45,amb=.9,aod=.8,ss=3)
if __name__=='__main__':
    q=sys.argv[1:] or list('gspk')
    if 'g' in q: goth3('k0.png',0,'/tmp/e/k/o');goth3('k1.png')
    if 's' in q: salle3(1,'l1.png');salle3(2,'l2.png')
    if 'p' in q: plan(0,'m0.png');plan(1,'m1.png')
    if 'k' in q: kit('n0.png');exemples('n1.png')
    def coller(fs,ts,out,vert=False):
        i=[Image.open(f) for f in fs];l=i[0].width;h=max(a.height for a in i)
        if vert:
            W=Image.new('RGB',(l,sum(a.height+56 for a in i)),(30,28,26));d=ImageDraw.Draw(W);y=0
            for a,t in zip(i,ts): d.text((18,y+10),t,font=P_(28),fill=(235,228,214));W.paste(a,(0,y+56));y+=a.height+56
        else:
            W=Image.new('RGB',((l+20)*len(i)-20,h+56),(30,28,26));d=ImageDraw.Draw(W)
            for k,a in enumerate(i): W.paste(a,(k*(l+20),56));d.text((k*(l+20)+18,10),ts[k],font=P_(28),fill=(235,228,214))
        W.save(out)
    coller(['k0.png','k1.png'],('AVANT (0.11.0)','APRÈS : mêmes formes, à plat, accordé au lambris'),'H1.png')
    coller(['l1.png','l2.png'],('Colonnes A : rondes','Colonnes B : menuiserie'),'H2.png')
    coller(['m0.png','m1.png'],('AVANT : la colonne prend le bloc rouge','APRÈS : axe dans le mur, tout le sol est libre'),'H3.png')
    coller(['n0.png','n1.png'],('LE KIT : chaque pièce se pose seule','CE QU\'ON EN FAIT : largeur et hauteur libres'),'H4.png',True)
    W=Image.new('RGB',(2000,3300));y=0
    for f in('H1','H2','H3','H4'): a=Image.open(f+'.png');a=a.resize((2000,int(a.height*2000/a.width)));W.paste(a,(0,y));y+=a.height+6
    W.crop((0,0,2000,y)).save('fin5.png');print(y)
