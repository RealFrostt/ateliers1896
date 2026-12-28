"""Petits decors, deuxieme planche : livres refaits, grimoire plat, plantes et lampes en images croisees, tapis rond aux motifs des autres tapis, papiers sobres."""
from mj import *
import mj, tb, tc, cv2
for n,s in dict(flamme='5a2c10 8f4f1c c27f33 e3ab55 f3cf85 fbe8b5 fffbe8',parch='4a3a28 6b563c 8f7752 b09a72 c9b68e dccda8 ece1c4').items(): pd.NOMS.append(n);pd.R7=np.vstack([pd.R7,[pd.h(s)]])
mj.R13=np.array([tons(n) for n in pd.NOMS])
# ------------------------------------------------ livres
def livre2(m,x0,ep,h,p,mat,style,inc=0,z=0):
    n0=len(m.f);x1=x0+ep;E=.22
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
    def plat(w,hh): o=lisse(O(w,hh));o.pose(o.a|True,.42+flou(o,5,.03)+flou(o,.9,.012),mat,bord=0,ombre=0,grain=0);e=np.minimum(np.minimum(w/2-np.abs(o.x),o.y),hh-o.y);o.t[(np.abs(e-1.6)<.3)]-=.08;o.t[e<.5]+=.07;return biseau(o,.5)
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
    if inc:
        C,S=cos(radians(inc)),sin(radians(inc))
        for i in range(n0,len(m.f)): v=m.f[i][0].copy();dx,dy=v[:,0]-x1,v[:,1].copy();v[:,0]=x1+dx*C-dy*S;v[:,1]=dy*C+dx*S;m.f[i]=(v,*m.f[i][1:])
def rangee2():
    m=M();x=-8
    for ep,h,p,c,s,r in((2.1,10.2,7,'cognac',0,0),(2.1,10.2,7,'cognac',0,0),(1.3,8.2,5.8,'parch',2,-.3),(2.5,11.2,7.6,'vert',0,.1),(1.5,8.8,6.2,'bleu',1,-.4),(1.9,9.6,6.6,'rouge',1,0),(1.2,7.8,5.6,'noir',2,-.5)): livre2(m,x,ep,h,p,c,s,z=r);x+=ep+.04
    livre2(m,x+1.6,1.7,9.2,6.4,'cognac',1,inc=11,z=.1);return m
def grimoire2():
    m=M();m.boite(-8,0,-5.4,8,.45,5.4,lambda w,h,**k:mb.cuir(w,h,'cognac',.46),'fblru')
    def pg(w,h,**k):
        o=lisse(O(w,h));n=np.abs(o.x)/(w/2);o.pose(o.a|True,.80-.40*np.exp(-(n/.055)**2)-.10*np.exp(-(n/.16)**2)+flou(o,4,.03),'parch',bord=0,ombre=0,grain=0);K=flou(o,3,1)>2;o.t[K]-=.06
        for i in range(10): # colonne gauche : ecriture en mots
            y=h-3-i*1.75;x=-13.4
            if i<3: x+=4.6
            while x<-2.6: l=RG_.uniform(.9,2.6);o.rect(x,y-.35,min(x+l,-2),y+.35,.36+RG_.uniform(-.04,.08),'encre',bord=0,ombre=0,grain=0);x+=l+.6
        o.rect(-13.4,h-7.3,-9.8,h-2.6,.42,'rouge',bord=.4,ombre=0);o.trait([(-12.6,h-6.4),(-11.6,h-3.4),(-10.6,h-6.4)],.6,'or_',.62,bord=0,ombre=0)
        c=(8,h*.62)
        for r in(4.8,3.9): o.trait(pd.arc(*c,r,r,0,2*pi,40),.5,'encre',.42,bord=0,ombre=0)
        o.trait([(c[0]+3.8*cos(pi/2+k*4*pi/3/1),c[1]+3.8*sin(pi/2+k*4*pi/3)) for k in range(4)],.5,'encre',.45,bord=0,ombre=0);o.boule(*c,1.1,'or_',.2,.5,ombre=0)
        for i in range(3):
            y=5.8-i*1.75;x=2.4
            while x<13: l=RG_.uniform(.9,2.6);o.rect(x,y-.35,min(x+l,13.6),y+.35,.38,'encre',bord=0,ombre=0,grain=0);x+=l+.6
        return biseau(o,.35)
    def tr(w,h,**k): o=O(w,h);o.pose(o.a|True,.58+.12*(np.floor(o.y*2)%2),'parch',bord=0,ombre=0);return o
    m.boite(-7.5,.45,-5,7.5,1.5,5,tr,'fblru',sp=dict(u=pg));r=O(3,6);r.pose(np.abs(r.x)<.8,.48,'rouge',bord=.4,ombre=0);m.quad((.2,.5,6.6),(1.3,.5,6.6),(1.3,1.5,5.02),(.2,1.5,5.02),r,dbl=5);return m
