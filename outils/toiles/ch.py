from v2 import *
import v2
W,H=160,96
yy,xx=np.mgrid[:H,:W];x=xx+.5;Y=H-yy-.5
def dessine(n=3):
    """n : blocs d'ouverture. renvoie ombre neutre + parties (0 bois, 1 fond, 2 sculpture)"""
    W=(n+2)*32;yy,xx=np.mgrid[:H,:W];x=xx+.5;Y=H-yy-.5;k=np.ones((H,W));p=np.zeros((H,W),int)
    def cadre(x0,x1,y0,y1,fond=True):
        z=(x>x0)&(x<x1)&(Y>y0)&(Y<y1);d=edt(z);dn=np.stack([x-x0,x1-x,Y-y0,y1-Y]);q=dn.argmin(0);cl=(q==1)|(q==2)
        nonlocal k
        k=np.where(z,np.where(d<=1,np.where(cl,1.28,.38),np.where(d<=2,np.where(cl,1.02,.52),.84)),k)
        o=(~z)&(edt(~z)<=1);k=np.where(o,np.where((Y>y1)|(x<x0),1.18,.70),k)
        if fond:p[z]=1
        return z&(d>2)
    def traits(L,z,r=1.25,part=2):
        nonlocal k
        D=np.full((H,W),99.);NX=np.zeros((H,W));NY=NX.copy()
        for P in L:
            for a,b in zip(P,P[1:]):
                a=np.array(a);ab=np.array(b)-a;t=np.clip(((x-a[0])*ab[0]+(Y-a[1])*ab[1])/(ab@ab+1e-9),0,1);dx=x-a[0]-t*ab[0];dy=Y-a[1]-t*ab[1];l=np.hypot(dx,dy);m=l<D;D=np.where(m,l,D);NX=np.where(m,dx,NX);NY=np.where(m,dy,NY)
        M=(D<r)&z;om=np.roll(np.roll(M,1,0),1,1)&z&~M;k=np.where(om,.42,k);l=(-NX*.6+NY*.8)/r;k=np.where(M,np.where(l>.25,1.55,np.where(l>-.25,1.25,.88)),k);p[M]=part
    def spir(cx,cy,r0,a0,tr,s=1): return [(cx+r0*(1-t/tr*.86)*cos(a0+s*2*pi*t),cy+r0*(1-t/tr*.86)*sin(a0+s*2*pi*t)) for t in np.linspace(0,tr,26)]
    # ---- pilastres
    for x0 in(0,W-32):
        u=x-x0;I=(u>0)&(u<32)
        k=np.where(I&(Y<12),1.0,k)
        for y,v in((11.5,1.3),(10.5,1.12),(9.5,.6),(1.5,.8),(.5,.55)): k=np.where(I&(np.abs(Y-y)<.5),v,k)
        s=I&(u>3)&(u<29)&(Y>12)&(Y<62);c=((u-4.5)%5).astype(int);fl=s&(u>4.5)&(u<27.5)&(Y>16)&(Y<58);k=np.where(fl,np.choose(np.clip(c,0,4),[.44,.66,.92,1.22,1.06]),k);
        rnd=fl&((Y>57)|(Y<17))&(c<3);k=np.where(rnd,np.where(Y>57,.38,1.2),k)
        k=np.where(I&(u>3)&(u<4),1.14,k);k=np.where(I&(u>28)&(u<29),.7,k)
        for y,v in((61.5,.5),(60.5,.8),(13.5,1.2),(12.5,.6)): k=np.where(s&(np.abs(Y-y)<.5),v,k)
        # console : trois joncs qui se recourbent
        t=I&(u>2)&(u<30)&(Y>62);k=np.where(t,.98,k)
        for y,v in((95.5,.62),(94.5,.85),(93.5,1.25),(92.5,.7),(63.5,1.25),(62.5,.7)): k=np.where(t&(np.abs(Y-y)<.5),v,k)
        j=I&(u>5)&(u<27)&(Y>66)&(Y<91);c=((u-5)/22*3)%1;bas=np.select([Y>86,Y>80,Y>74,Y>70],[1.22,1.10,.98,.84],.70);k=np.where(j,bas*np.select([c<.14,c<.38,c<.62,c<.86],[.46,1.22,1.08,.80],.46),k);p[j]=0
        r=np.abs(Y-68.5);R=I&(u>4)&(u<28)&(Y>65)&(Y<72);k=np.where(R,np.where(Y>71,1.36,np.where(Y>69,1.16,np.where(Y>67,.92,np.where(Y>66,.62,.36)))),k);p[R]=2
        k=np.where(I&(u>2)&(u<3),1.14,k);k=np.where(I&(u>29)&(u<30),.6,k)
    # ---- frise : un panneau par bloc
    F=(x>32)&(x<W-32)&(Y>64);k=np.where(F,1.,k)
    for y,v in((95.5,.5),(94.5,.8),(68.5,.62),(67.5,1.26),(66.5,1.08),(65.5,.8),(64.5,.5)): k=np.where(F&(np.abs(Y-y)<.5),v,k)
    for i in range(n):
        a=32+32*i;mi=(i==n//2 and n%2==1);z=cadre(a+2,a+30,71,93);cx,cy=a+16,82
        if mi:
            traits([spir(cx-9,cy+4.6,3.4,-.6,1.1,1),spir(cx+9,cy+4.6,3.4,pi+.6,1.1,-1),spir(cx-9,cy-4.6,3.4,.6,1.1,-1),spir(cx+9,cy-4.6,3.4,pi-.6,1.1,1)],z,1.0)
            r=np.hypot((x-cx)/6.4,(Y-cy)/8.2);l=(-(x-cx)/6.4*.6+(Y-cy)/8.2*.8);m=r<1.16;k=np.where(m,.4,k);p[m]=1;m=r<1;k=np.where(m,np.where(r>.74,np.where(l>.2,1.55,np.where(l>-.3,1.2,.8)),np.where(r>.6,.42,.9)),k);p[r<1]=2;p[r<.74]=1
            th=np.arctan2(Y-cy,(x-cx)*1.15);q=np.hypot((x-cx)*1.15,Y-cy);m=q<3.1+1.1*np.cos(6*th-pi);k=np.where(m,np.where((Y-cy)-(x-cx)*.7>0,1.5,1.05),k);p[m]=2;k=np.where(q<1.2,.6,k)
        else:
            L=[]
            for s in(1,-1):
                f=lambda P:[(cx+s*q,cy+w) for q,w in P]
                L+=[f(spir(6.6,-1.6,5.6,pi*.95,1.45,-1)),f(bez((1.0,-1.6),(1.0,-5),(1.6,-7),(0,-9),8)),f(bez((1.4,2.5),(3,6),(6,8.2),(12.2,7.6),10)),f([(12.2,7.6),(12.6,5.4),(11.2,5.0)])]
            traits(L,z,.95);m=(np.abs(x-cx)<2.6*np.sin(pi*np.clip((Y-cy+2)/10.5,0,1))**.8)&(Y>cy-2)&(Y<cy+8.5);k=np.where(m,np.where(x<cx,1.5,.98),k);p[m]=2
    return k,p
def compose(n,mat):
    k,p=dessine(n);h,w=k.shape;y,x_=np.mgrid[:h,:w];t=[T_(m or mat[0]) for m in mat];A=[q[y%q.shape[0],x_%q.shape[1]] for q in t];hz=((p==0)&((y>=84)|((x_>=32)&(x_<w-32))|(y<4)|((y>31)&(y<37))))[...,None];q=t[0];A[0]=np.where(hz,q[x_%q.shape[1],y%q.shape[0]],A[0])
    return np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None]
