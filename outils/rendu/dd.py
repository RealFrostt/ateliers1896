"""Troisieme planche : plantes et pots separes, lampes, papiers. Images croisees, 64 px par bloc."""
from dc import *
import dc
from mb import volute
for n,s in dict(laiton='1a120b 342414 573d20 7a5a30 9e7e48 c3a66e ead8a6',fonte='191413 2b231f 40352c 584b3c 736550 94846b bbae94',argent='16171b 2d2e31 4c4d4f 706f6e 969289 bbb5a7 dfd9c8',opale='7d6c50 a8936c cbb88e e4d5b0 f3e9ce fbf6e6 fffef8',lueur='5c3c1e 96682f c89a52 e8c685 f7e2b0 fdf3d6 fffdf2',fonce='0b1410 13231a 1e3626 2e4c33 436844 5f8656 8aa978',tendre='1a2a16 2c4420 43612c 5f803c 7f9d52 a3ba72 cdd9a2',violine='241326 3d1f3c 5a3056 784872 95668d b58cab d8bcd0',faience='56606a 838a8c a9aba6 c9c7ba e0dccd f0ecdf fbf9f1').items():
    pd.NOMS.append(n);pd.R7=np.vstack([pd.R7,[pd.h(s)]])
mj.R13=np.array([tons(n) for n in pd.NOMS])
def limbe(o,ax,w,mat,T,nerv=.10,lum=.09,vein=0,bout=1):
    """feuille le long d'une courbe : ax(s) -> (x,y), w(s) demi-largeur. Bord sombre, nervure claire, cote eclaire en haut."""
    S=np.linspace(0,1,34);P=np.array([ax(s) for s in S]);W=np.array([w(s) for s in S]);x0,y0=P.min(0)-W.max()-1;x1,y1=P.max(0)+W.max()+1;K=(o.x>x0)&(o.x<x1)&(o.y>y0)&(o.y<y1)
    if not K.any(): return
    X,Y=o.x[K],o.y[K];d=np.hypot(X[:,None]-P[:,0],Y[:,None]-P[:,1]);i=d.argmin(1);j=np.clip(i,1,32);tx,ty=(P[j+1]-P[j-1]).T;n=np.hypot(tx,ty)+1e-9;s=((X-P[i,0])*-ty+(Y-P[i,1])*tx)/n;D=d[np.arange(len(i)),i];M_=D<W[i]+.12
    if not M_.any(): return
    haut=np.sign(tx);haut[haut==0]=1;c=s*haut/(W[i]+.3);t=T+lum*c+.07*S[i]-.13*(D>W[i]-.42)*(W[i]>1)+nerv*(np.abs(s)<.32)*(W[i]>.9)
    if vein: t=t+vein*np.sin(S[i]*n.mean()*0+i*1.15+np.abs(s)*1.5)
    k=np.zeros_like(o.a);k[K]=M_;A=np.zeros_like(o.t);A[K]=t
    e=np.roll(k,(1,0),(0,1))&~k&o.a;o.t[e]-=.10;o.t[k]=A[k];o.m[k]=pd.NOMS.index(mat);o.a|=k
def fronde(o,ax,l,mat,T,pas=1.55,ang=1.12,larg=.62,deb=.12,tombe=0,tige=.55):
    S=np.linspace(0,1,120);P=np.array([ax(s) for s in S]);L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]);o.trait(P[::6].tolist()+[P[-1].tolist()],tige,mat,T-.07,bord=0,ombre=0)
    for q in np.arange(L[-1]*deb,L[-1],pas):
        s=np.interp(q,L,S);x,y=ax(s);x2,y2=ax(min(1,s+.02));x3,y3=ax(max(0,s-.02));d=atan2(y2-y3,x2-x3);u=(s-deb)/(1-deb);ll=l*max(.14,max(0,sin(pi*min(1,u*.80+.17)))**.8)
        for e in(-1,1):
            a=d+e*(ang-.35*u);f=lambda t,a=a,ll=ll:(x+ll*t*cos(a),y+ll*t*sin(a)-tombe*ll*t*t);limbe(o,f,lambda t:larg*(1-t)**.55,mat,T+(.10 if (e>0)==(cos(d)>=0) else -.02)+.05*u,nerv=0,lum=.03)
def fougere():
    o=lisse(O(66,50));F=[]
    for i in range(17): u=(i-8)/8;F.append((u,i))
    for j,(u,i) in enumerate(sorted(F,key=lambda f:(f[1]*7)%17)):
        k=1+.10*sin(i*2.7);X=30*u*k;H_=(40-15*abs(u)**1.4)*k;c=.55+.25*abs(u)
        ax=lambda s:(X*(s**1.25),1+H_*(1-(1-min(s/c,1))**2.0)*.92-(H_*.62*max(0,(s-c)/(1-c))**1.7)*(abs(u)*.9+.12))
        fronde(o,ax,6.2-1.4*abs(u),'fonce' if j<7 else 'feuille',.30+.020*j if j<7 else .24+.016*j,pas=1.7)
    return o
