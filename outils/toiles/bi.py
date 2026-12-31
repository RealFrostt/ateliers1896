from ch import *
from tons import RT
c_=lambda *a:np.array(a,float)
LV={'cuir':[(104,56,42),(88,46,38),(122,74,50),(96,66,46),(76,44,36),(132,92,62),(98,50,42),(84,58,44)],
    'vert':[(62,76,56),(74,88,70),(96,82,56),(54,64,58),(88,60,44),(112,98,70),(48,62,66),(78,56,42)],
    'clair':[(178,156,120),(160,136,102),(190,172,138),(146,120,88),(134,100,72),(172,146,116),(120,84,62),(184,162,124)],
    'mele':[(104,56,42),(62,76,56),(150,126,92),(54,64,82),(122,74,50),(86,46,44),(88,66,46),(168,146,110)]}
def rayons(pal,wb=8,rangs=8,graine=7):
    """motif de livres : wb x rangs/2 blocs, se repete. alpha = livre present"""
    W=wb*32;H=rangs*16;R=np.random.default_rng(graine);im=np.zeros((H,W,3));A=np.zeros((H,W),bool);P=[c_(*q) for q in LV[pal]];lab=[c_(128,54,44),c_(172,146,100),c_(58,44,36),c_(180,162,126)]
    def dos(x,bas,l,h,c,nerfs,et,pen=0):
        for j in range(h):
            d=int(round(pen*(j/h)));y=bas-j;v=1.
            if j==h-1: v=.70
            elif j==h-2: v=1.12
            elif j==0: v=.62
            n=j in nerfs;u=(j+1) in nerfs
            for i in range(l):
                q=[1.16,.70] if l==2 else [1.08,1.0,.66] if l==3 else [1.0,1.12,.97,.64] if l==4 else [.98,1.13,1.05,.90,.62]
                f=v*q[i]*(1.13 if n else .88 if u else 1);X_=(x+i+d)%W;col=c
                if et and et[0]<=j<et[1] and 0<i<l-(1 if l>2 else 0): col=et[2]
                im[y,X_]=np.clip(col*f,0,255);A[y,X_]=True
    for r in range(rangs):
        bas=r*16+13;x=0                                                 # planche : 2 pixels sous les livres
        while x<W:
            t=R.random();reste=W-x
            if t<.10 and reste>9:                                      # pile couchee
                L=int(R.integers(8,11));L=min(L,reste);y=bas
                for _ in range(int(R.integers(2,4))):
                    e=int(R.integers(2,4));c=P[R.integers(len(P))]*R.uniform(.9,1.1);o=int(R.integers(0,2));l=L-int(R.integers(0,3))
                    for j in range(e): im[y-j,x+o:x+min(l+o,L)]=np.clip(c*(1.25 if j==e-1 else .7 if j==0 else 1),0,255);A[y-j,x+o:x+min(l+o,L)]=True
                    im[y-e+1:y+1,x+o+1]*=.72;im[y-e+1:y+1,min(x+l+o-2,W-1)]*=.72;y-=e
                x+=L+1
            elif t<.18 and reste>9:                                    # vide puis livre penche
                x+=int(R.integers(1,4));h=int(R.integers(10,12));dos(x,bas,3,h,P[R.integers(len(P))]*R.uniform(.9,1.1),(3,h-4),None,pen=4);x+=7
            else:                                                       # une serie
                l=int(R.choice([2,3,3,4,4,5]));h=int(R.integers(9,14));c=P[R.integers(len(P))]*R.uniform(.88,1.12);n=int(R.integers(2,7));nf=[(2,h-3),(3,6,h-3),(2,5,8),(h-4,),()][R.integers(5)] if l>2 else [(2,h-3),()][R.integers(2)];et=(h-6,h-4,lab[R.integers(4)]) if l>2 and R.random()<.55 else None
                for _ in range(n):
                    if W-x<l: x=W;break
                    dos(x,bas,l,h,c*R.uniform(.94,1.06),nf,et);x+=l
                if R.random()<.12:x+=1
    # deux lignes cachees dans la planche : dessus des livres (pages entre deux plats), puis leur cote. Lu par Lot2.livres
    for r in range(rangs):
        b=r*16+13;im[b+1:b+3]=0;A[b+1:b+3]=False
        for i in range(W):
            j=np.nonzero(A[r*16:b+1,i])[0]
            if not len(j): continue
            h=r*16+j[0];q=im[min(h+4,b),i];g=[im[min(h+4,b),(i+e)%W] for e in(-1,1)];tr=A[b,i]
            pages=all(np.abs(q/ (q.sum()+1)-z/(z.sum()+1)).sum()<.10 for z in g) and im[h+1,i].max()<235
            im[b+1,i]=c_(206,184,140)*(.92 if i%2 else 1.) if pages else np.clip(q*1.05,0,255);im[b+2,i]=np.clip(q*.9,0,255)
    A[np.arange(H)%16>13]=True
    y=np.arange(H)%16;im*=np.where(y==0,.5,np.where(y==1,.62,np.where(y==2,.78,np.where(y==3,.9,1))))[:,None,None]
    return im,A
