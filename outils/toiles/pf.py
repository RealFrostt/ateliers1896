from ca import *
tex('platre',X.G['enduit']*hx('#d6cfbd'));tex('platre2',X.G['enduit']*hx('#c9c0ab'));tex('ciel',X.G['enduit']*hx('#2c3f5e'))
def calme(n,q):
    t=TX[n].astype(float);m=t.mean((0,1));l=(t.mean(-1)/m.mean()-1)*q;tex(n,m*(1+np.round(l*40)/40)[...,None])
tex('fer',X.G['enduit']*hx('#34373a'));tex('peint_r',X.G['enduit']*hx('#6a2f2c'));calme('peint_r',.4);calme('fer',.5);calme('platre',.22);calme('platre2',.22);calme('ciel',.45);tex('planche_c',T_('b_champ')*1.12)
def rel(k,M,cl=1.28,om=.60,o1=.46,o2=.74,ep=1):
    """souleve la zone M : arete claire en haut a gauche, sombre en bas a droite, ombre portee dehors"""
    P=np.pad(M,3,mode='edge');sh=lambda q,a,b:np.roll(np.roll(q,a,0),b,1);c=lambda q:q[3:-3,3:-3]
    hg=P&~(sh(P,ep,0)&sh(P,0,ep));bd=P&~(sh(P,-ep,0)&sh(P,0,-ep));k=np.where(c(bd),om,k);k=np.where(c(hg),cl,k)
    a=~P&(sh(P,1,0)|sh(P,0,1)|sh(P,1,1));b=~P&~a&(sh(P,2,0)|sh(P,0,2)|sh(P,2,2)|sh(P,2,1)|sh(P,1,2));h=~P&~a&~b&(sh(P,-1,0)|sh(P,0,-1));k=np.where(c(a),o1,k);k=np.where(c(b),o2,k);return np.where(c(h),k*.90,k)
def quatref(x,y,r): q=np.hypot(x,y)<r*.6; return q|(np.hypot(x-r*.55,y)<r*.5)|(np.hypot(x+r*.55,y)<r*.5)|(np.hypot(x,y-r*.55)<r*.5)|(np.hypot(x,y+r*.55)<r*.5)
def etoile(x,y,r,n=5,rot=pi/2):
    a=np.arctan2(-y,x)-rot;q=np.hypot(x,y);t=(a/(2*pi)*n+.5)%1-.5;c=np.cos(t*2*pi/n);return q*(c+np.abs(np.sin(t*2*pi/n))*1.6)<r