def kentia():
    o=lisse(O(72,64))
    for i in range(9): x=(i-4)*.5;o.trait([(x,0),(x*1.6,12)],1.1,'tendre',.34+.02*i,bord=.3)
    for j,(u,h_) in enumerate(((-.95,34),(.98,33),(-.55,48),(.6,47),(.12,56),(-.25,54),(-.8,20),(.82,21),(.35,42))):
        X=31*u;ax=lambda s:(X*s**1.5+u*2,4+h_*(1-(1-min(1,s*1.18))**1.8)-10*abs(u)*max(0,s-.55)**1.4*2.2);fronde(o,ax,12.5-3*abs(u),'fonce' if j<4 else 'feuille',.26+.026*j,pas=2.1,ang=.95,larg=.78,deb=.36,tombe=.32,tige=.8)
    return o
def ficus():
    """trois tiges, larges feuilles vernies qui partent dans tous les sens"""
    o=lisse(O(54,56));r=np.random.default_rng(12);T_=[(-.34,34),(.06,47),(.36,38)];L=[]
    for u,h_ in T_:
        p=lambda s,u=u,h_=h_:(u*22*s**1.5+u*2,h_*s);o.trait([p(s) for s in np.linspace(0,1,10)],1.1,'chene',.34,bord=.3)
        for s in np.linspace(.26,1,8 if h_>40 else 6): L.append((*p(s),r.uniform(-.35,1.0) if s<.95 else r.uniform(1.0,1.5),r.choice([-1,1]),r.uniform(9.5,13.5)*(1.08-.25*s)))
    for j,q in enumerate(r.permutation(len(L))):
        x,y,a,e,l=L[q];ax=lambda s:(x+e*l*s*cos(a),y+l*s*sin(a)-l*.42*s*s);n=j/len(L);limbe(o,ax,lambda s:.3 if s<.10 else 3.3*sin(pi*((s-.10)/.90)**.70)**.72,'fonce' if n<.45 else 'feuille',.26+.24*n,nerv=.15,lum=.11,vein=.018)
    return o
def lierre():
    o=lisse(O(58,58));Y=36;r=np.random.default_rng(8)
    def f(x,y,a,l,T,m):
        for da,k in((0,1.),(1.15,.72),(-1.15,.72)): limbe(o,lambda s:(x+l*k*s*cos(a+da),y+l*k*s*sin(a+da)),lambda s:l*.30*k*sin(pi*(s*.86+.10))**.9,m,T,nerv=.13,lum=.07)
    for j in range(9):
        u=(j-4)/4;b=r.uniform(16,33) if abs(u)>.4 else 7;X=9+15*abs(u);p=lambda s:((X*(1-(1-min(1,s*1.6))**2)+2*sin(s*7+j))*(1 if u>=0 else -1)*max(.3,abs(u)),Y+5*sin(min(1,s*2.6)*pi)*.9-b*max(0,s-.25)/.75)
        o.trait([p(s) for s in np.linspace(0,1,20)],.7,'chene',.40,bord=0,ombre=0)
        for q,s in enumerate(np.arange(.1,1.01,.075 if abs(u)>.4 else .15)): x,y=p(s);f(x+(1.4 if q%2 else -1.4),y,-pi/2+(.8 if q%2 else -.8)+r.uniform(-.3,.3),r.uniform(3.6,5.2)*(1.1-.35*s),.30+.022*j+r.uniform(-.04,.06),'fonce' if q%3 else 'feuille')
    for i in range(16): f(r.uniform(-9,9),Y+r.uniform(0,7),r.uniform(.2,2.9),r.uniform(4,5.4),.34+.012*i,'feuille')
    return o
def lavande():
    o=lisse(O(44,44));r=np.random.default_rng(6)
    for i in range(46): a=pi/2+r.normal(0,.42);l=r.uniform(9,18);limbe(o,lambda s:(l*s*cos(a)*1.1,l*s*sin(a)),lambda s:.62*(1-s)**.4,'sauge',.32+.004*i,nerv=0,lum=.05)
    for i,j in enumerate(r.permutation(23)):
        u=(j-11)/11;l=r.uniform(27,37)-7*abs(u);a=pi/2-u*.62;p=lambda s:(l*s*cos(a)+u*2*s*s,l*s*sin(a)-3*abs(u)*s*s);o.trait([p(s) for s in np.linspace(.2,.98,9)],.55,'sauge',.42,bord=0,ombre=0)
        for q,s in enumerate(np.arange(.66,1.0,.048)): x,y=p(s);k=1.5*(1.15-((s-.76)/.28)**2*.7);[o.boule(x+e*k*.55,y+(.4 if e>0 else 0),k*.62,'lavande',0,.40+.008*i+.10*(e<0)*0+.012*q,ombre=.10,bord=.35) for e in(-1,1)]
    return o
