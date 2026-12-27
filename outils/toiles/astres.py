from so import *
tex('ciel2',X.G['enduit']*hx('#2b3545'));calme('ciel2',.45);tex('bord2',X.G['enduit']*hx('#4a2724'));calme('bord2',.45)
def facette(ang,n,rot=0): return (((ang-rot)/(2*pi)*n)%1)
def soleil(u,v):
    r=np.hypot(u,v);a=np.arctan2(-v,u);M=np.zeros(u.shape,bool);k=np.ones(u.shape)
    t=facette(a,8,-pi/8)-.5;w=np.abs(t)*2*pi/8*r;L=(r>10.5)&(r<25)&(w<4.4*(1-(r-10.5)/14.5)**.9);M|=L;k=np.where(L,np.where(t>0,1.22,.74),k)        # rayons droits
    t=facette(a,8,0)-.5;o=1.5*np.sin((r-10)*.62);s=t*2*pi/8*r-o;L=(r>10.5)&(r<21.5)&(np.abs(s)<3.0*(1-(r-10.5)/11.5)**.7)&~M;M|=L;k=np.where(L,np.where(s>0,1.12,.80),k)   # flammes
    d=r<10.2;M|=d;k=np.where(d,1.,k);l=(-u*.6-v*.8);k=np.where(d&(r>8.6),np.where(l>0,1.34,.66),k);k=np.where(d&(r>7.4)&(r<=8.6),.52,k);k=np.where(d&(r<=7.4),np.where(l>3,1.24,np.where(l>-3,1.08,.86)),k)
    # visage grave, tres simple
    y=np.floor(v);x=np.floor(np.abs(u));f=((y==-2)&(x>=2)&(x<=4))|((x==0)&(y>=-1)&(y<=1))|((y==4)&(x<=2));k=np.where(f&d,.50,k);return M,k
def lune(u,v):
    r=np.hypot(u,v);M=(r<17)&(np.hypot(u-8.5,v+1)>13.6);l=-u*.7-v*.7;k=np.where(l>9,1.24,np.where(l>1,1.06,.82));d=edt(M);k=np.where(M&(d<=1),np.where(l>4,1.36,.64),k);k=np.where(M&(d>2.4)&(d<=3.4),.72,k)
    a=np.arctan2(-(v+1),u-8.5);q=np.hypot(u-8.5,v+1);t=facette(a,6,pi/2-pi/6)-.5;s=q*(np.cos(t*2*pi/6)+1.35*np.abs(np.sin(t*2*pi/6)))<7.6;M|=s;k=np.where(s,np.where(t>0,1.20,.76),k);return M,k
def etoile8(u,v):
    r=np.hypot(u,v);a=np.arctan2(-v,u);M=np.zeros(u.shape,bool);k=np.ones(u.shape)
    for R_,rot in((16.5,pi/8+pi/8),(24,0)):
        t=facette(a,4 if 1 else 8,rot-pi/4+(pi/4 if rot else 0))-.5;w=np.abs(t)*2*pi/4;z=r*(np.cos(w)+(3.0 if R_>20 else 2.5)*np.sin(w))<R_;M|=z;k=np.where(z,np.where(t>0,1.22,.72),k)
    c=r<4.6;k=np.where(c,np.where(-u-v>1,1.34,.86),k);k=np.where((r>=4.6)&(r<5.6)&M,.5,k);return M,k
def comete(u,v):
    a=pi/4;x,y=u*cos(a)-v*sin(a),u*sin(a)+v*cos(a);M=np.zeros(u.shape,bool);k=np.ones(u.shape)
    for o,l in((0,30),(-5,23),(5,23)):
        t=(x+13)/l;w=y-o*(t*1.1)-1.3*np.sin(x*.42+o);z=(t>0)&(t<1)&(np.abs(w)<2.6*(1-t)**.6+.3);M|=z;k=np.where(z,np.where(w<0,1.16,.76),k)
    p,q=u+9.5,v-9.5;r=np.hypot(p,q);an=np.arctan2(-q,p);t=facette(an,6,pi/2-pi/6)-.5;z=r*(np.cos(t*2*pi/6)+1.35*np.abs(np.sin(t*2*pi/6)))<12.5;M|=z;k=np.where(z,np.where(t>0,1.26,.72),k);return M,k
def astres(w,h,fonds=('ciel2','bord2'),motif='or_p',damier=True):
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];P=64;u,v=(xx%P)-31.5,(yy%P)-31.5;ci,cj=xx//P,yy//P;e=32-np.maximum(np.abs(u),np.abs(v));bois=T_('b_cadre');ho=np.abs(v)>np.abs(u);wd=np.where(ho[...,None],bois[xx%256,yy%256],bois[yy%256,xx%256])
    R=e<4.5;f0,f1=T_(fonds[0]),T_(fonds[1]);z=((ci+cj)%2==0)[...,None];im=np.where(z,f0[yy%f0.shape[0],xx%f0.shape[1]],f1[yy%f1.shape[0],xx%f1.shape[1]]);im=np.where((e<7.5)[...,None],wd,im);k=np.ones((H,W));k=rel(k,e<7.5,1.22,.62,.42,.66);k=rel(k,R,1.28,.60,.42,.66);k=np.where(np.abs(e-1)<.6,.70,k)
    n=np.where((ci+cj)%2==0,np.where(cj%2==0,0,2),np.where(cj%2==0,1,3));M=np.zeros((H,W),bool);q=np.ones((H,W))
    for i,F in enumerate((soleil,lune,etoile8,comete)): a,b=F(u,v);s=n==i;M|=a&s;q=np.where(a&s,b,q)
    M&=e>8.2;k=rel(k,M,1,1,.40,.62);k=np.where(M,q,k);o=T_(motif);im=np.where(M[...,None],o[yy%o.shape[0],xx%o.shape[1]],im)
    a,b=(xx+32)%P-31.5,(yy+32)%P-31.5;c=np.hypot(a,b)<5.6;im[c]=wd[c];k=np.where(c,1,k);k=rel(k,c);c=np.hypot(a,b)<2.8;im[c]=T_('or_p')[yy%256,xx%256][c];k=rel(k,c,1.3,.7,.5,.8)
    return np.clip(im*k[...,None],0,255)