def meuble(w,h,cases={}):
    """facade : k, parties (0 bois,1 fond,2 filet), plein = ce qui est au premier plan"""
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];x=xx+.5;Y=H-yy-.5;k=np.ones((H,W));p=np.zeros((H,W),int);pl=np.zeros((H,W),bool);n=max(1,round(w/3));bd=[round(i*w/n)*32 for i in range(n+1)];hz=np.zeros((H,W),bool)
    def pan(x0,x1,y0,y1):
        """le panneau des lambris : moulure creusee, table en relief"""
        nonlocal k
        z=(x>x0)&(x<x1)&(Y>y0)&(Y<y1);D=np.stack([y1-Y,x-x0,x1-x,Y-y0]);d=np.floor(D.min(0));q=D.argmin(0);c=lambda *t:RT[np.array(t)][q]
        for n_,t in((0,(7,6,4,3)),(1,(1,2,6,7)),(2,(1,2,4,5)),(3,(3,3,4,4)),(4,(4,4,4,4)),(5,(6,5,3,3))): k=np.where(z&(d==n_),c(*t),k)
        k=np.where(z&(d>5),1.,k);p[z&(d>2)]=1
    # bas : une porte par bloc
    b=Y<32;pl|=b;hz|=(Y<6)|((Y>27)&(Y<32));k=np.where(b,1.,k)
    for y,t in enumerate((1,3,4,4,2,7)): k=np.where(b&(np.floor(Y)==y),RT[t],k)
    for i in range(w):
        a=i*32;pan(a+4,a+28,8,26);k=np.where(b&(Y>6)&(Y<27)&(np.floor(x-a)==0),RT[2],k)
        o=b&(np.abs(x-a-(26.5 if i%2==0 else 5.5))<1)&(np.abs(Y-17.5)<1);k=np.where(o,np.where(Y>17.5,1.32,.86),k);p[o]=2          # un petit bouton
    # rayons
    for r in range((h-1)*2-1):
        y0=32+r*16;s=(Y>y0)&(Y<y0+2);pl|=s;hz|=s;k=np.where(s,np.where(Y>y0+1,RT[7],RT[3]),k)
    # montants canneles
    for i,X0 in enumerate(bd):
        a,b_=(X0,X0+7) if i==0 else (X0-7,X0) if i==n else (X0-4,X0+4);m=(x>a)&(x<b_)&(Y>=32);pl|=m;hz&=~m;k=np.where(m,1.,k);l=b_-a;u=x-a
        for q,v in((.5,RT[7]),(l-.5,RT[2]),(l-1.5,RT[4])): k=np.where(m&(np.abs(u-q)<.5),v,k)
        fl=m&(Y>39)&(Y<H-27)
        for q in((l/2-1,2),(l/2,4),(l/2+1,7)): k=np.where(fl&(np.floor(u)==np.floor(q[0])),RT[q[1]],k)
        for y,v in((32,3),(35,7),(36,2),(H-25,2),(H-24,7),(H-23,6)): k=np.where(m&(np.floor(Y)==y),RT[v],k)
    # bandeau, une accolade calme sous une moulure
    T=Y>H-10;pl|=T;hz|=T;k=np.where(T,1.,k)
    for a,b_ in zip(bd,bd[1:]):
        t=np.clip((x-a-4)/(b_-a-8),0,1);u=np.abs(t-.5)*2;bas=H-12.5-4.5*u**4;v_=(x>a+4)&(x<b_-4)&(Y>bas)&(Y<H-9);pl|=v_;hz|=v_;k=np.where(v_,np.where(Y<bas+1.1,RT[2],np.where(Y<bas+2.1,RT[6],1.)),k)
    for y,v in((H-10,2),(H-9,7),(H-8,6)): k=np.where(np.floor(Y)==y,RT[v],k)
    # cases speciales, un bloc chacune
    scr=np.zeros((H,W),bool)
    for (i,j),t in cases.items():
        a,y0=i*32,j*32;z=(x>a)&(x<a+32)&(Y>y0+0)&(Y<y0+32)&~((pl)&(hz==False)&(Y>=32))
        if t=='T':
            pl|=z;k=np.where(z,.9,k);hz|=z
            for c in(0,1):
                for r in(0,1,2):
                    X0,X1,Y0,Y1=a+1+c*15,a+16+c*15,y0+1+r*10.34,y0+11+r*10.34
                    if i*32 in bd: X0=max(X0,a+7+c*12.5);X1=a+7+12.5*(c+1)
                    if (i+1)*32 in bd: X0=a+c*12.5;X1=X0+12.5
                    q=(x>X0)&(x<X1)&(Y>Y0)&(Y<Y1);d=edt(q);k=np.where(q,np.where(d<=1,np.where((Y>Y1-1.5)|(x<X0+1.5),1.22,.42),np.where(Y>Y1-3,.98,1.04)),k);cx,cy=(X0+X1)/2,(Y0+Y1)/2
                    e=(np.abs(x-cx)<3)&(np.abs(Y-cy-.6)<2);k=np.where(e,1.,k);p[e]=3;e2=(np.abs(x-cx)<2)&(np.abs(Y-cy-.6)<1);p[e2]=4;k=np.where((np.abs(x-cx)<1.1)&(np.abs(Y-cy+2.7)<.7),1.0,k);p[(np.abs(x-cx)<1.1)&(np.abs(Y-cy+2.7)<.7)]=3
        else:
            u,v=x-a,Y-y0;zi=z&(v>3)&(v<30)&(u>2.5)&(u<29.5);bo=z&~zi;pl|=bo;pl&=~zi;hz|=bo;k=np.where(bo,np.where((v>31)|((v<=3)&(v>2)),1.22,np.where((v<1)|((v>=30)&(v<31)),.6,1.)),k)
            f1=(u+v-1.5)%13.5;f2=(u-v+1.5)%13.5;g=zi&((f1<2)|(f2<2));k=np.where(zi,1,k);pl|=g;k=np.where(g,np.where((f1<2),np.where(f1<1,.74,1.2),np.where(f2<1,1.2,.74)),k);scr|=zi
    return k,p,pl,hz,scr,bd