def carnivore():
    o=lisse(O(54,54));r=np.random.default_rng(4)
    for i in range(12): u=(i-5.5)/5.5;l=r.uniform(13,19);ax=lambda s:(l*1.05*s*u*1.15,1+l*s*(1.25-abs(u)*.5)-l*.95*s*s*abs(u)**.6);limbe(o,ax,lambda s:2.3*sin(pi*s**.7)**.8+.2,'fonce',.28+.016*i,nerv=.14,lum=.10,vein=.02)
    def gueule(x,y,k,a,T):
        """deux lobes ouverts, l'interieur rouge, des cils sur le bord"""
        c,s_=cos(a),sin(a);R_=lambda u,v:(x+k*(u*c-v*s_),y+k*(u*s_+v*c))
        for e in(1,-1):
            for q in np.linspace(.35,pi-.35,7): o.trait([R_(5*cos(q),e*(1.4+3.6*sin(q))),R_(6.6*cos(q),e*(1.4+5.8*sin(q)))],.55,'tendre',.62,bord=0,ombre=.06)
            o.poly([R_(5.6*cos(t),e*(.3+4.7*sin(t)**.8)) for t in np.linspace(.02,pi-.02,22)],.44+.10*e*c,'feuille',bord=.9);o.poly([R_(4.6*cos(t),e*(.5+3.5*sin(t)**.85)) for t in np.linspace(.05,pi-.05,20)],.44+.08*e*c+flou(o,1,.05),'rouge',bord=.3,ombre=0)
        o.trait([R_(-5.4,0),R_(5.4,0)],.9,'fonce',.30,bord=0,ombre=0)
    for x,y,k,a,b in((-13,24,.95,2.75,-7),(14,28,1.05,.30,7),(-3,41,1.15,1.95,-3),(8,16,.7,.1,5)):
        o.trait([(0,2),(b*.35,y*.45),(x*.62,y*.88),(x-3*cos(a),y-3*sin(a))],1.3,'tendre',.44,bord=.5);gueule(x,y,k,a,0)
    return o
# ------------------------------------------------ pots : la plante se pose dedans
def base(r,h,prof,mat,lustre,t,orne=None,terre=1,grain=.012):
    o=lisse(O(ceil(r)*2+4,h+3));M_,n=o.tour(0,prof,mat,lustre,t,grain=grain);w=np.arcsin(np.clip(n,-.985,.985));K=M_;o.t[K]+=flou(o,3,.03)[K]
    if orne: orne(o,K,w,o.y)
    if terre: q=prof[-1][1];o.pose((np.abs(o.x)<q-.9)&(o.y>h-.9)&(o.y<h+.6+.4*np.sin(o.x*1.7)),.24+flou(o,.7,.07),'bois',bord=0,ombre=0)
    return o
def urne():
    def f(o,K,w,v):
        G_=K&(v>10.4)&(v<16);o.t[G_]+=.13*np.cos(w*9)[G_];o.t[K&(np.abs(v-16.4)<.4)]-=.16;B_=K&(v>17)&(v<21);s=((w/.62)+.5)%1-.5;o.t[B_&(np.hypot(s*5.2,v-19)<1.5)]+=.16;o.t[B_&(np.hypot(s*5.2,v-19)<.6)]-=.22;o.t[B_&(np.abs(np.abs(s)-.5)<.05)]-=.14
        for e in(-1,1): o.trait(pd.arc(e*10.6,17.8,2.6,2.8,-pi/2 if e>0 else pi/2,pi/2 if e>0 else 3*pi/2,14),1.2,'fonte',.50,bord=.5)
        L_=K&(v>21.6);o.t[L_]+=.10*np.sign(np.sin(w*13))[L_]*(v[L_]<23)
    return base(12.6,24,[(0,7.4),(1.6,7.4),(2.2,6.4),(3.4,5.6),(5,2.9),(7.4,2.7),(9,4.2),(10.4,6.6),(13,9),(16,10),(17,9.4),(21,9.2),(21.8,11),(23,12.4),(24,12.2)],'fonte',.25,.42,f)
def terre_cuite():
    def f(o,K,w,v):
        K1=K&(v<15);T=flou(o,2.4,1);o.t[K1&(T>.9)]+=.10;o.t[K&(np.abs(v-15.2)<.45)]-=.18;o.t[K&(np.abs(v-9.6)<.35)]-=.10;o.t[K&(np.abs(v-10.3)<.3)]+=.08
        a=((w/.5)+.5)%1-.5;o.t[K1&(v>10.8)&(v<14.4)&(np.abs(v-11-3*(1-(2*a)**2))<.42)]-=.13;U=flou(o,1.6,1);k=K&(v<5)&(U>.5);o.m[k]=pd.NOMS.index('fonce');o.t[k]+=.06;k=K&(U<-1.5);o.t[k]+=.14
    return base(10.6,20,[(0,6.2),(.8,6.6),(14.8,8.7),(15.2,8.9),(15.6,10.2),(19.4,10.5),(20,10.1)],'terre',.05,.46,f)
