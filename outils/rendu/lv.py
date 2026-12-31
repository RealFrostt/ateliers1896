"""Une seule famille de livres (essai valide le 31 decembre 2026) : rangee qui s'allonge, piles, livres seuls."""
from dc import *
def livre(m,x0,ep,h,p,mat,style,z=0,motif=0,fond=1):
    """debout, dos vers nous. fond=0 : pose sur une planche, le dessous ne se voit pas"""
    x1=x0+ep;E=.22
    def dos(w,hh):
        o=lisse(O(w,hh));u=o.x/(w/2);o.pose(o.a|True,.47-.17*np.abs(u+.22)**1.7+flou(o,(5,1.2),.025)+flou(o,.8,.012),mat,bord=0,ombre=0,grain=0)
        o.t[(np.abs(u)>.72)&(flou(o,1.5,1)>.6)]+=.07;o.t[(o.y<1.2)|(o.y>hh-1.2)]+=.05
        if style==0:
            for f in(.17,.33,.50,.67,.83):
                y=hh*f;o.rect(-w,y-.5,w,y+.5,o.t+.12,mat,bord=0,ombre=0);o.t[(np.abs(o.y-y+1)<.5)]-=.11
            for f in(.09,.91): o.pose(np.abs(o.y-hh*f)<.3,.50-.12*np.abs(u),'or_',bord=0,ombre=0)
            o.pose((np.abs(o.y-hh*.75)<hh*.055),.33-.05*np.abs(u),'rouge' if mat!='rouge' else 'noir',bord=0,ombre=0);o.pose((np.abs(o.y-hh*.75)<.4)&(np.abs(o.x)<w*.28),.62,'or_',bord=0,ombre=0)
            if w>3: [o.pose((np.abs(o.x)+np.abs(o.y-hh*f)<.9),.56,'or_',bord=0,ombre=0) for f in(.25,.415,.585)]
        elif style==1:
            for f in(.06,.10,.90,.94): o.pose(np.abs(o.y-hh*f)<.28,.52-.12*np.abs(u),'or_',bord=0,ombre=0)
            for i in range(3): o.pose((np.abs(o.y-hh*.72+i*1.7)<.35)&(np.abs(o.x)<w*(.30-.05*i)),.60,'or_',bord=0,ombre=0)
            if w>3.4: o.trait(pd.arc(0,hh*.32,1.1,1.6,0,2*pi,16),.5,'or_',.54,bord=0,ombre=0)
        else:
            o.pose((np.abs(o.y-hh*.70)<hh*.10)&(np.abs(u)<.86),.70-.10*np.abs(u),'parch',bord=0,ombre=0);[o.pose((np.abs(o.y-hh*.70-d)<.3)&(np.abs(o.x)<w*.26),.30,'encre',bord=0,ombre=0) for d in(-.9,.6)]
            for f in(.12,.42): o.t[np.abs(o.y-hh*f)<.35]-=.10
        return o
    def plat(w,hh):
        o=lisse(O(w,hh));o.pose(o.a|True,.43+flou(o,5,.03),mat,bord=0,ombre=0,grain=0);e=np.minimum(np.minimum(w/2-np.abs(o.x),o.y),hh-o.y);o.t[e<.5]+=.09;X=np.abs(o.x);Y=o.y-hh/2;or2='or_' if mat not in('parch',) else 'cognac'
        if style!=2:
            o.t[np.abs(e-1.9)<.26]-=.14;o.pose(np.abs(e-1.4)<.26,.50,or2,bord=0,ombre=0)
            if motif==0: d=X/2.6+np.abs(Y)/3.8;o.pose(np.abs(d-1)<.13,.52,or2,bord=0,ombre=0);o.pose(d<.32,.56,or2,bord=0,ombre=0)
            elif motif==1: r=np.hypot(X,Y);o.pose(np.abs(r-2.8)<.27,.52,or2,bord=0,ombre=0);o.pose((np.abs(np.abs(X)-1.1)+np.abs(np.abs(Y)-1.1)<.75)|(r<.45),.55,or2,bord=0,ombre=0)
            elif motif==2: o.pose(np.abs(e-3.)<.26,.46,or2,bord=0,ombre=0);[o.pose((np.abs(X-(w/2-3.6))+np.abs(np.abs(Y)-(hh/2-3.6)))<.8,.56,or2,bord=0,ombre=0) for _ in(0,)]
            else: o.pose((X<w*.26)&(np.abs(Y-hh*.16)<1.5),.34,'rouge' if mat!='rouge' else 'noir',bord=0,ombre=0);o.pose((X<w*.18)&(np.abs(Y-hh*.16)<.3),.58,or2,bord=0,ombre=0)
        else: o.t[np.abs(e-1.6)<.3]-=.09
        return o
    def tr(w,hh):
        o=O(w,hh);o.pose(o.a|True,.62+.07*np.sin(o.x*pi*2.1)+.04*np.sin(o.x*pi*.9+1)+flou(o,(3,.4),.03),'parch',bord=0,ombre=0,grain=0);o.t[np.abs(o.x)>w/2-.5]-=.18;o.t[-3:]-=.14;return o
    b=lambda *a,**k:m.boite(*a,**k);c=ep*.22;zf=z+.45
    # dos arrondi en trois pans, une seule image
    I=dos(ep*2,h*2);P=[(x0,z),(x0+c,zf),(x1-c,zf),(x1,z)];U=[0,.22,.78,1]
    for i in range(3): (a,za),(d,zd)=P[i],P[i+1];m.quad((a,0,za),(d,0,zd),(d,h,zd),(a,h,za),I,(U[i],0,U[i+1],1))
    s=plat(p*2,h*2);m.quad((x1,0,z),(x1,0,z-p),(x1,h,z-p),(x1,h,z),s);m.quad((x0,0,z-p),(x0,0,z),(x0,h,z),(x0,h,z-p),s)
    ch=lambda w,hh:mb.cuir(w,hh,mat,.56);m.quad((x0,h,z),(x1,h,z),(x1-c,h,zf),(x0+c,h,zf),ch(ep*2,1)) if 0 else m.quad((x0+c,h,zf),(x1-c,h,zf),(x1,h,z-.35),(x0,h,z-.35),ch(ep*2,2))
    for a,d in((x0,x0+E),(x1-E,x1)): m.quad((a,h,z-.35),(d,h,z-.35),(d,h,z-p),(a,h,z-p),ch(1,p*2))
    T=tr(ep*2,p*2);m.quad((x0+E,h-.45,z-.35),(x1-E,h-.45,z-.35),(x1-E,h-.45,z-p+.2),(x0+E,h-.45,z-p+.2),T);m.quad((x0+E,h-.45,z-.35),(x0+E,h-.45,z-p),(x0+E,h,z-p),(x0+E,h,z-.35),ch(p*2,1));m.quad((x1,0,z-p+.2),(x0,0,z-p+.2),(x0,h-.45,z-p+.2),(x1,h-.45,z-p+.2),tr(ep*2,h*2))
    if fond:
        for a,d in((x0,x0+E),(x1-E,x1)): m.quad((a,0,z-p),(d,0,z-p),(d,0,z),(a,0,z),ch(1,p*2))
        m.quad((x0+E,.45,z-p+.2),(x1-E,.45,z-p+.2),(x1-E,.45,z-.35),(x0+E,.45,z-.35),T);m.quad((x0+c,0,zf),(x0,0,z-.35),(x1,0,z-.35),(x1-c,0,zf),ch(ep*2,2))
        m.quad((x1-E,h-.45,z-p),(x1-E,h-.45,z-.35),(x1-E,h,z-.35),(x1-E,h,z-p),ch(p*2,1));m.quad((x0+E,0,z-.35),(x0+E,0,z-p),(x0+E,.45,z-p),(x0+E,.45,z-.35),ch(p*2,1));m.quad((x1-E,0,z-p),(x1-E,0,z-.35),(x1-E,.45,z-.35),(x1-E,.45,z-p),ch(p*2,1))