def plafond(st,w,h,mat=None,ox=0,oy=0):
    """w x h blocs vus de dessous. motif centre. renvoie image, masque des poutres (en relief reel), profondeur en pixels"""
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2+ox;y=yy+.5-H/2+oy;k=np.ones((H,W));p=np.zeros((H,W),int);R=np.zeros((H,W),bool);dp=0;tr=np.zeros((H,W),bool)
    m_=lambda v,P:(v+P/2)%P-P/2
    if st=='grands':
        P=96;u,v=m_(x,P),m_(y,P);du,dv=P/2-np.abs(u),P/2-np.abs(v);e=np.minimum(du,dv);R=e<8;tr=dv<du;p[~R]=1
        k=rel(k,e<11);k=rel(k,R);j=(e<4.2);k=np.where(np.abs(e-4.6)<.6,.55,k);k=np.where(np.abs(e-3.6)<.5,1.18,k);z=e>16;k=np.where(z,.96,k);k=rel(k,z&(e>=16));z2=e>20;k=np.where(z2,1.02,k);k=np.where(z2&(m_(x+4,8)>=3),.62,k);k=np.where((e>19)&(e<=20),.62,k)
        cu,cv=m_(x-P/2,P),m_(y-P/2,P);b=np.hypot(cu,cv)<7;k=np.where(b,1.,k);k=rel(k,b);b=np.hypot(cu,cv)<4.4;k=rel(k,b,1.4,.7,.5,.9);p[np.hypot(cu,cv)<4.4]=2;dp=5
    elif st=='petits':
        u,v=m_(x+(16 if w%2==0 else 0),32),m_(y+(16 if h%2==0 else 0),32);e=16-np.maximum(np.abs(u),np.abs(v));R=e<3.2;tr=np.abs(v)>np.abs(u);p[~R]=1;k=rel(k,e<6);k=rel(k,R);z=np.abs(u)+np.abs(v)<6.2;n=np.where(-v>np.abs(u),1.34,np.where(-u>=np.abs(v),1.14,np.where(v>np.abs(u),.64,.84)));k=np.where((np.abs(u)+np.abs(v)<7.6)&~z,.55,k);k=np.where(z,n,k);p[z]=2;dp=4
    elif st=='solives':
        v=m_(y,128);u=m_(x+16,32);R=(np.abs(v)<9);tr|=R;s=np.abs(u)<6.5;p[~s]=1;k=np.where(~s,1.10,k);k=np.where(~s&(np.abs(m_(x,32))<.6),.66,k);k=np.where(~s&(np.abs(m_(y+np.where(m_(x,32)>0,40,8),96))<.6),.70,k);k=rel(k,s,1.30,.62,.38,.62);k=np.where(s&(np.abs(np.abs(u)-4.5)<.5),.78,k);S2=s;p[R]=0;k=np.where(R,1.,k);k=rel(k,R,1.28,.6,.34,.55);k=np.where(R&(np.abs(np.abs(v)-6)<.5),.60,k);k=np.where(R&(np.abs(np.abs(v)-5)<.5),1.18,k);R=R|s;dp=6
    elif st=='voliges':
        u=m_(x,16);v=m_(y,96);s=np.abs(u)<2.2;p[~s]=1;k=np.where(~s,1.06,k);k=rel(k,s,1.26,.70,.52,.82);R=np.abs(v)<7;tr|=R;p[R]=0;k=np.where(R,1.,k);k=rel(k,R);k=np.where(R&(np.abs(np.abs(v)-3.5)<.5),.66,k);k=np.where(R&(np.abs(v)<3),1.1,k);q=R&(np.hypot(u,v)<2.3);k=rel(k,q,1.4,.7,.5,.85);p[q]=2;dp=4
    elif st=='losanges':
        a,b=m_(x+y,64),m_(x-y,64);s=(np.abs(a)<3.6)|(np.abs(b)<3.6);k=np.where(~s&(m_(x,8)>=3),.66,k);p[~s]=1;k=rel(k,s);k=np.where((np.abs(a)<.8)|((np.abs(b)<.8)),np.where(s,.72,k),k);R=s;c1=np.maximum(np.abs(a),np.abs(b))<7.6;k=np.where(c1,1.,k);k=rel(k,c1);q=quatref(m_(x,64) if 0 else np.where(c1,(a+b)/2,99),np.where(c1,(a-b)/2,99),4.6);k=rel(k,q,1.4,.7,.5,.8);p[q]=2;R=R|c1;dp=3
    elif st=='octogones':
        P=64;u,v=np.abs(m_(x,P)),np.abs(m_(y,P));e=np.minimum(np.minimum(32-u,32-v),(45.5-(u+v))/1.414);e2=((u+v)-45.5)/1.414;R=(np.minimum(np.where(e>0,e,99),np.where(e2>0,e2,99))<3.0);tr=v>u;p[~R]=1;k=rel(k,(e<6)&(e2<3)|R|(e2>0)&(e2<4.5));k=rel(k,R);z=(e>11);k=rel(k,z,1.2,.72,.62,.86);q=etoile(m_(x,P),m_(y,P),9,8);k=np.where(q,1.,k);k=rel(k,q,1.36,.72,.52,.82);p[q]=2;dp=4
    elif st=='platre':
        P=128;u,v=m_(x,P),m_(y,P);a,b=64-np.abs(u),64-np.abs(v);e=np.minimum(a,b)
        def cr(q,rr):                                                    # rectangle a coins rentrants
            return (a>q)&(b>q)&(np.hypot(a-q,b-q)>rr)
        for q,rr in((9,13),(12.2,13),(17,11)): k=rel(k,cr(q,rr)&~cr(q+2,rr),1.12,.80,.78,.93)
        r=np.hypot(u,v);an=np.arctan2(v,u);k=rel(k,(r<26)&(r>23.4),1.12,.80,.78,.93);f=r<9+9*np.abs(np.cos(an*4))**.7;f&=r>5;k=rel(k,f,1.13,.80,.78,.92);k=np.where(f&(np.abs(((an*4/pi+.5)%1)-.5)<.07)&(r>8),.88,k);k=rel(k,r<4.6,1.14,.78,.76,.92);c=np.hypot(a-9,b-9);q=quatref(m_(x-64,P) if 0 else a-9.5,b-9.5,6);k=rel(k,q,1.12,.80,.78,.93);p[cr(12.2,13)]=1;p[f|(r<4.6)|q]=2
    elif st=='ciel':
        rg=np.random.default_rng(12);u,v=x%256,y%256;p[:]=1;k*=1
        G_=[(i*32+16+rg.integers(-7,8),j*32+16+rg.integers(-7,8),rg.choice([2.2,3.2,3.2,4.6])) for i in range(8) for j in range(8)]
        for a,b,r in G_: q=etoile(m_(u-a,256),m_(v-b,256),r,5 if r>4 else 4,pi/2);p[q]=2;k[q]=1.25
        for a,b in rg.integers(0,256,(90,2)): q=(np.floor(u)==a)&(np.floor(v)==b);p[q]=2;k[q]=.85
        P=128;e=np.minimum(64-np.abs(m_(x,P)),64-np.abs(m_(y,P)));R=e<5;tr=(64-np.abs(m_(y,P)))<(64-np.abs(m_(x,P)));k=np.where(R,1.,k);p[R]=0;k=rel(k,R,1.28,.60,.5,.72);k=np.where(np.abs(e-1)<.6,.68,k);cu,cv=m_(x-64,P),m_(y-64,P);b=etoile(cu,cv,11,8);b2=np.hypot(cu,cv)<9;k=np.where(b2,1,k);p[b2]=0;k=rel(k,b2);k=rel(k,etoile(cu,cv,6.5,8),1.3,.8,.55,.8);p[etoile(cu,cv,6.5,8)]=2;R|=b2;dp=4
    elif st=='tudor':
        P=64;u,v=m_(x,P),m_(y,P);r1=np.abs(np.hypot(np.abs(u)-32,np.abs(v)-32)-24);r2=np.abs(np.hypot(u,v)-13);s=(r1<1.7)|(r2<1.7)|((np.abs(u)<1.5)&(np.abs(v)>13))|((np.abs(v)<1.5)&(np.abs(u)>13));k=rel(k,s,1.14,.78,.74,.92);q=quatref(u,v,7.5);k=rel(k,q,1.14,.78,.74,.92);q2=np.hypot(np.abs(u)-32,np.abs(v)-32)<6;k=rel(k,q2,1.14,.78,.74,.92);k=rel(k,np.hypot(np.abs(u)-32,np.abs(v)-32)<2.6,1.16,.76,.74,.92);p[q|q2]=2
    elif st=='peints':
        P=64;u,v=m_(x,P),m_(y,P);e=32-np.maximum(np.abs(u),np.abs(v));R=e<4.5;tr=np.abs(v)>np.abs(u);p[~R]=1;k=rel(k,e<7);p[(e<7)&~R]=0;k=rel(k,R);k=np.where(np.abs(e-9.5)<.7,1.15,k);p[np.abs(e-9.5)<.7]=2
        r_=np.hypot(u,v);an=np.arctan2(v,u);f=(r_<8+8*np.abs(np.cos(an*2))**1.5)&(r_>5);p[f]=2;k=np.where(f,np.where((v+u)<0,1.25,.92),k);k=np.where(f&(np.abs(((an*2/pi+.5)%1)-.5)<.05),.6,k);q=r_<4;p[q]=2;k=rel(k,q,1.4,.7,.5,.8)
        c=np.hypot(np.abs(u)-17,np.abs(v)-17);q=c<3;p[q]=2;k=np.where(q,np.where((np.abs(u)-17)*np.sign(u)+(np.abs(v)-17)*np.sign(v)<0,1.25,.85),k);dp=5
    elif st=='etoiles8':
        P=64;u,v=m_(x,P),m_(y,P);a_,b_=np.abs(u),np.abs(v);s1=np.maximum(a_,b_)-17;s2=(a_+b_)/1.414-17;q=np.minimum(s1,s2);cr=np.minimum(np.abs(a_-0),np.abs(b_));R=np.abs(q)<2.1;l=((np.abs(a_-b_)/1.414<2.1)&(q>0))|((np.minimum(a_,b_)<2.1)&(q>0));R|=l;p[:]=1;p[R]=0;k=np.where(q<0,1.08,k*.9);k=rel(k,R);z=etoile(u,v,8.5,8);k=rel(k,z,1.36,.72,.5,.8);p[z]=2;R=R;dp=3
    elif st=='hexagones':
        A_=32.;B_=55.426;y=y*.86603;d1=lambda X_,Y_:np.maximum(np.abs(X_),np.abs(X_)*.5+np.abs(Y_)*.866);u1,v1=m_(x,A_),m_(y,B_);u2,v2=m_(x+A_/2,A_),m_(y+B_/2,B_);e=16-np.minimum(d1(u1,v1),d1(u2,v2));R=e<2.6;p[~R]=1;k=rel(k,e<5.2);k=rel(k,R);k=rel(k,e>8,1.2,.72,.62,.86);g_=np.minimum(np.hypot(u1,v1),np.hypot(u2,v2))<3;p[g_]=2;k=rel(k,g_,1.4,.7,.5,.8);dp=3
    elif st=='chevrons':
        P=64;u=np.abs(m_(x,P));t=(v_:=(y+u))%9;p[:]=1;l=np.floor(v_/9);k=np.where(t<1,.55,np.where(t<2,1.16,1.+.05*((l*7)%5-2)));R=(np.abs(m_(x,P))<4.5)|(np.abs(m_(x-32,P))<4.5);p[R]=0;k=np.where(R,1.,k);k=rel(k,R);k=np.where(np.minimum(np.abs(m_(x,P)),np.abs(m_(x-32,P)))<.6,.7,k);dp=4
    elif st=='voutains':
        P=64;v=m_(y,P);R=np.abs(v)<4.5;t=(np.abs(v)-4.5)/27.5;p[~R]=1;k=np.interp(1-t,[0,.4,.75,1],[1.16,1.05,.82,.55]);k=np.round(k*12)/12;k=np.where(R,1.,k);k=rel(k,R,1.5,.6,.35,.55);k=np.where(R&(np.abs(np.abs(v)-2)<.5),.65,k);q=R&(np.hypot(m_(x,16),np.abs(v)-3.2)<1.2);k=np.where(q,1.45,k);tr=R;dp=6
    elif st=='compartiments':
        P=160;u,v=m_(x,P),m_(y,96);a,b=80-np.abs(u),48-np.abs(v);e=np.minimum(a,b)
        for q in(10,14,21): k=rel(k,(e>q)&(e<q+(2.2 if q!=14 else 1.2)),1.12,.80,.78,.93)
        t=(u/50)**2+(v/20)**2;k=rel(k,(t<1)&(t>.86),1.12,.80,.78,.93);an=np.arctan2(v*1.6,u);f=(np.hypot(u/1.5,v)<5.5+6*np.abs(np.cos(an*3))**.8);k=rel(k,f,1.13,.8,.78,.92);k=rel(k,np.hypot(u,v)<3.4,1.15,.78,.76,.9);p[(e>12)]=1;p[f]=2
    MM={'peints':('b_cadre','peint_r','or_p'),'voutains':('fer','brique_4','fer'),'compartiments':('platre','platre2','platre')};mat=mat or MM.get(st)
    mat=mat or (('platre','platre2','platre') if st in('platre','tudor') else ('b_cadre','ciel','or_p') if st=='ciel' else ('b_cadre','b_champ','b_cadre'))
    M=[T_(q) for q in mat];A=[q[yy%q.shape[0],xx%q.shape[1]] for q in M]
    if 'b_' in mat[0] or 'bois' in mat[0]: q=M[0];A[0]=np.where((tr&(p==0))[...,None],q[xx%q.shape[1],yy%q.shape[0]],A[0])
    im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None];return np.clip(im,0,255),R,dp