def faience():
    def f(o,K,w,v):
        t=o.t.copy()-.20;s=((w/.98)+.5)%1-.5;q=np.hypot(s*8.8,(v-10.6)*.95);a=np.arctan2(v-10.6,s*8.8)
        D_=K&(((q<3.6)&(q>1.6)&(np.cos(a*6)>-.15))|(q<.9)|((q>4.6)&(q<5.1))|((np.abs(np.abs(s)-.5)<.045)&(v>4)&(v<17))|((np.abs(np.abs(s)-.5)<.17)&(np.abs(v-10.6)<.9))|(np.abs(v-2.2)<.35)|(np.abs(v-18.2)<.35)|((v>18.9)&(v<20.4)&(np.sin(w*11)>0)));o.pose(D_,t,'bleu',bord=0,ombre=0,grain=0);o.t[K&(np.abs(o.x+5)<.5)&(v>5)&(v<16)]+=.10
    return base(11.4,21,[(0,6.8),(1.2,7.2),(1.8,6.6),(4,8.4),(8,10.2),(12,10.8),(16,10.2),(18.6,9),(19.4,10),(20.6,10.8),(21,10.6)],'faience',.35,.66,f)
def cuivre_():
    def f(o,K,w,v):
        B_=K&(v>3)&(v<15);o.t[B_]+=(.055*np.sin(w*15+np.floor(v/1.3)*1.6)*np.sin(v*2.4*2))[B_];o.t[K&((np.abs(v-3)<.35)|(np.abs(v-15.4)<.35))]-=.2
        for e in(-1,1): o.trait(pd.arc(e*9.6,11.4,2.3,2.7,0,2*pi,18),1,'laiton',.55,bord=.4);o.boule(e*8.8,14,1.3,'laiton',.3,.5)
        U=flou(o,2,1);k=K&(U>1.3);o.t[k]-=.09
    return base(11.4,18,[(0,6.4),(1,7),(3,8.2),(8,9.3),(13,8.9),(15.4,8.2),(16.6,9.6),(17.6,10),(18,9.7)],'cuivre',.55,.44,f)
# ------------------------------------------------ lampes
def halo(o,K,cx,cy,rx,ry,ct=0,h_=.97,b=.50): d=np.hypot((o.x-cx)/rx,(o.y-cy)/ry);o.pose(K,np.clip(h_-b*d**1.55,.30,.98)+ct,'lueur',bord=0,ombre=0,grain=0)
def lampadaire():
    o=lisse(O(34,66))
    for e in(-1,1): o.trait([(0,5),(e*3,5.4),(e*6.4,3.6),(e*8.6,1)],1.5,'laiton',.44,bord=.6);volute(o,e*8.4,1.8,1.7,'laiton',.52,e)
    o.tour(0,[(2,1.6),(3.4,2.6),(5,2.8),(6.6,1.2),(8,1.9),(9.4,.9),(20,.8),(21,1.7),(22.4,1.9),(23.6,.9),(38,.8)],'laiton',.45,.42,grain=.01)
    P=[(38.6,12.8),(40,12.4),(43,11),(47,11.4),(51,12),(54.4,10.6),(57,7.4),(59,4.6),(60.4,4.2)];Y=[p[0] for p in P];R_=np.interp(o.y,Y,[p[1] for p in P]);n=np.clip(o.x/R_,-.99,.99);w=np.arcsin(n);sc=38.6+1.1*np.abs(np.sin(w*3.2));K=(np.abs(o.x)<R_)&(o.y>sc)&(o.y<60.4)
    halo(o,K,0,47,15,17,.075*np.cos(w*18)-.03,.92,.40);o.t[K&(o.y>57.4)]-=.10;o.t[K&(np.abs(o.y-43)<.3)]-=.08;Z_=K&(o.y<41.2);o.pose(Z_&(np.abs(o.y-sc-1.4)<.55),.50+.14*np.cos(w*14),'laiton',bord=0,ombre=0)
    F_=(np.abs(o.x)<12.8)&(o.y<=sc)&(o.y>sc-5.4-.7*np.sin(o.x*2.3))&(np.floor(o.x*2)%2==0);o.pose(F_,.60+.05*(o.y-34)-.05*np.abs(o.x)/6,'laiton',bord=0,ombre=0,grain=.05);o.pose((np.abs(o.x)<12.9)&(np.abs(o.y-sc)<.5),.62,'laiton',bord=0,ombre=0)
    o.tour(0,[(60.2,4.4),(61,4.4),(61.6,1.4),(62.6,2),(63.6,1.6),(65,.4)],'laiton',.5,.48);return o
def abat(o,cx,y0,y1,r0,r1,T=0):
    """abat-jour de verre opale, clair en bas ou est la flamme"""
    v=(o.y-y0)/(y1-y0);R_=r0+(r1-r0)*np.clip(v,0,1)**.62;K=(np.abs(o.x-cx)<R_)&(v>0)&(v<1);n=(o.x-cx)/np.maximum(R_,.1);o.pose(K,.90+T-.26*np.abs(n)**2.2-.20*v**1.4,'opale',bord=0,ombre=.1,grain=0);o.t[K&(v<.10)]=.60;o.t[K&(np.abs(n+.5)<.07)&(v>.2)&(v<.8)]=.97