# ------------------------------------------------ ensembles
COUL=['cognac','vert','rouge','bleu','parch','noir']
def tourner(f,A):
    return [(v@A.T,*q) for v,*q in f]
def couche(ep,h,p,mat,style,motif,x=0,y=0,z=0,ang=0):
    m=M();livre(m,0,ep,h,p,mat,style,motif=motif,z=p/2);R=np.array([[0,-1,0],[1,0,0],[0,0,1.]]);f=[(v-np.array([0,h/2,0]),*q) for v,*q in m.f];f=tourner(f,R);c,n=cos(ang),sin(ang);f=tourner(f,np.array([[c,0,n],[0,1,0],[-n,0,c]]));return [(v+np.array([x,y,z]),*q) for v,*q in f]
def tour(H,g,m=None,y=0):
    """H seiziemes de haut, remplis au pixel pres"""
    r=np.random.default_rng(g);m=m or M();n={4:3,8:5,12:8,16:10}[H];e=r.uniform(1.15,2.1,n);e*=H/e.sum();Y=y;prec=None
    for i in range(n):
        c=r.choice([k for k in COUL if k!=prec],p=(lambda w:w/w.sum())(np.array([{'cognac':.3,'vert':.2,'rouge':.2,'bleu':.12,'parch':.12,'noir':.06}[k] for k in COUL if k!=prec])));prec=c
        m.f+=couche(e[i],r.uniform(6.6,7.8),r.uniform(5.,5.9),str(c),2 if c in('parch','noir') else int(r.integers(2)),int(r.integers(4)),r.uniform(-.4,.4),Y,r.uniform(-.4,.4),r.choice([-1,1])*r.uniform(.03,.30)+(pi if r.random()<.25 else 0));Y+=e[i]
    return m