RG_=np.random.default_rng(11)
# ------------------------------------------------ plantes en images croisees
def pot(o,h=15,r=(7.4,9.6),mat='terre'):
    o.tour(0,[(0,r[0]-.6),(.8,r[0]),(h-4.4,r[1]-.8),(h-4.2,r[1]+.8),(h-.6,r[1]+.9),(h,r[1]+.5)],mat,0,.47,grain=.012);K=(o.a)&(o.y<h);g=flou(o,3,.05);o.t[K]+=g[K];o.t[(o.y<h-4.3)&(o.y>h-5.6)&K]-=.13
    for y in(4.6,5.8): o.t[K&(np.abs(o.y-y-.0)<.3)&(np.abs(o.x)<8.6)]-=.07
    o.pose((np.abs(o.x)<r[1]-.2)&(o.y>h-.7)&(o.y<h+.3),.24+flou(o,.8,.06),'bois',bord=0,ombre=0)
def fougere2():
    o=lisse(O(56,54));pot(o);y0=14.6;L=[]
    for i in range(15): u=(i-7)/7;L.append((u,1-abs(u)*.12+.10*sin(i*2.3),i))
    for j,(u,k,i) in enumerate(sorted(L,key=lambda q:(q[2]*4)%15)):
        X=(25*u+1.5*sin(i*1.9))*k;Hm=(34-13*abs(u)**1.5)*k;p=lambda s:(X*s**1.15,y0+Hm*(sin(min(1,s*.86)*pi*.62)*1.02)-abs(u)*9*s**2.6);T=.25+.022*j
        o.trait([p(s) for s in np.linspace(0,1,18)],.6,'feuille',T-.05,bord=0,ombre=.10)
        for s in np.linspace(.16,.98,15):
            (x,y),(x2,y2)=p(s),p(s+.02);d=atan2(y2-y,x2-x);q=1.2+5.6*(1-s)**.7*min(1,s*3.2)
            for e in(-1,1): o.feuille(x,y,q,d+e*(1.05-.2*s),'feuille',.17,T+(.13 if (e>0)==(u<0) else 0)+.08*s)
    return croix(M(),o,a=40)
def aspidistra():
    o=lisse(O(44,58));pot(o,14,(6.6,8.4),'terre');r=np.random.default_rng(9)
    for j in range(13):
        a=pi/2+((j*5)%13-6)*.135;l=r.uniform(24,33)*(1-.12*abs(a-pi/2));T=.26+.017*j;c,s=cos(a),sin(a);ax=lambda t:(l*t*c*1.05+1.2*c*0,14+l*t*s-6.5*t*t*abs(c)*1.6)
        for t in np.linspace(0,1,64):
            x,y=ax(t);w=.35 if t<.32 else .35+2.9*sin(pi*((t-.32)/.68)**.8)**.8;K=np.hypot((o.x-x),(o.y-y)*1.0)<w+.15
            nx=(o.x-x)*s-(o.y-y)*c;o.t[K]=(T+.07*(nx<0)-.03*(np.abs(nx)<.35)+.10*(np.abs(nx)<.3)+.05*t+.025*np.sin(nx*3.2))[K];o.m[K]=pd.NOMS.index('feuille');o.a|=K
        # contour sombre sous chaque feuille
    return croix(M(),o,a=38)