def etudiant(bras=1):
    o=lisse(O(42,50));o.tour(0,[(0,7.4),(1,7.6),(2,6.6),(2.8,3.6),(3.8,2),(5.4,1.4),(7,1.9),(8.4,.9),(43,.75)],'laiton',.5,.42,grain=.01);o.trait(pd.arc(0,45.4,1.9,2.1,0,2*pi,20),.95,'laiton',.52,bord=.4)
    for y in(14,27.6): o.tour(0,[(y,.9),(y+.6,1.7),(y+2.4,1.7),(y+3,.9)],'laiton',.5,.52)
    if not bras: return o
    o.trait([(0,29),(-5,29.4),(-9.4,27.4),(-11,23.8)],1.2,'laiton',.50,bord=.4);o.trait([(0,29),(5,28.6),(9,29.6),(11,32)],1.2,'laiton',.50,bord=.4);volute(o,-3.6,26.6,1.9,'laiton',.46,1);volute(o,4,31.4,1.7,'laiton',.46,-1)
    o.tour(-11,[(17.4,.5),(18.4,1.3),(20,1.7),(23.4,1.7),(24,2.6),(24.8,2.7)],'laiton',.5,.46);abat(o,-11,24.6,33,8.2,2.6);K=(np.abs(o.x+11)<1.5)&(o.y>32.6)&(o.y<40);o.pose(K,.55,'verre',bord=0,ombre=0,grain=0);o.a[K&(np.abs(o.x+11)<.9)&(o.y<39.4)]=False;o.trait([(-11.6,33.4),(-11.6,38.4)],.5,'verre',.93,bord=0,ombre=0)
    o.tour(11,[(24.6,.5),(25.6,1.6),(27,3.4),(30,4.2),(33,3.8),(35,2)],'vert',.55,.56,grain=0);o.t[(np.abs(o.y-29.8)<.3)&(np.abs(o.x-11)<4)]-=.1;o.tour(11,[(34.6,2.3),(35.6,2.5),(36.2,1.2),(37.4,1.5),(38.4,.4)],'laiton',.5,.5);return o
def petrole2():
    o=lisse(O(24,46));o.tour(0,[(0,6.8),(2.4,6.8),(3,6)],'fer',.25,.30,grain=.02);o.tour(0,[(3,5.4),(4,5),(5,2.2),(7,1.4),(9,2.4),(10,1.5)],'laiton',.5,.44,grain=.01)
    M_,n=o.tour(0,[(10,1.8),(11.4,4.2),(14,6),(17,6.2),(19,5),(20,2.6)],'rouge',.5,.50,grain=0);w=np.arcsin(np.clip(n,-.98,.98));o.t[M_]+=.07*np.cos(w*10)[M_]*((o.y>12)&(o.y<18.4))[M_];o.pose(M_&(np.abs(o.y-15.6)<.45),.54,'laiton',bord=0,ombre=0)
    o.tour(0,[(20,2.8),(21,3),(22,2.6),(23.4,4.2),(24.2,4.3)],'laiton',.5,.48,grain=0);o.t[(np.abs(o.y-22.9)<.4)&(np.abs(o.x)<4)&(np.floor(o.x*2)%2==0)]-=.18;o.boule(4,21.4,1,'laiton',.4,.54)
    P=[(24.2,3.6),(25.6,6),(28.4,8.6),(31.4,8.8),(33.6,6.8),(35,6.6),(37,8.6),(38,9.2)];R_=np.interp(o.y,[p[0] for p in P],[p[1] for p in P]);n=np.clip(o.x/R_,-.99,.99);w=np.arcsin(n);top=37+.9*np.cos(w*7);K=(np.abs(o.x)<R_)&(o.y>24.2)&(o.y<top);halo(o,K,0,29.4,10,9,.035*np.cos(w*14),1.0,.36);o.t[K&(o.y>top-.7)]=.92;o.t[K&(np.abs(o.y-34.2)<.45)]-=.12
    K=(np.abs(o.x)<1.7)&(o.y>=top)&(o.y<45);o.pose(K,.52,'verre',bord=0,ombre=0,grain=0);o.a[K&(np.abs(o.x)<1.1)&(o.y<44.4)]=False;o.trait([(-.8,38.6),(-.8,43)],.5,'verre',.93,bord=0,ombre=0);return o