# ------------------------------------------------ corniches : bandes (y0,y1,saillie en px,motif), 1 bloc de haut
def bande(mo,n,h):
    """motif d'une bande, n px de long, h de haut"""
    yy,xx=np.mgrid[:h,:n];k=np.ones((h,n));p=np.zeros((h,n),int);u=xx+.5;y=yy+.5
    if mo=='denticules': q=(xx%8)<5;k=np.where(q,1.06,.40);k=np.where(q&(xx%8==0),1.28,k);k=np.where(q&(xx%8==4),.74,k);k=np.where(q&(yy==0),.7,k);k=np.where(q&(yy==h-1),.55,k)
    elif mo=='oves':
        a=(u%8)-4;q=(a/3.1)**2+((y-h*.38)/(h*.55))**2;k[:]=.52;k=np.where(q<1,np.where(a+ (y-h*.4)*.8<-1,1.34,np.where(a+(y-h*.4)*.8<1.6,1.08,.80)),k);k=np.where((np.abs(np.abs(a)-4)<.8),1.1,k);p[q<1]=2
    elif mo=='perles': q=np.hypot((u%4)-2,y-h/2)<1.8;k=np.where(q,np.where((xx%4<2)&(y<h/2),1.38,1.02),.48);p[q]=2
    elif mo=='feuilles':
        a=np.abs((u%16)-8);f=a<7.0*np.sqrt(np.clip(1-(y/h)**2.4,0,1));k[:]=.55;k=rel(k,f,1.20,.76,.46,.66);k=np.where(f&(a<.6),.72,k);k=np.where(f&(np.abs(a-4)<.6)&(y<h*.62),.80,k);p[f]=2
    elif mo=='arcs':
        a=np.abs((u%16)-8);o=(np.hypot(a+6,y-h*.62)<11.6)&(a<5.6)&(y>1);t=o&(y>h*.62)|(np.hypot(a-2.6,y-h*.55)<2.6)|(np.hypot(a,y-h*.32)<2.7);o=t;k=rel(np.where(o,.42,1.04),~o,1.24,.72,.32,.50);p[o]=1
    elif mo=='grecque':
        T=["################","#...............","#.############..","#.#..........#..","#.#.######...#..","#.#.#....#...#..","#.#.####.#...#..","#.#......#...#..","#.########...###"];Z=np.array([[c=='#' for c in r] for r in T]);q=Z[np.minimum(yy*len(T)//h,len(T)-1),xx%16];k[:]=.62;k=rel(k,q,1.26,1.0,.44,.62);p[q]=2;p[~q]=1
    elif mo=='rinceaux':
        s=u%32-16;c=y-h/2;w_=np.abs(c-2.6*np.sin(2*pi*(u%32)/32));D=w_
        for sg,cx in((1,-8),(-1,8)): r=np.hypot(s-cx,c+sg*.8*-1);D=np.minimum(D,np.abs(r-2.9))
        q=D<.95;k[:]=.52;p[:]=1;k=rel(k,q,1.36,.92,.40,.52);p[q]=2
    elif mo=='modillons':
        q=(xx%16)<7;k=np.where(q,1.,.50);k=np.where(q,np.interp(y,[0,h*.35,h*.7,h],[1.18,1.05,.86,.62]),k);k=np.where(q&(xx%16==0),1.3,k);k=np.where(q&(xx%16==6),.6,k);k=np.where(q&(xx%16==3),.72,k);k=np.where(~q&(yy<2),.38,k)
    elif mo=='cannelures': k=np.where(xx%4==0,.48,np.where(xx%4==1,.86,np.where(xx%4==2,1.24,1.04)))
    elif mo=='gorge': k[:]=np.interp(y,[0,h*.3,h*.6,h],[.62,.80,1.,1.20])[...]
    elif mo=='triglyphes':
        q=(xx%32)<13;c=(xx%32);k=np.where(q,np.where(np.isin(c,(1,5,9)),.50,np.where(np.isin(c,(2,6,10)),.80,np.where(np.isin(c,(0,4,8,12)),1.24,1.02))),.94);k=np.where(q&((yy<1)),1.2,k);k=np.where(((xx%32)==13),.55,k);d_=np.hypot((xx%32)+.5-22.5,y-h/2);z=(~q)&(d_<4.6);k=rel(k,z,1.28,.7,.5,.8);k=np.where(z&(np.abs(d_-2.4)<.6),.62,k);p[(~q)]=1;p[z]=2
    elif mo=='guirlandes':
        a=((u%32)-16)/14.;c=2+(h-7)*(1-a**2);d_=np.abs(y-c);z=(d_<2.6)&(np.abs(a)<1);k[:]=.98;p[:]=1;f=((xx+np.floor(c)*1)%4);k=rel(k,z,1.26,.72,.5,.78);k=np.where(z&(f==0),.68,k);k=np.where(z&(f==2)&(y<c),1.36,k);p[z]=2;q=np.hypot((u+16)%32-16,y-3)<3;k=rel(k,q,1.3,.7,.5,.8);p[q]=2;q2=(np.abs((u+16)%32-16)<1.6)&(y>5)&(y<h-1);k=rel(k,q2,1.2,.75,.55,.8);p[q2]=2
    elif mo=='etoiles':
        q=etoile((u%16)-8,y-h/2,5.8,4);p[:]=1;k[:]=.95;k=rel(k,q,1.3,.8,.5,.75);p[q]=2
    elif mo=='cordage':
        f=(xx+yy)%6;k=np.select([f<1,f<3,f<5],[.48,1.28,1.0],.74)*np.interp(y,[0,h/2,h],[.9,1.08,.8])
    if mo in('uni','gorge'): k[0]*=1.24 if mo=='uni' else 1;k[-1]*=.62
    return k,p
CO={'Simple':[(26,32,13,'uni'),(20,26,9,'uni'),(11,20,5,'gorge'),(8,11,3,'uni')],
 'Denticules':[(27,32,14,'uni'),(23,27,11,'uni'),(15,23,8,'denticules'),(12,15,5,'uni'),(8,12,3,'uni')],
 'Oves et perles':[(27,32,13,'uni'),(18,27,9,'oves'),(14,18,6,'perles'),(9,14,3,'uni')],
 'Modillons':[(27,32,17,'uni'),(24,27,15,'uni'),(13,24,11,'modillons'),(10,13,5,'uni'),(6,10,3,'uni')],
 'Feuilles':[(27,32,13,'uni'),(14,27,8,'feuilles'),(11,14,4,'perles'),(8,11,3,'uni')],
 'Frise à rinceaux':[(27,32,13,'uni'),(23,27,9,'uni'),(19,23,6,'perles'),(7,19,2.5,'rinceaux'),(3,7,4.5,'uni')],
 'Gothique':[(27,32,13,'uni'),(24,27,9,'uni'),(8,24,5,'arcs'),(4,8,7,'uni')],
 'Triglyphes':[(27,32,14,'uni'),(23,27,9,'uni'),(9,23,4,'triglyphes'),(5,9,6,'uni')],
 'Guirlandes':[(27,32,13,'uni'),(23,27,8,'perles'),(7,23,3.5,'guirlandes'),(3,7,5,'uni')],
 'Cannelée':[(27,32,13,'uni'),(23,27,9,'cordage'),(10,23,5,'cannelures'),(6,10,7,'uni')],
 'Étoiles':[(27,32,13,'uni'),(24,27,8,'uni'),(11,24,4,'etoiles'),(7,11,6,'cordage')],
 'Grecque':[(27,32,13,'uni'),(23,27,8,'uni'),(10,23,3,'grecque'),(6,10,5,'uni')]}
def corniche(g,nom,mat,W,D,y0,cotes='NOE'):
    """pose la corniche sur les murs d'une piece W x D ; angles rentrants coupes a l'onglet"""
    CR[0]+=1;c=CR[0]
    for i,(a,b,s,mo) in enumerate(CO[nom]):
        n=256;k,p=bande(mo,n,b-a);yy,xx=np.mgrid[:b-a,:n];M=[T_(q or mat[0]) for q in mat];q=M[0];A0=q[xx%q.shape[1],(yy+a)%q.shape[0]] if 'b_' in mat[0] or 'bois' in mat[0] else q[(yy+a)%q.shape[0],xx%q.shape[1]];A=[A0]+[m[(yy+a)%m.shape[0],xx%m.shape[1]] for m in M[1:]];im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None];nm=f'co{c}_{i}';tex(nm,im);tex(nm+'b',A0*.8);z=s/32;Y0,Y1=y0+a/32,y0+b/32;v=(b-a)/32
        F=lambda P,L0,L1:g.quad(*P,nm,[(L0,0),(L1,0),(L1,v),(L0,v)])
        F([(z,Y1,z),(W-z,Y1,z),(W-z,Y0,z),(z,Y0,z)],z,W-z);F([(z,Y1,D),(z,Y1,z),(z,Y0,z),(z,Y0,D)],-D,-z);F([(W-z,Y1,z),(W-z,Y1,D),(W-z,Y0,D),(W-z,Y0,z)],z,D)
        for y in(Y0,): g.quad((0,y,0),(W,y,0),(W,y,z),(0,y,z),nm+'b');g.quad((0,y,0),(0,y,D),(z,y,D),(z,y,0),nm+'b');g.quad((W,y,0),(W,y,D),(W-z,y,D),(W-z,y,0),nm+'b')
def salle_p(st,co,mat,mc,W=9,D=8,H=6,mur='papier',lam=True):
    g=G();g.quad((0,0,0),(W,0,0),(W,0,D+3),(0,0,D+3),'parquet',[(0,0),(W,0),(W,D+3),(0,D+3)])
    for c in range(W):
        for y in range(H):
            if lam and y<2: lamb(g,c,y,'bas' if y==0 else 'haut')
            else: g.box(c,y,-1,c+1,y+1,0,mur)
    for z in range(D+3):
        for y in range(H):
            for x,t in((-1,3),(W,1)):
                if lam and y<2:
                    with g.at(-0 if x<0 else W,0,0) if 0 else g.at(0,0,0): g.box(x,y,z,x+1,y+1,z+1,'b_champ')
                else: g.box(x,y,z,x+1,y+1,z+1,mur)
    im,R,dp=plafond(st,W,D+3 if (D+3)%2==W%2 or 1 else D,mat);CR[0]+=1;n=f'pf{CR[0]}';tex(n,im);tex(n+'s',im*0+im.reshape(-1,3).mean(0)*.55);h_,w_=R.shape
    def nappe(M,y,nm):
        for j in range(h_):
            i=0
            while i<w_:
                if M[j,i]:
                    e=i
                    while e<w_ and M[j,e]:e+=1
                    g.quad((i/32,y,j/32),(e/32,y,j/32),(e/32,y,(j+1)/32),(i/32,y,(j+1)/32),nm,[(i/32,j/32),(e/32,j/32),(e/32,(j+1)/32),(i/32,(j+1)/32)]);i=e
                else:i+=1
    nappe(np.ones_like(R),H,n)
    if dp:
        nappe(R,H-dp/32,n);r=R&(edt(R)<=1.6)
        for s in range(1,dp): nappe(r,H-s/32,n+'s')
    corniche(g,co,mc,W,D+3,H-1);return g
def grille(t,N,cols,s,w,h,out):
    LW=2*20+cols*(w*32*s)+(cols-1)*24;Rg=-(-len(N)//cols);I=Image.new('RGB',(LW,60+Rg*(h*32*s+62)),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,LW,48),fill=(29,28,27));d.text((14,10),t,font=ft(26),fill=(236,232,220))
    for i,(n,st) in enumerate(N):
        im,_,_=plafond(st,w,h);x=20+(i%cols)*(w*32*s+24);y=62+(i//cols)*(h*32*s+62);I.paste(Image.fromarray(im.astype('uint8')).resize((w*32*s,h*32*s),0),(x,y));d.text((x+w*16*s,y+h*32*s+8),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save(out)
def planche_co():
    LW=1480;ms={'Simple':('b_cadre','b_champ',None),'Denticules':('b_cadre','b_champ',None),'Oves et perles':('platre','platre2',None),'Modillons':('blonde','blonde2',None),'Feuilles':('platre','platre2',None),'Frise à rinceaux':('b_cadre','ebene','or_p'),'Gothique':('gris2','gris3',None),'Grecque':('platre','platre2','platre'),'Triglyphes':('blonde','blonde2',None),'Guirlandes':('platre','platre2',None),'Cannelée':('b_cadre','b_champ',None),'Étoiles':('b_cadre','ciel','or_p')}
    kw=dict(sI=0,amb=1.05,aod=.35,ss=2,ao=12);I=Image.new('RGB',(LW,60+6*330),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,LW,48),fill=(29,28,27));d.text((14,10),'CORNICHES, 1 bloc de haut',font=ft(26),fill=(236,232,220))
    for i,n in enumerate(CO):
        g=G();W=6;[g.box(x,0,-1,x+1,1.,0,'papier') for x in range(W)];[g.box(-1,0,z,0,1,z+1,'papier') for z in range(-1,4)];[g.box(W,0,z,W+1,1,z+1,'papier') for z in range(-1,4)];corniche(g,n,ms[n],W,4,0);g.box(-1,1,-1,W+1,1.2,4,'platre');g.rendu('q.png',(3.4,.25,2.7),(1.75,.60,0),30,710,320,**kw);q=Image.open('q.png').crop((0,12,710,284));x=20+(i%2)*730;y=62+(i//2)*330;I.paste(q,(x,y));d.text((x+355,y+278),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save('corniches.png')
if __name__=='__main__':
    grille('PLAFONDS EN BOIS, vus de dessous',[('1. Grands caissons','grands'),('2. Petits caissons','petits'),('3. Poutres et solives','solives'),('4. Planches','voliges'),('5. Losanges','losanges'),('6. Octogones','octogones'),('7. Étoiles à huit branches','etoiles8'),('8. Hexagones','hexagones'),('9. Chevrons','chevrons')],2,4,6,4,'plafonds-bois.png') if 0 else grille('PLAFONDS EN BOIS, vus de dessous',[('1. Grands caissons','grands'),('2. Petits caissons','petits'),('3. Poutres et solives','solives'),('4. Planches','voliges'),('5. Losanges','losanges'),('6. Octogones','octogones'),('7. Étoiles à huit branches','etoiles8'),('8. Hexagones','hexagones'),('9. Chevrons','chevrons'),('10. Caissons peints','peints')],2,4,6,4,'plafonds-bois.png')
    grille('PLAFONDS EN PLÂTRE ET AUTRES, vus de dessous',[('11. Plâtre à la française','platre'),('12. Plâtre Tudor','tudor'),('13. Plâtre à compartiments','compartiments'),('14. Ciel étoilé','ciel'),('15. Voûtains de brique et fer','voutains')],2,4,6,4,'plafonds-platre.png')
    planche_co()