def bouquet2(vase=True,fleurs=True):
    o=lisse(O(38,54));Y=22;r=np.random.default_rng(5)
    if fleurs:
        for i in range(30): a=r.uniform(.05,pi-.05);d=r.uniform(3,12);x,y=d*1.15*cos(a),Y+2+d*1.35*sin(a);o.feuille(x,y,r.uniform(4.5,6.5),a+r.uniform(-.5,.5),t=.24+.011*y)
        for a,l in((.55,15),(1.2,23),(1.8,24),(2.6,15)):
            o.trait([(0,Y),(l*.8*cos(a),Y+l*sin(a))],.6,'feuille',.42,bord=0,ombre=.08);[o.boule(l*(.62+.03*j)*cos(a)*1.05+.5*(-1)**j,Y+l*(.76+.045*j)*sin(a),.9,'lavande',0,.52,ombre=.1,bord=.3) for j in range(7)]
        for f in((-9,Y+8,4,'rose',0),(8.6,Y+9,4,'lin',1),(-4,Y+16.5,4.2,'lin',2),(4.4,Y+18.5,3.7,'rose',.5),(.4,Y+7.4,4.7,'rose',1.4),(12.8,Y+3.4,2.9,'rose',2),(-13,Y+2.4,2.9,'lin',1)): rose(o,*f)
    if not vase:
        for x in(-2.4,-1.2,0,1.2,2.4): o.trait([(x*.45,Y+3),(x*.7,Y-9.6)],.8,'feuille',.36+.03*x,bord=0,ombre=.08)
        o.rect(-1.9,Y-3.4,1.9,Y-1.8,.6,'lin',bord=.7);o.trait([(1.4,Y-2.8),(3,Y-5.4)],.6,'lin',.56,bord=0,ombre=0)
        m=croix(M(),o,a=42);m.f=[(q-[0,(Y-10)/2,0],*w) for q,*w in m.f];return m
    M_,n=o.tour(0,[(0,5),(1.2,5.2),(2.6,3.4),(5,4.8),(9.6,8.4),(13.4,8.6),(17.4,5.4),(20,3.4),(22.4,4.8)],'lin',.22,.66,grain=.008);w=np.arcsin(np.clip(n,-.98,.98));v=o.y;t=o.t.copy()-.16;q=np.hypot(w*6.6,v-11.6)
    K=M_&(((v>.4)&(v<1.2))|((v>18.6)&(v<19.6))|((v>21.2))|((q<4.4)&(q>3.6))|((q<2.6)&(np.cos(np.arctan2(v-11.6,w*6.6)*5)>-.1)&(q>.8))|((np.abs(np.abs(w)-1.05)<.07)&(v>7)&(v<16)));o.pose(K,t,'bleu',bord=0,ombre=0,grain=0)
    return croix(M(),o,a=42)
def vase2(): return bouquet2(fleurs=False)
# ------------------------------------------------ lampes
def flamme(o,x,y,k=1.):
    P=[(x-1.2*k,y+.8*k),(x-1.3*k,y+2*k),(x-.4*k,y+4*k),(x+.2*k,y+5.6*k),(x+.7*k,y+3.8*k),(x+1.3*k,y+2*k),(x+1.1*k,y+.8*k),(x,y)];o.poly(P,.62,'flamme',bord=0,ombre=0);o.pose(((o.x-x)/(.75*k))**2+((o.y-y-1.9*k)/(1.5*k))**2<1,.95,'flamme',bord=0,ombre=0);o.trait([(x,y-.4),(x,y+.8*k)],.5,'noir',.1,bord=0,ombre=0)