# ------------------------------------------------ dallage a cabochons, d'apres la capture
def cabochons(w,h,clair='#a8977a',c1='#23262a',c2='#4a5356',P=32,t=9.5):
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];a,b=(xx%P)-P/2+.5,(yy%P)-P/2+.5;q=(P-(np.abs(a)+np.abs(b)))/1.0;ca=(P/2-np.abs(a))+(P/2-np.abs(b))<t
    i=np.where(ca,((xx+P//2)//P)%8*31+((yy+P//2)//P)%8*17+900,(xx//P)%8*13+(yy//P)%8*7+100)
    tex('cr',X.G['pierre_moulure']*hx(clair));tex('cn',X.G['pierre_moulure']*hx(c1));tex('cb',X.G['pierre_moulure']*hx(c2));im=pierre(i,xx,yy,'cr',.05)
    # taches et veines fines, un ton au-dessous
    n=X.G['enduit'];n=(n if n.ndim==2 else n.mean(-1));n=n/n.mean();n=n[(yy*1+(i*7)%97)%256,(xx+(i*13)%89)%256];im*=np.clip(1+(n-1)*.55,.80,1.08)[...,None]
    alt=((((xx+P//2)//P)+((yy+P//2)//P))%2==0);d=np.where(alt[...,None],pierre(i,xx,yy,'cn',.05),pierre(i,xx,yy,'cb',.05));im=np.where(ca[...,None],d,im)
    k=np.ones((H,W));L=(i!=np.roll(i,1,0))|(i!=np.roll(i,1,1));k=np.where(~L&(np.roll(L,1,0)|np.roll(L,1,1)),1.10,k);im[L]=np.array([66,58,48.]);k=np.where(L,1,k);return np.clip(im*k[...,None],0,255)
def bande_noire(im,w,h):
    H,W=im.shape[:2];yy,xx=np.mgrid[:H,:W];d=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));o=im.copy();n=T_('cn');c=T_('cr');z=d<13;o[z]=n[yy%n.shape[0],xx%n.shape[1]][z];z=(d>=3)&(d<10);o[z]=c[yy%c.shape[0],xx%c.shape[1]][z]*.94;L=(d==2)|(d==10)|(d==13);o[L]*=.6;return o
def salle_(sol_,pl,out,L=10,D=10,Hh=5):
    g=G();tex('SS'+out,sol_);tex('PP'+out,pl)
    g.quad((0,0,0),(L,0,0),(L,0,D),(0,0,D),'SS'+out,[(0,0),(L,0),(L,D),(0,D)]);g.quad((0,Hh,0),(L,Hh,0),(L,Hh,D),(0,Hh,D),'PP'+out,[(0,0),(L,0),(L,D),(0,D)])
    for c in range(L):
        lamb(g,c,0,'bas');lamb(g,c,1,'haut');[g.box(c,y,-1,c+1,y+1,0,'papier') for y in range(2,Hh)]
    for z in range(D):
        for x in(-1,L): g.box(x,0,z,x+1,2,z+1,'b_champ');g.box(x,2,z,x+1,Hh,z+1,'papier')
    import co2;co2.cor(g,'2. Denticules',('b_cadre','b_champ',None),[(0,D),(0,0),(L,0),(L,D)],Hh-1);g.rendu(out+'.png',(L/2,2.5,D-.3),(L/2,2.45,0),76,1100,860,sI=0,amb=1.12,aod=.4,ss=2,ao=14)
if __name__=='__main__':
    s0=bande_noire(cabochons(10,10),10,10);salle_(s0,astres(10,10),'z1');salle_(bande_noire(cabochons(10,10,'#9c8a6e','#2a2322','#54302b',48,14),10,10),astres(10,10,('b_champ','b_champ'),'b_cadre'),'z2')
    I=Image.new('RGB',(2210,880+60+1034+70),(204,201,192));I.paste(Image.open('z1.png'),(0,0));I.paste(Image.open('z2.png'),(1110,0));d=ImageDraw.Draw(I);d.rectangle((0,880,2210,928),fill=(29,28,27));d.text((14,890),'LES MÊMES, À PLAT',font=ft(26),fill=(236,232,220))
    for i,(n,im) in enumerate((('Astres, fonds bleu et bordeaux éteints',astres(8,8)),('Dallage à cabochons',cabochons(8,8)))): I.paste(Image.fromarray(im.astype('uint8')).resize((1024,1024),0),(40+i*1100,940));d.text((552+i*1100,1974),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save('recentrage.png')