def face(g,nm,x0,y0,a,b,c,d,z):                                       # morceau d'image pose a la profondeur z, en pixels
    q=lambda i,j:(x0+i/32,y0+j/32,z/32);g.quad(q(a,d),q(b,d),q(b,c),q(a,c),nm,[(a/32,(96-d)/32),(b/32,(96-d)/32),(b/32,(96-c)/32),(a/32,(96-c)/32)])
CTR=[0]
def pave(g,x0,x1,y0,y1,z0,z1,m):                                      # boite en pixels
    g.box(x0/32,y0/32,z0/32,x1/32,y1/32,z1/32,m)
def cheminee(g,ox,n,mat,tab):
    im=compose(n,mat);CTR[0]+=1;nm=f'ch{CTR[0]}';tex(nm,im);W=(n+2)*32;m='m'+nm;tex(m,T_(mat[0]));tex(m+'t',T_(tab));tex(m+'o',T_(mat[0])*.55);tex('suie',np.asarray(X.T['brique_10'],float)*.42);tex('atre',X.G['pierre_unie']*hx('#6d675d'));X0=ox*32
    def b(a,b_,c,d,z,fr=True):
        for q in(((a,c),(a,d)),((b_,c),(b_,d))): (i,j0),(_,j1)=q;g.quad(((X0+i)/32,j0/32,0),((X0+i)/32,j1/32,0),((X0+i)/32,j1/32,z/32),((X0+i)/32,j0/32,z/32),m)
        g.quad(((X0+a)/32,d/32,0),((X0+b_)/32,d/32,0),((X0+b_)/32,d/32,z/32),((X0+a)/32,d/32,z/32),m);g.quad(((X0+a)/32,c/32,0),((X0+b_)/32,c/32,0),((X0+b_)/32,c/32,z/32),((X0+a)/32,c/32,z/32),m+'o');face(g,nm,ox,0,a,b_,c,d,z)
    for a in(0,W-32): b(a,a+32,0,12,10);b(a+3,a+29,12,62,7);b(a+2,a+30,62,96,11)
    pave(g,X0+26,X0+W-26,64,96,0,3.8,m);b(32,W-32,64,96,4)
    for(e,y0,y1,z) in((0,96,99,13),(2,99,103,17),(5,103,108,22)): pave(g,X0-e,X0+W+e,y0,y1,0,z,m+'t')
    l,r_=(X0+32)/32,(X0+W-32)/32                                      # foyer
    g.quad((l,0,-.9),(r_,0,-.9),(r_,2,-.9),(l,2,-.9),'suie');g.quad((l,0,-.9),(l,2,-.9),(l,2,.1),(l,0,.1),'suie');g.quad((r_,0,-.9),(r_,2,-.9),(r_,2,.1),(r_,0,.1),'suie');g.quad((l,2,-.9),(r_,2,-.9),(r_,2,.12),(l,2,.12),'suie')
    g.box(l,0,-.9,r_,.07,.12,'atre');g.box(X0/32+.0,0,.12,(X0+W)/32,.07,1,'atre')