def petrole():
    o=lisse(O(22,44));o.tour(0,[(0,6.4),(1,6.6),(1.8,5.6),(2.6,3),(4.6,1.5),(6,2.2),(7,1.4),(9,3.4),(11,5.4),(13.4,5.6),(15.4,3.6),(16.4,2.2)],'or_',.5,.48,grain=.012);M_=(np.abs(o.x)<5.4)&(o.y>10.8)&(o.y<13.4)&o.a;o.t[M_&(np.abs(o.y-12.1)<.35)]-=.14;o.tour(0,[(16.4,2.6),(18.4,2.8),(19,3.6),(19.8,3.6)],'or_',.5,.52,grain=0);o.boule(3.8,17.4,1,'or_',.4)
    r=[(30.4,1.7),(43,1.5)];g=[(19.8,3.4),(21.2,6.4),(24.4,8.2),(27.6,7.4),(30,4.6),(31.4,3)]
    yy=[p[0] for p in g];R=np.interp(o.y,yy,[p[1] for p in g]);G=(np.abs(o.x)<R)&(o.y>19.8)&(o.y<31.4);n=o.x/R;d=np.hypot(o.x/6.5,(o.y-24.6)/5.4);o.pose(G,.98-.42*d**1.6-.07*(np.abs(np.sin(np.arcsin(np.clip(n,-1,1))*5))<.22),'flamme',bord=0,ombre=.1,grain=0)
    C=(np.abs(o.x)<1.9)&(o.y>=31.4)&(o.y<41);o.pose(C,.55,'verre',bord=0,ombre=0,grain=0);o.a[C&(np.abs(o.x)<1.2)&(o.y<40.3)]=False;o.trait([(-.7,32),(-.7,39)],.5,'verre',.9,bord=0,ombre=0);return croix(M(),o,a=42)
def bougeoir():
    o=lisse(O(36,46));o.tour(0,[(0,7),(1.2,7.2),(2.2,5),(3.6,2),(5,1.3),(8,2.4),(10,1.2),(14,1),(16,2),(17.6,1.1),(24,1),(25.4,2.2),(26.6,1.4),(28.4,1.4),(29,3),(30,3.4)],'or_',.5,.48,grain=.012)
    for e in(-1,1):
        o.trait([(0,16.6),(e*4,14),(e*8.6,13.8),(e*12,16.6),(e*12.8,21)],1.4,'or_',.52,bord=.6);mb.volute(o,e*5.4,18.2,2,'or_',.5,-e);o.tour(e*12.8,[(20.6,1.2),(22,1.6),(23,3),(24,3.3)],'or_',.5,.5)
        h=33 if e<0 else 32;o.tour(e*12.8,[(24,1.5),(h,1.4)],'lin',.12,.72,grain=0);flamme(o,e*12.8,h+.3)
        o.trait([(e*12.8-1,h-.4),(e*12.8-1.1,h-3)],.8,'lin',.86,bord=0,ombre=0)
    o.tour(0,[(30,1.7),(38.6,1.5)],'lin',.12,.72,grain=0);o.trait([(1,38),(1.2,34)],.8,'lin',.62,bord=0,ombre=0);flamme(o,0,39);return croix(M(),o,a=20)
