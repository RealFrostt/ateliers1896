from pf import *
def bois_l(al,ac,i,ton='brun'):
    """lame de bois : fil dans la longueur, ton propre a chaque lame"""
    t=T_('b_champ');m=t.mean((0,1));g=t[(np.floor(al).astype(int)+i*37)%256,(np.floor(ac).astype(int)+i*13)%256];g=m+(g-m)*.75
    b=T_('parquet').mean((0,1))*{'brun':1.,'clair':1.34,'fonce':.66,'miel':1.2}[ton];h=((i*2654435761)%4294967291)
    return g/m*b*(1+((h%7)-3)*.035)[...,None]*np.where(((h//7)%5)[...,None]==0,[1.03,.98,.95],1.)
def joint(k,i,cl=1.12,fo=.62):
    j=(i!=np.roll(i,1,0))|(i!=np.roll(i,1,1));c=~j&(np.roll(j,1,0)|np.roll(j,1,1));k=np.where(c,cl,k);return np.where(j,fo,k)
def dallage(n,graine,mn=1,mx=2,u=32):
    """pavage de rectangles irreguliers sur n x n cases, qui se repete"""
    R=np.random.default_rng(graine);G_=-np.ones((n,n),int);c=0
    for y in range(n):
        for x in range(n):
            if G_[y,x]>=0: continue
            w,h=R.choice([(2,1),(1,2),(2,2),(1,1),(3,2),(2,3)],p=[.24,.2,.24,.10,.12,.10])
            while True:
                q=[((y+j)%n,(x+i)%n) for j in range(h) for i in range(w)]
                if all(G_[a]<0 for a in q): break
                if w>1: w-=1
                elif h>1: h-=1
            for a in q: G_[a]=c
            c+=1
    return G_
def pierre(i,xx,yy,tx,amp=.045):
    t=T_(tx);h=((i*2654435761)%4294967291);g=t[(yy+(h%97))%t.shape[0],(xx+(h//97)%89)%t.shape[1]];return g*(1+((h%9)-4)*amp/2)[...,None]
for _n,_q in(('noir_veine',.22),('use_clair',.62),('use_brun',.62),('use_fonce',.5)): tex('s_'+_n,T_(_n));calme('s_'+_n,_q)
def ciment(st,x,y,P):
    """carreau de ciment de 32 px ; couleurs mates"""
    u,v=x%32-16,y%32-16;a,b=np.abs(u),np.abs(v);r=np.hypot(u,v);c=np.zeros(x.shape,int)
    if st=='fleur':
        q=np.hypot(a-16,b-16);c[(q<11.4)]=1;c[(q<9.4)]=0;c[q<7]=2;c[(q<3.2)]=3;an=np.arctan2(v,u);f=(r<5+6.4*np.abs(np.cos(2*an))**.9);c[f]=2;c[r<4.2]=1;c[r<2]=3
    elif st=='etoile':
        s=np.minimum(np.maximum(a,b)-7.6,(a+b)/1.414-7.6);c[s<1.6]=1;c[s<0]=2;c[r<4]=3;q=np.minimum(np.abs(np.maximum(a-16,b-16)),99);d=(16-a)+(16-b);c[d<9]=1;c[d<7]=3;c[d<3]=2
    else:
        q=np.abs(a+b-16);c[q<2.4]=1;c[(a+b<9)]=2;c[(a+b<5)]=3;c[(a+b)>25]=2
    return np.array(P,float)[c]
def sol(st,M,ox=0,oy=0):
    """M : cases de la piece (blocs). renvoie l'image"""
    H,W=M.shape[0]*32,M.shape[1]*32;yy,xx=np.mgrid[:H,:W];X_,Y_=xx+ox,yy+oy;k=np.ones((H,W))
    if st=='hongrie':
        C=32;                                                  # un chevron = un bloc : la bordure ne le coupe jamais de travers
        c=X_//C;u=X_%C;s=np.where(c%2==0,1,-1);w=np.where(s>0,u,C-1-u);v=Y_+w;i=((v//8)%16)*31+(c%2)*977+5000;im=bois_l(w*1.4+((v//8)%16)*19,(v%8),i);m_=im.mean((0,1));im=m_+(im-m_)*.72;k=joint(k,i,1.06,.74)
    elif st=='batons':
        l,n=8,4;i,j=X_//l,Y_//l;q=(i-j)%(2*n);ho=q<n;id_=np.where(ho,((i-q+400)%16)*911+((j+400)%16)*7,((i+400)%16)*577+((j-(2*n-1-q)+400)%16)*13+3);al=np.where(ho,X_-(i-q)*l,Y_-(j-(2*n-1-q))*l);ac=np.where(ho,Y_%l,X_%l);im=bois_l(al,ac,id_);k=joint(k,id_,1.10,.60)
    elif st=='versailles':
        P=64;u,v=X_%P,Y_%P;e=np.minimum(np.minimum(u,P-1-u),np.minimum(v,P-1-v));bd=e<6;hz=np.minimum(v,P-1-v)<np.minimum(u,P-1-u);a,b=(u+v)-63,(u-v);A,B_=(a+800)%30,(b+800)%30;s1=A<9;s2=B_<9;na,nb=(a+800)//30,(b+800)//30;ov=(na+nb)%2==0
        id_=np.where(bd,np.where(hz,1+(v<32)*1,3+(u<32)*1),np.where(s1&(~s2|ov),10+na*3,np.where(s2,40+nb*3,90+na*17+nb*31)));al=np.where(bd,np.where(hz,u,v),np.where(s1&(~s2|ov),b/1.4,np.where(s2,a/1.4,np.where((na+nb)%2==0,a/1.4,b/1.4))))+400;ac=np.where(bd,np.where(hz,v,u),np.where(s1&(~s2|ov),A/1.4,np.where(s2,B_/1.4,np.where((na+nb)%2==0,B_,A)/1.4)))+300
        id_=id_+((X_//P%2)*7+(Y_//P%2)*13)*101;im=bois_l(al,ac,id_);im=np.where((~bd&~s1&~s2)[...,None],im*.86,im);k=joint(k,id_,1.10,.58)
    elif st=='panneaux':
        P=48;c,r=X_//P,Y_//P;u,v=X_%P,Y_%P;e=np.minimum(np.minimum(u,P-1-u),np.minimum(v,P-1-v));bd=e<4;ho=(c+r)%2==0;id_=np.where(bd,1,np.where(ho,v//8,u//8)+3)+(c%2*7+r%2*13)*57;im=bois_l(np.where(ho,u,v)+200,np.where(ho,v,u)+100,id_);im=np.where(bd[...,None],bois_l(X_%96+200,Y_%96*1.+100,c*0+7,'fonce'),im);k=joint(k,np.where(bd,0,id_),1.10,.60)
    elif st=='planches':
        rg=np.random.default_rng(4);b=[0]
        while b[-1]<128: b.append(b[-1]+int(rg.choice([10,12,14,16])))
        b[-1]=128;c=np.searchsorted(b,X_%128,side='right')-1;o=(c*83)%192;s=(Y_+o)//128;id_=c*41+s%2*977+3;im=bois_l((Y_+o)%256,X_%128,id_);k=joint(k,id_,1.08,.52);n_=((Y_+o)%128);d=np.array(b)[c];m=np.array(b)[np.minimum(c+1,len(b)-1)]-d;q=((n_==3)|(n_==124))&(((X_%128-d)==3)|((X_%128-d)==m-4));k=np.where(q,.45,k)
    elif st in('ardoise','dalles','marbre'):
        G_=dallage(12 if st!='marbre' else 8,3 if st!='marbre' else 9);u=32 if st!='marbre' else 48;n=G_.shape[0];id_=G_[(Y_//u)%n,(X_//u)%n];gk=X.G['pierre_usee'] if st!='marbre' else None
        tex('ard',X.G['pierre_moulure']*hx('#76808a'));calme('ard',.9);tex('dal',X.G['pierre_moulure']*hx('#c0b08e'));calme('dal',.9)
        im=pierre(id_,X_,Y_,{'ardoise':'ard','dalles':'dal','marbre':'s_use_clair'}[st],{'ardoise':.05,'dalles':.05,'marbre':.022}[st])
        if st=='marbre': k=joint(k,id_,1.04,.80)
        else:
            j=(id_!=np.roll(id_,1,0))|(id_!=np.roll(id_,1,1));j2=j|np.roll(j,-1,0)&(id_!=np.roll(id_,-1,0))|np.roll(j,-1,1)&(id_!=np.roll(id_,-1,1));jc=np.array([168,160,142.]) if st=='ardoise' else np.array([124,112,90.]);im[j2]=jc*(1+.05*(((X_*7+Y_*3)%5)[j2]-2)/2)[:,None];a=~j2&(np.roll(j2,1,0)|np.roll(j2,1,1));k=np.where(a,1.13,k);a=~j2&(np.roll(j2,-1,0)|np.roll(j2,-1,1));k=np.where(a,.82,k)
    elif st=='damier':
        a,b=(X_+Y_)//32,(X_-Y_)//32;id_=a*31+b*17+900;q=((a+b)%2==0)[...,None];i2=a*13+b*7+300;im=np.where(q,pierre(i2,X_,Y_,'s_use_clair',.02),pierre(i2,X_,Y_,'s_use_brun',.02));k=joint(k,(a+500)*1000+b+500,1.03,.84)
    elif st=='epi':
        l,n=16,2;i,j=X_//l,Y_//l;q=(i-j)%(2*n);ho=q<n;id_=np.where(ho,(i-q+400)*911+(j+400)*7,(i+400)*577+(j-(2*n-1-q)+400)*13+3);tex('dal',X.G['pierre_moulure']*hx('#b3a486'));calme('dal',.9);im=pierre(id_,X_,Y_,'dal',.055);k=joint(k,id_,1.10,.66)
    elif st=='terre':
        c,r=X_//16,(Y_)//16;id_=(c%16)*31+(r%16)*77+9;tex('ter',X.G['pierre_moulure']*hx('#a8654a'));calme('ter',.9);im=pierre(id_,X_,Y_,'ter',.075);j=(X_%16==0)|(Y_%16==0);im[j]=np.array([132,112,92.]);a=~j&((X_%16==1)|(Y_%16==1));k=np.where(a,1.10,k);k=np.where(~j&((X_%16==15)|(Y_%16==15)),.84,k)
    else:
        PC={'ciment_fleur':('fleur',[(196,184,158),(92,104,110),(150,92,72),(62,58,58)]),'ciment_etoile':('etoile',[(190,180,156),(74,92,88),(148,132,96),(66,60,56)]),'ciment_losange':('losange',[(188,176,152),(120,70,60),(96,108,104),(176,150,104)])}[st];im=ciment(PC[0],X_,Y_,PC[1]);n=X.G['enduit'][Y_%256,X_%256];n=(n if n.ndim==2 else n.mean(-1));n=n/n.mean();h=(((X_//32)%8*31+(Y_//32)%8*17)*2654435761)%4294967291;im=im*(1+(n-1)*.35+((h%7)-3)*.012)[...,None];k=np.where((X_%32==0)|(Y_%32==0),.78,k)
    return im*k[...,None]
def bordure(im,M,st):
    """frise de 14 px qui suit le contour, avec un carre a chaque angle"""
    H,W=im.shape[:2];O=np.kron(M,np.ones((32,32),bool));P=np.pad(O,1);inf=np.zeros((H,W))
    def dist(ax):
        a=np.zeros((H,W));Q=O if ax==0 else O.T;R=np.full(Q.shape,999)
        for sens in(1,-1):
            q=Q[::sens];c=np.zeros(q.shape[1]);o=np.zeros(q.shape,int)
            for y in range(q.shape[0]): c=np.where(q[y],c+1,0);o[y]=c
            R=np.minimum(R,o[::sens])
        return (R if ax==0 else R.T)-1
    dy,dx=dist(0),dist(1);from scipy.ndimage import distance_transform_cdt as cdt
    d=cdt(P,'chessboard')[1:-1,1:-1]-1;yy,xx=np.mgrid[:H,:W];b=14;z=O&(d<b);coin=z&(((dx<b)&(dy<b))|((dx>=b)&(dy>=b)));s=np.where(dy<dx,xx,yy);k=np.ones((H,W));out=im.copy();u=(s%32)+.5
    if st=='bois':
        i=np.where(dy<dx,1,2);c=bois_l(s,d,i*0+3,'fonce');c2=bois_l(s,d,i*0+9,'brun');q=np.where(((d<4)|(d>=11))[...,None],c2,c);q=np.where(((d==4)|(d==10))[...,None],np.array([188,160,112.]),q);k=np.where((d==3)|(d==11)|(d==13),.62,k);k=np.where(d==0,.8,k);out[z]=(q*k[...,None])[z]
        e=coin&(d>=5)&(d<10);out[e]*=1.25
    else:
        A,Bc={'grecque':('s_use_fonce','s_use_clair'),'entrelacs':('s_noir_veine','s_use_clair'),'ciment':('ciment','x')}.get(st,('s_use_fonce','s_use_clair'))
        if st=='ciment': F=np.array([70,66,64.])*np.ones((H,W,3));C=np.array([190,178,152.])*np.ones((H,W,3))
        else: f,c=T_(A),T_(Bc);F=f[yy%f.shape[0],xx%f.shape[1]];C=c[yy%c.shape[0],xx%c.shape[1]]
        if st=='entrelacs': F=F*1.25
        t=d-6.5;w1=3.1*np.sin(2*pi*u/32);w2=-w1;m1,m2=np.abs(t-w1)<1.15,np.abs(t-w2)<1.15;ov=(u%32)<16;mot=m1|m2;mot|=(np.hypot((u%16)-8,t)<1.1)
        if st in('grecque','ciment'):
            T=["################","#...............","#.############..","#.#..........#..","#.#.######...#..","#.#.#....#...#..","#.#.####.#...#..","#.#......#...#..","#.########...###"];Z=np.array([[c=='#' for c in r] for r in T]);mot=Z[np.clip(d-2,0,8),(s%16)]&(d>=2)&(d<=10)
        fi=(d==0)|(d==12);q=np.where((mot|fi)[...,None],C*.94,F);cx=coin&(d>=1)&(d<12);out[z]=q[z]
        e=np.where((dx<b)&(dy<b),np.maximum(np.abs(dx-6.5),np.abs(dy-6.5)),99);e2=np.abs(dx-6.5)+np.abs(dy-6.5);cc=coin&(dx<b)&(dy<b)&(e<5.6);out[cc]=np.where((e2<4.6)[...,None],C*.94,F)[cc];cf=coin&(dx<b)&(dy<b)&(e>=5.6)&(e<6.6);out[cf]=(C*.94)[cf]
        inn=coin&~((dx<b)&(dy<b))&~fi;out[inn]=F[inn]
        out[z&(d==13)]*=.8
    return out,O
# ------------------------------- ciel
def sprite(Im,k,cx,cy,t,col,P):
    S={4:[(0,0,1.25)]+[(a*i,b*i,1.2-.10*i) for i in range(1,5) for a,b in((1,0),(-1,0),(0,1),(0,-1))]+[(a*i,b*i,1.0-.12*i) for i in(1,2) for a,b in((1,1),(-1,1),(1,-1),(-1,-1))],3:[(0,0,1.25)]+[(a*i,b*i,1.1-.12*i) for i in(1,2,3) for a,b in((1,0),(-1,0),(0,1),(0,-1))]+[(a,b,.82) for a,b in((1,1),(-1,1),(1,-1),(-1,-1))],2:[(0,0,1.15)]+[(a,b,.80) for a,b in((1,0),(-1,0),(0,1),(0,-1))],1:[(0,0,.95)]}[t]
    for a,b,v in S: Im[(cy+b)%P,(cx+a)%P]=np.array(col)*v
def ciel(st,w,h):
    P=256;y,x=np.mgrid[:P,:P];n=T_('ciel');m=n.mean((0,1));d=np.zeros((P,P))
    base=(m+(n-m)*.5)*np.array([.78,.86,.98]);Im=base.copy();OR=(206,164,92);PA=(150,170,186)
    if st=='chapelle':
        for j in range(16):
            for i in range(16): sprite(Im,1,i*16+8 if j%2==0 else i*16,j*16+8,(3 if (i+j)%2==0 else 2) if j%2==0 else (4 if i%2==0 else 1),OR,P)
    else:
        def lig(m,a=.45): Im[m]=Im[m]*(1-a)+np.array(PA)*a
        r=np.hypot(x-128+.5,y-128+.5)
        for R_ in(38,72,102): lig(np.abs(r-R_)<.6,.42)
        an=np.arctan2(y-127.5,x-127.5)
        for q in range(12): lig((np.abs(np.sin(an-q*pi/12)*r)<.55)&(r<102)&(r>38),.16)
        lig((np.abs(r-105.5)<2.2)&((np.floor(an/(2*pi)*120).astype(int)%2)==0),.38);lig(np.abs(np.hypot(x-110,y-140)-78)<.6,.30)
        rg=np.random.default_rng(21);C=[[(60,70,3),(74,58,2),(92,62,3),(104,48,2),(96,80,2),(92,62,0)],[(150,46,3),(166,58,2),(186,56,3),(196,74,2),(178,84,2),(166,58,0)],[(196,120,4),(210,136,2),(202,156,3),(184,164,2),(210,136,0)],[(150,196,3),(132,186,2),(116,200,3),(98,190,2),(84,204,2)],[(56,120,3),(48,138,2),(60,156,4),(76,150,2),(48,138,0)],[(120,112,2),(136,104,3),(146,124,2),(130,140,3),(116,130,2),(120,112,0)]]
        for c in C:
            for (a,b,_),(e,f,_2) in zip(c,c[1:]):
                q=int(max(abs(e-a),abs(f-b)))
                for t in range(q+1): X1,Y1=int(round(a+(e-a)*t/q)),int(round(b+(f-b)*t/q));Im[Y1,X1]=Im[Y1,X1]*.45+np.array(PA)*.55
        for c in C:
            for a,b,t in c:
                if t: sprite(Im,1,a,b,t,OR,P)
        for a,b in rg.integers(0,256,(70,2)): sprite(Im,1,int(a),int(b),1,np.array(OR)*.8,P)
        for a,b in((16,16),(240,16),(16,240),(240,240),(128,128)): sprite(Im,1,a,b,4,OR,P)
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];im=Im[yy%P,xx%P];nu=base[yy%P,xx%P];PP=P if st!='chapelle' else 128;u,v=(xx+PP//2)%PP-PP/2+.5,(yy+PP//2)%PP-PP/2+.5;e=np.minimum(np.abs(u),np.abs(v));R=e<6.5;k=np.ones((H,W));m0=T_('b_cadre');ho=np.abs(v)<np.abs(u);wd=np.where(ho[...,None],m0[xx%256,yy%256],m0[yy%256,xx%256]);k=rel(k,R,1.28,.60,.42,.66);k=np.where(R&(np.abs(e-3.5)<.6),.64,k);im=np.where(R[...,None],wd,im);z_=e<(11 if st!='chapelle' else 19);im[z_]=nu[z_];im[R]=wd[R];fl=(e>=9)&(e<10);im[fl]=np.array(OR)*.85;b=np.hypot(u,v)<10;im[b]=wd[b];k=np.where(b,1,k);k=rel(k,b);b=np.hypot(u,v)<6.4;im[b]=(T_('or_p')[yy%256,xx%256])[b];k=rel(k,b,1.3,.75,.5,.8);k=np.where(b&(np.hypot(u,v)<2.4),1.3,k)
    return np.clip(im*k[...,None],0,255)
def vue(st,bo,out,L=9,D=9):
    M=np.ones((D,L),bool);im,_=bordure(sol(st,M),M,bo) if bo else (sol(st,M),0);tex('sol_'+st,im);g=G();n='sol_'+st;g.quad((0,0,0),(L,0,0),(L,0,D),(0,0,D),n,[(0,0),(L,0),(L,D),(0,D)])
    for c in range(L):
        lamb(g,c,0,'bas');lamb(g,c,1,'haut');[g.box(c,y,-1,c+1,y+1,0,'papier') for y in(2,3)]
    for z in range(D): [g.box(x,0,z,x+1,4,z+1,'papier') for x in(-1,L)]
    g.rendu(out,(L/2,2.6,D+.6),(L/2,.55,2.6),66,1090,700,sI=0,amb=1.,aod=.35,ss=2,ao=12)
def planche_s(out):
    N=[('1. Point de Hongrie','hongrie','bois'),('2. Bâtons rompus','batons','bois'),('3. Parquet Versailles','versailles','bois'),('4. Parquet à panneaux','panneaux','bois'),('5. Grandes planches','planches',None),('6. Ardoise à joints clairs','ardoise',None),('7. Dalles de pierre','dalles',None),('8. Pierre en épi','epi','entrelacs'),('9. Marbre usé, grandes dalles','marbre','grecque'),('10. Damier de marbre usé','damier','entrelacs'),('11. Carreaux de ciment, fleur','ciment_fleur','ciment'),('12. Carreaux de ciment, étoile','ciment_etoile','ciment'),('13. Carreaux de ciment, losange','ciment_losange','ciment'),('14. Terre cuite','terre',None)]
    s=4;w,h=6,4;c=2;I=Image.new('RGB',(40+2*w*32*s+24,60+7*(h*32*s+62)),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,I.width,48),fill=(29,28,27));d.text((14,10),'SOLS : vus de dessus, 6 × 4 blocs, bordure automatique',font=ft(26),fill=(236,232,220));M=np.ones((h,w),bool)
    for i,(n,st,b) in enumerate(N):
        im=sol(st,M);im=bordure(im,M,b)[0] if b else im;x=20+(i%c)*(w*32*s+24);y=62+(i//c)*(h*32*s+62);I.paste(Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((w*32*s,h*32*s),0),(x,y));d.text((x+w*16*s,y+h*32*s+8),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save(out)
if __name__=='__main__':
    planche_s('sols-modeles.png')
    M=np.ones((9,12),bool);M[:4,8:]=False;M[5:7,3:5]=False;V=[('hongrie','bois'),('marbre','entrelacs')]
    I=Image.new('RGB',(2210,730*2+60+9*32*2+40),(204,201,192))
    for i,(a,b) in enumerate((('hongrie','bois'),('ardoise',None),('ciment_fleur','ciment'),('damier','grecque'))): vue(a,b,'s.png');I.paste(Image.open('s.png'),((i%2)*1120,(i//2)*720))
    d=ImageDraw.Draw(I);d.rectangle((0,1440,2210,1488),fill=(29,28,27));d.text((14,1450),'LA BORDURE SUIT LA PIÈCE : renfoncement et pilier compris',font=ft(26),fill=(236,232,220))
    for i,(a,b) in enumerate((('hongrie','bois'),('marbre','entrelacs'))):
        im,O=bordure(sol(a,M),M,b);P=Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((768,576),0);I.paste(P,(220+i*1000,1500),Image.fromarray((O*255).astype('uint8')).resize((768,576),0))
    I.save('sols-pieces.png')
    I=Image.new('RGB',(1600,60+2*(8*32*3+60)),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,1600,48),fill=(29,28,27));d.text((14,10),'PLAFONDS ÉTOILÉS, refaits (16 × 8 blocs)',font=ft(26),fill=(236,232,220))
    for i,(n,st) in enumerate((('Carte du ciel','carte'),('Étoiles en quinconce','chapelle'))): I.paste(Image.fromarray(ciel(st,16,8).astype('uint8')).resize((1536,768),0),(32,60+i*828));d.text((800,60+i*828+776),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save('plafonds-etoiles.png')