def lanterne2(chaine=1):
    o=lisse(O(26,64))
    if chaine:
        for i in range(8): y=63-i*2.9;(o.trait(pd.arc(0,y-1.5,.9,1.6,0,2*pi,14),.55,'fer',.55,bord=0,ombre=0) if i%2==0 else o.trait([(0,y-.2),(0,y-2.8)],.8,'fer',.46,bord=0,ombre=0))
    o.trait(pd.arc(0,38.6,1.5,1.7,0,2*pi,16),.8,'fer',.52,bord=0,ombre=0);o.tour(0,[(33.4,2.6),(34.4,3),(35,1.4),(36,1.9),(37,.8)],'fer',.35,.48)
    o.poly([(-9.8,28.6),(9.8,28.6),(7.4,30.6),(3,34),(-3,34),(-7.4,30.6)],.40+.02*o.x*-.6,'fer',bord=1);o.t[(np.abs(o.y-29)<.35)&(np.abs(o.x)<9.6)]+=.14
    for x in(-3.4,3.4): o.trait([(x*2.6,28.8),(x*.8,33.8)],.6,'fer',.60,bord=0,ombre=0)
    for e in(-1,1): volute(o,e*10,30.8,1.9,'fer',.56,-e)
    for x in np.arange(-7.5,8,2.5): o.trait([(x,28.4),(x,30)],.6,'fer',.56,bord=0,ombre=0)
    y0,y1=8.6,28;R_=6+2.8*(o.y-y0)/(y1-y0);K=(o.y>y0)&(o.y<y1)&(np.abs(o.x)<R_);f=np.abs(o.x)/R_;pan=np.where(f<.42,0.,-.09);halo(o,K,0,16.6,9.4,12.5,pan,.98,.46)
    for q in(-1,-.42,.42,1): o.trait([(q*6,y0),(q*8.8,y1)],1. if abs(q)==1 else .8,'fer',.50,bord=.2,ombre=.10)
    for a,b in((-1,-.42),(-.42,.42),(.42,1)): # tracerie en ogive
        m_=(a+b)/2;R1=8.5;o.trait([(a*8.3,24.4),(m_*8.7,27.6),(b*8.3,24.4)],.6,'fer',.48,bord=0,ombre=.06)
        yb=11.4;o.trait([(a*6.4,yb),(b*6.4,yb)],.55,'fer',.48,bord=0,ombre=0)
    o.tour(0,[(9,1.1),(13.6,1.1)],'opale',0,.80,grain=0);flamme(o,0,13.8,.95);o.tour(0,[(6.4,5.4),(7.2,7),(8.8,7)],'fer',.35,.46);o.tour(0,[(1.4,.3),(2.4,1.2),(3.4,.7),(4.6,2.2),(6.4,4.6)],'fer',.35,.50);return o
def applique():
    """lanterne sur console, vue de cote, contre un mur a gauche"""
    o=lisse(O(38,46));l=lanterne2(0);H,W=o.t.shape;h,w=l.t.shape;dx=20;dy=0
    o.rect(-18.6,16,-16.6,42,.42,'fer');[o.boule(-17.6,y,.9,'fer',.3,.6) for y in(18,40)]
    o.trait([(-16.8,38),(-8,40.6),(2,41.6),(6.4,41.4)],1.4,'fer',.50,bord=.5);o.trait([(-16.8,22),(-12,27),(-8,34),(-1,40)],1.2,'fer',.46,bord=.5);volute(o,-11.6,35.6,2.8,'fer',.54,1);volute(o,-5,37.4,1.8,'fer',.54,-1);volute(o,8,41.4,1.8,'fer',.54,-1)
    a=l.a.copy();y,x=np.nonzero(a);Y=y+(H-h)+0;X=x-w//2+int((6.2+19)*2);k=(Y>=0)&(Y<H)&(X>=0)&(X<W);o.t[Y[k],X[k]]=l.t[y[k],x[k]];o.m[Y[k],X[k]]=l.m[y[k],x[k]];o.a[Y[k],X[k]]=True;return o
def candelabre():
    o=lisse(O(40,50));o.tour(0,[(0,7.6),(1,7.8),(1.8,6.4),(3,3.4),(4.6,1.8),(6,2.6),(7.4,1.2),(11,1),(13,2.2),(14.6,2.6),(16,1.4),(18,1.1),(24,1),(25.4,2),(26.6,1.2)],'argent',.55,.44,grain=.01)
    for e in(-1,1):
        for X,yb,yh in((14.4,15.4,25),(8,18.4,28.4)):
            o.trait([(0,19),(e*X*.35,yb),(e*X*.75,yb+.6),(e*X,yb+4),(e*X,yh)],1.15,'argent',.52,bord=.5);volute(o,e*X*.45,yb+3.2,1.6,'argent',.56,-e);o.tour(e*X,[(yh-1,.8),(yh,1.5),(yh+.8,2.7),(yh+1.4,2.9)],'argent',.5,.52);o.tour(e*X,[(yh+1.2,1.15),(yh+9.6,1.05)],'faience',.12,.70,grain=0);o.trait([(e*X-.7,yh+9.4),(e*X-.9,yh+6.2)],.6,'faience',.9,bord=0,ombre=0);flamme(o,e*X,yh+9.8,.85)
    o.tour(0,[(26.6,1.2),(27.6,1.6),(28.6,3),(29.4,3.1)],'argent',.5,.52);o.tour(0,[(29.2,1.25),(39.6,1.1)],'faience',.12,.70,grain=0);o.trait([(.7,39.4),(.9,35)],.6,'faience',.6,bord=0,ombre=0);flamme(o,0,39.8,.95);return o