def lanterne():
    o=lisse(O(24,64));
    for i in range(7): y=62-i*3.4;o.trait(pd.arc(0,y-1.6,1.0,1.7,0,2*pi,16),.6,'fer',.52,bord=0,ombre=0) if i%2==0 else o.trait([(0,y),(0,y-3.2)],.8,'fer',.46,bord=0,ombre=0)
    o.tour(0,[(35.6,1.6),(36.6,3),(38,1.2),(40,1.2)],'fer',.35,.48);o.tour(0,[(28,10.2),(29,10.6),(30,9.6),(33,5),(35.8,2.4)],'fer',.35,.46,grain=.01);
    for e in(-1,1): mb.volute(o,e*9.8,31.6,1.7,'fer',.5,-e)
    V=(o.y>8)&(o.y<28);w=7.0+2.2*(o.y-8)/20;V&=np.abs(o.x)<w;d=np.hypot(o.x/8,(o.y-17)/10.5);o.pose(V,.96-.44*d**1.5,'flamme',bord=0,ombre=0,grain=0);flamme(o,0,14.6,1.25);o.tour(0,[(8,1.4),(14.8,1.4)],'lin',0,.84,grain=0)
    for u in(-1,-.36,.36,1): P=[(u*7,8),(u*9.2,28)];o.trait(P,1.1 if abs(u)==1 else .8,'fer',.46,bord=.3,ombre=0)
    for e in((-.68),0,.68): x=e*9;o.trait([(x-2.6,24.4),(x,27.6),(x+2.6,24.4)],.7,'fer',.46,bord=0,ombre=0)
    o.tour(0,[(5.6,6),(6.4,8),(8.2,8.2)],'fer',.35,.46);o.tour(0,[(1.6,.4),(2.6,1.4),(3.8,.8),(5.6,4)],'fer',.35,.5);return croix(M(),o,a=42)
def sablier2(): m=mj.sablier();m.f=[(v*.72,*q) for v,*q in m.f];return m
# ------------------------------------------------ tapis rond : bandeau, champ et medaillon des tapis du mod
def tapis2(D=5,C0='Bordeaux et noir',champ=True):
    c=tb.hx(tb.COUL[C0]);k8=tb.K;N=D*32;H=N*k8;b,_=tb.bandeau(c);n=b.shape[0];F=tc.champ_libre(tc.champ_tuile(c,3,4),N,N,0,0)[:H,:H]
    g=tb.T(N,N,c,tb.CH,0,0);yy,xx=np.mgrid[:H,:H];X,Y=(xx+.5)/k8-N/2,(yy+.5)/k8-N/2;r=np.hypot(X,Y);a=np.arctan2(Y,X)%(2*pi);e=20 if D<4 else 28;R=N/2-1
    # medaillon : dessine sur deux fonds, comme dans lot2.py
    L=[]
    for fond in((255,0,255),(0,255,0)):
        W=N//2;q=tb.T(W+20,W+20,c,tb.CH,20,20);q.a[:]=fond;rx=(R-e)*.62;(tb.medaillon(q,rx,rx,False) if rx>=14 else (tb.fleur(q,0,0,12.5,8,tb.NO,tb.NO),tb.fleur(q,0,0,11,8,tb.CR,tb.RO)));z=q.a[20*k8:,20*k8:][:W*k8,:W*k8];L.append(np.concatenate([np.concatenate([z[:,::-1],z],1)[::-1],np.concatenate([z[:,::-1],z],1)],0))
    al=np.abs(L[0].astype(int)-L[1]).max(-1)<12;I=F.copy().astype('uint8');I[al]=L[0][al]
    rep=round(2*pi*(R-e/2)/e);B=(r>R-e);u=(a/(2*pi)*rep%1*n).astype(int)%n;v=np.clip((R-r)/e*n,0,n-1).astype(int);I[B]=b[v,u][B]
    P=np.array(c,float);CH,CP,NO,BO,CR,OR,BR,RO,RS=range(9);P=np.concatenate([P,[(P[CR]+P[OR])/2,(P[OR]+P[BR])/2,P[CH]*1.35,(P[CH]+P[RO])/2,(P[BO]+P[BR])/2]]);s=cv2.resize(I,(N,N),interpolation=cv2.INTER_AREA).astype(float);f=cv2.GaussianBlur(s,(0,0),.9);s=s+(s-f)*.55;d=((s[:,:,None]-P)**2*np.array([.8,1.2,.7])).sum(-1).argmin(-1)
    y,x=np.mgrid[:N,:N];rr=np.random.default_rng(3);k=1+rr.normal(0,.05,(N,N))+.03*np.where((x+y)%2,1,-1);out=np.clip(P[d]*k[...,None],0,255);rq=np.hypot(x+.5-N/2,y+.5-N/2);A=rq<R;fr=(rq>=R-1)&(rq<R+1);an=np.arctan2(y+.5-N/2,x+.5-N/2);A[fr]=(np.floor(an*N/1.5)%2==0)[fr];im=np.dstack([out,A*255]).astype('uint8');m=M();w=D*8;m.quad((-w,.1,w),(w,.1,w),(w,.1,-w),(-w,.1,-w),im,dbl=5);return m