def lamb(g,x,y,v):
    A=dict(south=(4,5,6,7),north=(0,1,2,3),down=(0,1,5,4),up=(3,2,6,7),west=(0,3,7,4),east=(1,2,6,5))
    for b in formes.lambris(v):
        x0,y0,z0,x1,y1,z1=[q/16 for q in b[:6]];z0-=1;z1-=1;q=[(x+a_,y+b_,c_) for a_,b_,c_ in((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))]
        for f in(b[7] or A): g.quad(*[q[i] for i in A[f]],MT[b[6]])
def scene(mat,tab,n=3):
    g=G();L=n+8;g.quad((-1,0,-1),(L,0,-1),(L,0,7),(-1,0,7),'parquet',[(-1,-1),(L,-1),(L,7),(-1,7)]);c0=3
    for c in range(-1,L):
        for y in range(5):
            if c0+1<=c<c0+1+n and y<2: continue
            if y<2: lamb(g,c,y,'bas' if y==0 else 'haut')
            else: g.box(c,y,-1,c+1,y+1,0,'papier')
    cheminee(g,c0,n,mat,tab);return g
if __name__=='__main__':
    B=('b_cadre','b_champ',None);kw=dict(sI=0,amb=1.,aod=.4,ss=2,ao=20)
    Image.fromarray(np.clip(compose(3,B),0,255).astype('uint8')).resize((1280,768),0).save('ch-plat.png')
    g=scene(B,'b_cadre_h');g.rendu('c1.png',(5.5,2.2,5.6),(5.5,1.95,0),58,1100,860,**kw);g.rendu('c2.png',(9.3,2.5,3.6),(5.2,1.75,0),60,1100,860,**kw)
    V=[(('blanc_veine','campan','dorure_patinee'),'blanc_veine',3),(('blonde','blonde2',None),'blonde',3),(('bois_noyer_dore_cadre','languedoc',None),'languedoc',5)]
    I=Image.new('RGB',(2210,860+20+560),(28,27,26));I.paste(Image.open('c1.png'),(0,0));I.paste(Image.open('c2.png'),(1110,0))
    for i,(m,t,n) in enumerate(V): scene(m,t,n).rendu('c3.png',(3+n/2+1,2.1,6.2 if n==3 else 7.6),(3+n/2+1,1.9,0),50,730,560,**kw);I.paste(Image.open('c3.png'),(i*740,880))
    I.save('cheminee.png')