def rouleaux(W,H):
    """bouts de parchemins roules, sombres, empiles au fond du casier"""
    yy,xx=np.mgrid[:H,:W];X_=xx+.5;V=(H-yy-.5);im=np.zeros((H,W,3));im[:]=c_(30,20,16);A=np.zeros((H,W),bool)
    for j in range(H//32):
        for i in range(W//32):
            for q,(cx,cy) in enumerate(((7,7),(14.5,6.6),(22,7),(26.5,13.5),(10.8,13),(18.4,13),(6,19),(14.6,19.2),(22.6,20),(10,25))):
                d=np.hypot(X_-i*32-cx,V-j*32-cy);t=c_(158,138,104)*(.78+.07*((q*5+i+j)%4));m=d<3.6;im[m]=t;im[(d<3.6)&(d>=2.6)]=t*np.where((V-j*32>cy)[(d<3.6)&(d>=2.6)],1.12,.62)[:,None];im[(d<1.5)]=t*.42;A|=m
    return im,A
CB=[0]
def biblio(g,ox,w,h,mat,pal,cases={},oz=0,g_=7):
    CB[0]+=1;c=CB[0];W,H=w*32,h*32;k,p,pl,hz,scr,bd=meuble(w,h,cases);yy,xx=np.mgrid[:H,:W];Y=H-1-yy;t=[T_(m or mat[0]) for m in mat];A=[q[yy%q.shape[0],xx%q.shape[1]] for q in t];q=t[0];A[0]=np.where(hz[...,None],q[xx%q.shape[1],yy%q.shape[0]],A[0])
    im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]));im[p==3]=c_(150,112,58);im[p==4]=c_(214,196,152);im=im*k[...,None];tex(f'b{c}',im)
    L,LA=rayons(pal,graine=g_);yb=(-(Y-32)-1)%128;liv=L[yb,(xx+ox*32)%256];la=LA[yb,(xx+ox*32)%256]&(Y>=32)
    ro,ra=rouleaux(W,H);liv=np.where(scr[...,None],ro,liv);la=np.where(scr,ra,la);la&=~(Y>H-17)
    libre=(Y>=32)&(Y<H-10)
    dl=edt(~la,return_indices=True)[1];tex(f'l{c}',liv);tr=liv*.55;tex(f'd{c}',tr);m=f'm{c}';tex(m,T_(mat[0]));tex(m+'h',T_(mat[0]).transpose(1,0,2));tex(m+'o',T_(mat[1])*.30);tex(m+'s',T_(mat[0])*.72)
    zf,zl,zd=.80,.66,.24;x0,y0=ox,0
    masque(g,pl&(Y>=32),zf,f'b{c}',x0,y0);masque(g,(Y<32),.90,f'b{c}',x0,y0)
    for s in(1,2): masque(g,pl&(Y>=H-24),zf-s/32,m+'s',x0,y0)
    masque(g,la&libre,zl,f'l{c}',x0,y0)
    for s in(1,2,3): masque(g,la&libre,zl-s/32,f'd{c}',x0,y0)
    g.quad((ox,1,zd),(ox+w,1,zd),(ox+w,h,zd),(ox,h,zd),m+'o')
    for r in range((h-1)*2-1):
      y=1+r*.5;oc={i for (i,j) in cases if r==(j-1)*2+1};S_=[i for i in range(w+1) if i==w or i in oc];o0=0
      for i_ in S_:
        a0,a1=ox+o0,ox+i_;o0=i_+1
        if a1<=a0: continue
        g.quad((a0,y+2/32,zd),(a1,y+2/32,zd),(a1,y+2/32,zf),(a0,y+2/32,zf),m+'h');g.quad((a0,y,zd),(a1,y,zd),(a1,y,zf),(a0,y,zf),m+'s')
    for i,b in enumerate(bd):
        for e in((7,) if i==0 else (-7,) if i==len(bd)-1 else(-4,4)): X_=ox+(b+e)/32;g.quad((X_,1,zd),(X_,h,zd),(X_,h,zf),(X_,1,zf),m+'s')
    for X_,z in((ox,0),(ox+w,0)): g.quad((X_,0,0),(X_,h,0),(X_,h,zf),(X_,0,zf),m);g.quad((X_,0,zf),(X_,1,zf),(X_,1,.9),(X_,0,.9),m)
    pave(g,ox*32-1,(ox+w)*32+1,28,32,0,31,m+'h')                       # tablette du bas
    for e,a,b,z in((1,H-7,H-5,28),(2,H-5,H-2,31),(4,H-2,H+2,35)): pave(g,ox*32-e,(ox+w)*32+e,a,b,0,z,m+'h')