# ------------------------------------------------ papiers sobres
def feuille_(w,h,g,t=.76):
    """papier fin : ecriture en mots, plis legers, bord irregulier d'un pixel"""
    r=np.random.default_rng(g);o=lisse(O(w,h));e=np.minimum(np.minimum(w/2-np.abs(o.x),o.y),h-o.y);b=flou(o,1.2,1);o.pose(e>.02+.45*(b>1.75),t+flou(o,5,.028)-.10*np.exp(-e/1.1)+.015*(o.y/h),'parch',bord=0,ombre=0,grain=0)
    x=np.argmax(o.a,1);o.t[(np.roll(o.a,1,1)==0)&o.a]+=.05;o.t[(np.roll(o.a,-1,0)==0)&o.a]-=.10;return o,r
def lignes(o,r,x0,x1,y0,y1,pas=1.8,t=.40,al=0):
    y=y0
    while y>y1:
        x=x0+(al*r.uniform(0,2));f=x1-r.uniform(0,2.6)
        while x<f: l=r.uniform(.7,2.4);o.rect(x,y-.28,min(x+l,f),y+.28,t+r.uniform(-.05,.10),'encre',bord=0,ombre=0,grain=0);x+=l+.6
        y-=pas
def punaise(o,x,y): o.boule(x,y,1,'or_',.4,.5,ombre=.12,bord=.4)
def p_annonce(): o,r=feuille_(20,28,1);[o.rect(-6+i,23.2-i*1.9,6-i,24.4-i*1.9,.26,'encre',bord=0,ombre=0,grain=0) for i in(0,)];o.rect(-3.4,21,3.4,21.6,.42,'encre',bord=0,ombre=0);lignes(o,r,-7.6,7.8,18,7);o.rect(-2,4,2,4.5,.42,'encre',bord=0,ombre=0);punaise(o,0,26.4);return o
def p_lettre(): o,r=feuille_(18,22,2,.82);lignes(o,r,-6.8,7,18.4,8,1.7,.36,1);o.trait([(1,4.6),(2.4,6),(3,4),(4.4,5.6),(6.4,4.6)],.5,'encre',.34,bord=0,ombre=0);o.t[np.abs(o.y-11)<.25]-=.07;punaise(o,-.6,20.6);return o
def p_croquis():
    o,r=feuille_(16,18,3,.72)
    for q in(4.8,3.2): o.trait(pd.arc(0,9.6,q,q,0,2*pi,30),.45,'encre',.44,bord=0,ombre=0)
    o.trait([(-6,9.6),(6,9.6)],.4,'encre',.5,bord=0,ombre=0);o.trait([(0,3.8),(0,15.4)],.4,'encre',.5,bord=0,ombre=0);o.trait([(-3.4,6.2),(3.4,13)],.4,'encre',.54,bord=0,ombre=0);lignes(o,r,-4,4.6,2.2,1.2);punaise(o,0,16.6);return o
def tourne_(o,x,y,z,g):
    c,s=cos(radians(g)),sin(radians(g));w,h=o.w/4,o.h/2;q=lambda u,v:(x+u*c-v*s,y+u*s+v*c,z);return (q(-w,0),q(w,0),q(w,h),q(-w,h),o)
def papiers():
    m=M()
    for o,x,y,z,g in((p_annonce(),-4,3,.15,-2),(p_lettre(),4.6,5.4,.25,4),(p_croquis(),2.8,-1.6,.35,-5)): a,b,c,d,i=tourne_(o,x,y,z,g);m.quad(a,b,c,d,i,dbl=5)
    return m