RANGS=[[(2.0,9.2,6.6,'cognac',0),(2.0,9.2,6.6,'cognac',0),(1.3,7.8,5.6,'parch',2),(2.4,10.,7,'vert',0),(1.5,8.2,6,'bleu',1),(1.8,8.8,6.4,'rouge',1),(1.2,7.4,5.4,'noir',2),(2.0,9.4,6.6,'ocre2',0),(1.8,8.4,6.2,'cognac',1)],
 [(1.7,8.6,6.2,'rouge',1),(1.7,8.6,6.2,'rouge',1),(1.7,8.6,6.2,'rouge',1),(2.3,9.6,6.8,'cognac',0),(1.4,7.6,5.6,'vert',1),(1.9,9.,6.4,'bleu',0),(1.2,8.2,5.6,'parch',2),(2.2,9.8,6.8,'vert',0),(1.9,8.6,6.2,'cognac',1)],
 [(2.2,9.8,6.8,'vert',0),(1.5,8.2,5.8,'cognac',1),(1.5,8.2,5.8,'cognac',1),(1.2,7.4,5.4,'parch',2),(2.1,9.2,6.6,'rouge',0),(2.1,9.2,6.6,'rouge',0),(1.4,8.,5.8,'noir',2),(2.0,9.4,6.6,'bleu',0),(2.0,8.8,6.4,'cognac',0)],
 [(1.6,8.4,6.,'bleu',1),(1.6,8.4,6.,'bleu',1),(2.3,9.8,6.8,'rouge',0),(1.3,7.6,5.5,'parch',2),(1.9,9.,6.4,'vert',1),(2.2,9.6,6.8,'cognac',0),(1.5,8.,5.8,'ocre2',1),(2.0,9.2,6.6,'vert',0),(1.6,8.2,6.,'rouge',1)]]
def rangee3(k):
    m=M();L=RANGS[k%4];t=sum(l[0] for l in L);x=-8
    for i,(e,h,p,c,s) in enumerate(L): e*=16/t;livre(m,x,e-.03,h,p,c,s,z=3+((i*7)%4)*-.15,fond=0);x+=e
    return m
def seul(c,s,mo,debout=0,ep=1.7,h=7.6,p=5.6):
    m=M()
    if debout: livre(m,-ep/2,ep,h,p,c,s,motif=mo,z=p/2)
    else: m.f=couche(ep,h,p,c,s,mo)
    return m
def travers():
    m=M();m.f=couche(1.9,7.8,5.9,'cognac',0,2)+couche(1.4,7.,5.3,'vert',1,0,.3,1.9,-.1,.5)+couche(1.5,6.8,5.1,'rouge',1,1,-.2,3.3,.1,-.25);return m