# ------------------------------------------------ papiers
def titre_(o,y,w,h=1.1,t=.24): x=-w/2;[(o.rect(a,y,a+b,y+h,t,'encre',bord=0,ombre=0,grain=0)) for a,b in zip(np.arange(x,x+w-.4,2.1),[1.5]*99)]
def p_avis():
    o,r=feuille_(24,34,21,.74);o.trait([(-10.4,1.6),(10.4,1.6),(10.4,32.4),(-10.4,32.4),(-10.4,1.6)],.5,'encre',.42,bord=0,ombre=0);o.trait([(-9.4,2.6),(9.4,2.6),(9.4,31.4),(-9.4,31.4),(-9.4,2.6)],.35,'encre',.56,bord=0,ombre=0);titre_(o,27.6,14.7,1.6);o.trait([(-4,25.8),(-1,25.8)],.5,'encre',.4,bord=0,ombre=0);o.trait([(1,25.8),(4,25.8)],.5,'encre',.4,bord=0,ombre=0);o.boule(0,25.8,.6,'encre',0,.3,bord=0,ombre=0);lignes(o,r,-7.8,8,23,9.6,1.7,.42);titre_(o,5,8.4,1);return o
def p_missive():
    o,r=feuille_(22,28,22,.80);lignes(o,r,-8.4,3,24.8,24,1.7,.38);lignes(o,r,-8.6,9,21.6,9,1.55,.38,1);o.trait([(-2,6.4),(-.6,7.8),(.2,5.4),(1.4,7.6),(2.6,5.8),(5.4,6.6),(8,5.8)],.45,'encre',.32,bord=0,ombre=0);o.t[np.abs(o.y-14)<.25]-=.08;o.t[np.abs(o.y-14.5)<.25]+=.05;o.boule(-6.4,4.8,2.3,'rouge',.25,.42);o.trait(pd.arc(-6.4,4.8,1.3,1.3,0,2*pi,14),.5,'rouge',.30,bord=0,ombre=0);return o
def p_horaire():
    o,r=feuille_(26,24,23,.72);titre_(o,20.4,12.6,1.2)
    for x in np.linspace(-10.6,10.6,6): o.trait([(x,2.4),(x,18.4)],.4,'encre',.46,bord=0,ombre=0)
    for y in np.linspace(2.4,18.4,7): o.trait([(-10.6,y),(10.6,y)],.4,'encre',.46,bord=0,ombre=0)
    for i in range(5):
        for j in range(6):
            if r.random()<.72: x=-10.6+i*4.24+.9;y=2.4+j*2.67+1.2;o.rect(x,y-.3,x+r.uniform(1.4,2.6),y+.3,.36 if j<5 else .24,'encre',bord=0,ombre=0,grain=0)
    return o
def p_journal():
    o,r=feuille_(26,36,24,.68);titre_(o,31.6,21,1.9,.20);o.trait([(-11,30.4),(11,30.4)],.5,'encre',.4,bord=0,ombre=0);o.trait([(-11,29.4),(11,29.4)],.35,'encre',.5,bord=0,ombre=0)
    o.rect(-3.4,18.6,11,28,.50,'parch',bord=0,ombre=0);g=np.sin(o.x*1.1+2*np.sin(o.y*.7))*.5+(o.y-18.6)/12;k=(o.x>-3.2)&(o.x<10.8)&(o.y>18.8)&(o.y<27.8);o.m[k]=pd.NOMS.index('encre');o.t[k]=(.36+.34*np.clip(g,0,1))[k];o.poly([(1,19),(3,23),(6,24.6),(8.6,22),(9.6,19)],.22,'encre',bord=0,ombre=0)
    for i,(a,b) in enumerate(((-11,-4.2),(-3.4,3.4),(4.2,11))): lignes(o,r,a,b+.8,27.6 if i==0 else 17.4,2,1.25,.46)
    return o
def p_plan():
    o,r=feuille_(34,24,25,.70);C_=lambda P,e=.75,t=.36:o.trait(P,max(.72,e+.2),'encre',t,bord=0,ombre=0)
    C_([(-13,5),(13,5)],.6);[C_([(x,5),(x,14)]) for x in(-12,-8,8,12)];C_([(-12,14),(-8,14)]);C_([(8,14),(12,14)]);C_([(-8,12),(8,12)]);C_([(-8,16),(0,20.4),(8,16),(-8,16)]);[C_([(x,5),(x,8.4)]+pd.arc(x+1.3,8.4,1.3,1.6,pi,0,10)+[(x+2.6,5)],.4,.42) for x in(-6.6,-1.3,4)];[C_(pd.arc(x,17.4,1.1,1.1,0,2*pi,14),.4,.42) for x in(0,)];C_([(-10,14),(-10,18.4)],.4);C_([(10,14),(10,18.4)],.4);C_([(-11.6,14),(-10,18.4),(-8.4,14)]);C_([(8.4,14),(10,18.4),(11.6,14)])
    C_([(-12,3),(12,3)],.35,.5);[C_([(x,2.4),(x,3.6)],.35,.5) for x in(-12,-4,4,12)];lignes(o,r,5,14,1.8,1.2,1.5,.44);o.t[np.abs(o.x)<.25]-=.07;o.t[np.abs(o.x-.5)<.25]+=.05;return o