def parchemin():
    o,r=feuille_(26,38,5,.70);o.rect(-8,31,8,32.6,.26,'encre',bord=0,ombre=0,grain=0);o.rect(-5,28.8,5,29.4,.42,'encre',bord=0,ombre=0);lignes(o,r,-9.6,10,26,11,1.8);o.trait([(-8,7),(-6,8.6),(-5.4,6),(-3.4,8),(-1,7)],.5,'encre',.34,bord=0,ombre=0);o.boule(6.4,7,2.2,'rouge',.3,.46);o.boule(6.4,7,1.2,'rouge',0,.40,ombre=0);[o.poly([(x,.6),(x+1.3,.6),(6.6,6),(5.6,6)],.40,'rouge',bord=0,ombre=0) for x in(4.6,7)] if 0 else None;m=M();mur(m,o,0,1,.15)
    for y,e in((19.4,1),(.2,0)): # bords roules
        q=O(27,4);q.pose(q.a|True,.62+.16*np.sin(q.y/4*pi)-.10*(q.y<1.2),'parch',bord=0,ombre=0,grain=.01);m.boite(-6.7,y,.1,6.7,y+1.3,1.2,lambda w,h,**k:q,'fud');[m.boite(a,y,.1,a+.02,y+1.3,1.2,lambda w,h,**k:mb.cuir(w,h,'parch',.5),'lr') for a in(-6.7,6.68)]
    return m
CAT2=[('Rangée de livres, refaite',rangee2,1.1),('Grimoire, pages plates',grimoire2,1.05),('Fioles',mj.fioles,.95),('Sablier, réduit',sablier2,.95),('Fougère',fougere2,1.05),('Aspidistra',aspidistra,1.05),('Bouquet',bouquet2,1.05),('Tapis rond, motifs du mod',tapis2,1.32),('Lampe à pétrole',petrole,1.0),('Chandelier',bougeoir,1.0),('Lanterne suspendue',lanterne,1.0),('Papiers punaisés',papiers,.95),('Avis au mur',parchemin,.95)]
if __name__=='__main__':
    D='/home/claude/dessin/';W=480;J=Image.new('RGB',(W*4,W*4),(38,46,42))
    for i,(n,f,z) in enumerate(CAT2[:12]):
        m=f();v=n.startswith(('Pap','Avis'));p='apis' in n;I=rendu(m,W,W,zoom=z,tan_=6 if v else 62 if p else 20,lac=10 if v or p else 26);titre(I,f'{i+1}. {n}  ·  {len(m.f)} f.',17);J.paste(I,(i%4*W,i//4*W))
    s=place((charge('bureau_simple'),0,0,-14,0),(grimoire2(),1,16,-10.5,-8),(rangee2(),-7.5,16,-16,0),(mj.fioles(),12,16,-12,0),(petrole(),6.4,16,-18,0),(charge('chaise_bois'),3,0,8,200),(fougere2(),29,0,-14,0),(aspidistra(),-31,0,-14,0),(papiers(),-20,30,-23.7,0),(parchemin(),22,30,-23.7,0),(lanterne(),0,38,-8,0),(tapis2(5,'Nuit et or' if 'Nuit et or' in tb.COUL else list(tb.COUL)[2]),2,0,12,0),(charge('commode'),62,0,-15,0),(bouquet2(),56,16,-15,0),(bougeoir(),68,16,-15,0));paroi(s,-96,112,80,-24)
    I=rendu(s,W*4,W*2,lac=-4,tan_=11,zoom=3.3,fov=22);J2=Image.new('RGB',(W*4,W*3+W*2));J2.paste(J.crop((0,0,W*4,W*3)),(0,0));J2.paste(titre(I,'En situation, avec tes meubles (13 : avis au mur, à droite)',20),(0,W*3));J2.save(D+'decors-essai-2.png')