def piece(L,B_,haut=None,mur='papier'):
    g=G();hm=haut;g.quad((-1,0,-1),(L,0,-1),(L,0,8),(-1,0,8),'parquet',[(-1,-1),(L,-1),(L,8),(-1,8)])
    for c in range(-1,L):
        for y in range(hm):
            if y<1: lamb(g,c,y,'seul')
            else: g.box(c,y,-1,c+1,y+1,0,'papier')
    for b in B_: biblio(g,*b)
    return g
if __name__=='__main__':
    B=('b_cadre','b_champ',None);NO=('bois_noyer_dore_cadre','bois_noyer_dore_champ',None);kw=dict(sI=0,amb=1.,aod=.35,ss=2,ao=20)
    g=piece(9,[(1,6,6,B,'cuir',{(2,3):'T',(4,2):'X'})],7)
    g.rendu('b1.png',(4.,3.1,8.0),(4.,3.0,0),50,1100,960,**kw);g.rendu('b2.png',(7.6,2.6,3.5),(3.6,2.7,.5),62,1100,960,**kw)
    I=Image.new('RGB',(2210,1540),(28,27,26));I.paste(Image.open('b1.png'),(0,0));I.paste(Image.open('b2.png'),(1110,0))
    V=[(piece(7,[(1.0 and 1,4,4,NO,'vert',{(1,1):'X'},0,11)],5),3.,2.3,5.9),(piece(8,[(1,5,5,('menuiserie_bleue_cadre','menuiserie_bleue_champ','dorure_patinee'),'clair',{},0,5)],6),3.5,2.7,7.),(piece(6,[(1,3,7,B,'mele',{(1,2):'T',(1,4):'T'},0,3)],8),2.5,3.7,8.6)]
    for i,(g,cx,cy,z) in enumerate(V): g.rendu('b3.png',(cx,cy,z),(cx,cy-.1,0),50,730,560,**kw);I.paste(Image.open('b3.png'),(i*740,980))
    I.save('bibliotheque.png')