def p_notes(): 
    L=[]
    for g,(w,h,t) in enumerate(((11,9,.80),(9,12,.72),(12,8,.76))): o,r=feuille_(w,h,30+g,t);lignes(o,r,-w/2+1.2,w/2-.8,h-2.6,1.4,1.5,.38,g==0);punaise(o,0,h-1.2);L.append(o)
    return L
def mural(*q):
    m=M()
    for o,x,y,z,g in q: m.quad(*tourne_(o,x,y,z,g)[:4],o,dbl=5)
    return m
def pointe(o,*P): [punaise(o,x,y) for x,y in P];return o
def seule(p,g=0,P=None): 
    o=p();pointe(o,*(P or [(0,o.h-1.4)]));return lambda:mural((o,0,1,.15,g))
def notes(): a,b,c=p_notes();return mural((a,-2.6,5.4,.15,3),(b,3,1.6,.2,-4),(c,-2,-.6,.28,-2))
def avec(pl,pt,h,dy=0):
    def f():
        m=croix(M(),pt(),a=40);p=pl();n=croix(M(),p,0,h/2-dy/2,0,a=52);m.f+=n.f;return m
    return f
def seul(p,a=42): return lambda:croix(M(),p(),a=a)
def plan1(p):
    def f(): o=p();m=M();w=o.w/4;m.quad((0,0,-w),(0,0,w),(0,o.h/2,w),(0,o.h/2,-w),o,dbl=5);return m
    return f
CAT3=[('Fougère, urne en fonte',avec(fougere,urne,24)),('Palmier, cache-pot en cuivre',avec(kentia,cuivre_,18)),('Caoutchouc, faïence',avec(ficus,faience,21)),('Lierre, terre cuite',avec(lierre,terre_cuite,20,36)),('Lavande, terre cuite',avec(lavande,terre_cuite,20)),('Plante carnivore, urne',avec(carnivore,urne,24)),
('Lampadaire à franges',seul(lampadaire)),('Lampe d\'étudiant',lambda:(lambda m,o:(m.quad((-10.5,0,0),(10.5,0,0),(10.5,o.h/2,0),(-10.5,o.h/2,0),o,dbl=5),place((m,0,0,0,22)))[1])((lambda m,o:(m.quad((0,0,-10.5),(0,0,10.5),(0,o.h/2,10.5),(0,o.h/2,-10.5),o,dbl=5),m)[1])(M(),etudiant(0)),etudiant())),('Lampe à pétrole',seul(petrole2)),('Lanterne',seul(lanterne2)),('Applique',plan1(applique)),('Candélabre',seul(candelabre,18)),
('Avis imprimé',seule(p_avis,-1)),('Lettre cachetée',seule(p_missive,2)),('Horaires',seule(p_horaire,-1,[(-11.6,22.6),(11.6,22.6)])),('Journal',seule(p_journal,1)),('Plan',seule(p_plan,-1,[(-15.6,22.4),(15.6,22.4)])),('Notes',notes)]
if __name__=='__main__':
    D='/home/claude/dessin/';W=400;J=Image.new('RGB',(W*6,W*3+900))
    for i,(n,f) in enumerate(CAT3):
        m=f();v=i>=12;I=rendu(m,W,W,zoom=1.0 if v else 1.08,tan_=5 if v else 16,lac=8 if v else 58 if n=='Applique' else 24);titre(I,f'{i+1}. {n}',17);J.paste(I,(i%6*W,i//6*W))
    F_=dict(zip([n for n,_ in CAT3],[f for _,f in CAT3]));P=lambda k:F_[k]()
    s=place((canape_('canape_sculpte'),0,0,-13,0),(charge('table_basse'),0,0,12,0),(tapis2(5,list(tb.COUL)[1]),0,0,12,0),(P('Fougère, urne en fonte'),-36,0,-13,0),(P('Lampadaire à franges'),33,0,-14,0),(P('Palmier, cache-pot en cuivre'),92,0,-12,0),(charge('commode'),62,0,-15,0),(P('Lampe à pétrole'),54,16,-15,0),(P('Lierre, terre cuite'),70,16,-14,0),(P('Lampe d\'étudiant'),-5,8.1,12,0),(charge('bureau_simple'),-72,0,-14,0),(P('Candélabre'),-80,16,-14,0),(P('Lavande, terre cuite'),-65,16,-14,0),(P('Avis imprimé'),-84,34,-23.7,0),(P('Plan'),-68,40,-23.7,0),(P('Notes'),-54,32,-23.7,0),(P('Lettre cachetée'),-100,32,-23.7,0),(P('Lanterne'),0,44,0,0),(P('Journal'),62,36,-23.7,0));paroi(s,-128,128,80,-24,'papier_ovale_bleu_or')
    I=rendu(s,W*6,900,lac=-3,tan_=9,zoom=3.55,fov=22);J.paste(titre(I,'En situation',22),(0,W*3));J.save(D+'decors-essai-3.png')
