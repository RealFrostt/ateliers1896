from ri import *
import ch
OP=('or_p','or_p','or_p')
_o=T_('dorure_patinee')*np.array([.90,.84,.76]);_m=_o.mean((0,1));tex('or_p',_m+(_o-_m)*.42);tex('noir',X.G['enduit']*hx('#2b2725'));tex('argent',X.G['enduit']*hx('#9d9f9b'));tex('ebene',T_('b_cadre')*.45)
NV=np.array([.40,.54,.68,.82,.95,1.08,1.24,1.42])
def forme_c(t,W,H,m=0):
    yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2;y=H/2-yy-.5
    if t=='ovale': return (x/(W/2-m))**2+(y/(H/2-m))**2<1
    if t=='cintre':
        r=W/2-m;c=H/2-m-r*.62;return (np.abs(x)<r)&(y>-H/2+m)&((y<c)|((x/r)**2+((y-c)/(r*.62))**2<1))
    return (np.abs(x)<W/2-m)&(np.abs(y)<H/2-m)
def abscisse(t,W,H):
    """longueur le long du cadre, symetrique autour du milieu de chaque cote"""
    yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2;y=H/2-yy-.5
    if t=='ovale': return np.arctan2(x/W,np.abs(y)/H*np.where(y>=0,1,1))*(W+H)/4
    dx,dy=W/2-np.abs(x),H/2-np.abs(y);return np.where(dx<dy,y,x)
EP_=dict(simple=8,perles=12,laurier=12,torsade=8,rinceaux=16)
def cadre(t,w,h,style,mat=OP,cont=None,m=0,graine=0):
    e_=EP_[style];W,H=int(w*32)+2*e_,int(h*32)+2*e_;yy,xx=np.mgrid[:H,:W];O=forme_c(t,W,H,m);d=np.where(O,edt(np.pad(O,1))[1:-1,1:-1],0)-.5;s=abscisse(t,W,H);p=np.zeros((H,W),int);z=np.zeros((H,W))
    b=lambda a,c:np.sin(pi*np.clip((d-a)/(c-a),0,1))                   # boudin
    if style=='simple': L=8;z+=1.4*b(-1,3)+1.9*b(3,7.6);p[d>=6]=2;fil=6.2
    elif style=='perles':
        L=12;z+=1.8*b(-1,3.6);q=np.hypot(((s+400)%4)-2,(d-5.4));z+=np.where((d>3.4)&(d<7.4),1.5*np.sqrt(np.clip(1-(q/2.0)**2,0,1)),0);z+=1.7*b(7.4,11.6);p[(d>3.4)&(d<7.4)]=1
    elif style=='laurier':
        L=12;z+=1.0*b(-1,2);u=np.abs(d-5.6);f=((s*np.sign(s+.01)+400)-u*.9)%6;z+=np.where(u<3.9,2.0*np.sqrt(np.clip(1-(u/4.1)**2,0,1))+.8*np.sin(pi*np.clip(f/5,0,1)),0)-np.where((u<3.9)&(f>=5),1.0,0);z+=1.3*b(9.4,12);p[u<3.9]=1
    elif style=='torsade':
        L=8;u=np.abs(d-3);f=(s+d*1.3+400)%5;z+=np.where(u<3.2,1.9*np.sqrt(np.clip(1-(u/3.3)**2,0,1))*(.55+.6*np.sin(pi*f/5)),0);z+=1.4*b(6.2,8);p[u<3.2]=1
    else:                                                               # rinceaux ajoures sur fond sombre
        L=16;z+=1.3*b(-1,2.2);t_=d-7.4;P=32.;q=(s+P/4+600)%P-P/2;c1=np.abs(t_-3.0*np.sin(2*pi*(s+600+P/4)/P-pi/2))
        bd_=np.zeros((H,W))+99
        for sg,cx in((1,-P/4),(-1,P/4)):
            dx,dy=q-cx,t_+sg*1.0;r=np.hypot(dx,dy);bd_=np.minimum(bd_,np.abs(r-3.0)+.12)
        o=(d>2.6)&(d<12.4);c1=np.minimum(c1,bd_);z+=np.where(o,1.6*np.clip(1.25-c1*.75,0,1),0);p[o&(c1<1.05)]=1;p[o&(c1>=1.05)]=3;z+=1.5*b(12.4,15.6)
    F=O&(d<L);kx=None;gx=np.gradient(z,axis=1);gy=-np.gradient(z,axis=0);l=1.0+.40*(gx*.62*1-gy*.80)*-1*-1
    l=1.0+.42*(gx*.60-gy*.82);l=np.where(p==3,.42,l);l*=np.where((d<1),.62,1);iy=np.gradient(d,axis=0);l=np.where(F&(d>=L-1),np.where(iy>.3,.55,np.where(iy<-.3,1.25,.8)),l)
    if style=='perles':
        z_=(d>3)&(d<8);u=(s+400)%4;v_=d-5.5;hv=np.where(iy>.3,-v_,v_) ;l=np.where(z_,.50,l);bo=z_&(np.hypot(u-2,v_)<1.75);l=np.where(bo,1.02,l);l=np.where(bo&(u<2)&(v_*np.where(iy<-.3,-1,1)<.6),1.38,l)
    if style=='laurier':
        u_=np.abs(d-5.6);f=((np.abs(s)+400)-u_*.9)%8;z_=u_<4;l=np.where(z_,np.select([f<1,f<2.8,f<5.2,f<6.8],[.46,1.30,1.08,.86],.66)*np.where(u_<.6,.72,1)*np.where(u_>3,.82,1),l)
    if style=='torsade':
        f=(s+d*1.35+400)%8;u_=np.abs(d-3);z_=u_<3.1;l=np.where(z_,np.select([f<1,f<2.4,f<4.8,f<6.6],[.46,.86,1.30,1.08],.74)*np.where(u_>2.2,.80,1),l)
    k=NV[np.abs(l[...,None]-NV).argmin(-1)]
    if t!='ovale' and style!='torsade':                                 # onglets
        on=F&(np.abs((W/2-np.abs(xx+.5-W/2))-(H/2-np.abs(H/2-yy-.5)))<.6)&(d>.5);k=np.where(on&((t=='droit')|(yy>H/2)),k*.72,k)
    M=[T_(q) for q in mat];A=[q[yy%q.shape[0],xx%q.shape[1]] for q in M];im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None]
    I=O&(d>=L-.5);v=contenu(cont,W,H,I,graine) if cont else np.zeros((H,W,3));di=edt(I)
    om=I&((np.roll(~I,2,0)&(di<=2.2)));v[om]*=.62;v[I&(di<=1.1)&~om]*=.80
    return np.clip(im,0,255),F,np.clip(v,0,255),I
def pal_(v,P): i=np.clip(np.round(v*(len(P)-1)).astype(int),0,len(P)-1);return np.array(P,float)[i]
def contenu(c,W,H,I,g=0):
    yy,xx=np.mgrid[:H,:W];R=np.random.default_rng(g+5);y=yy/H;br=X.G['enduit'];br=(br if br.ndim==2 else br.mean(-1));n=br[yy%256,(xx*1+g*40)%256];n=(n-br.mean())/br.std()
    if c=='miroir':
        a=(xx-yy*.55+W)%(max(W,40)*1.05);r=(a/max(W,40));v=.62-.30*y+.16*((r>.30)&(r<.46))+.08*((r>.50)&(r<.54))+.018*n
        d=edt(I);v-=np.clip(1-d/9,0,1)*(.15+.05*n);v=np.where((d>4)&(d<=5),v+.14,v);return pal_(np.clip(v,0,1),[(70,76,76),(88,96,96),(106,116,116),(124,136,136),(142,154,153),(160,171,168),(180,189,184),(202,208,200)])
    if c in('paysage','lac'):
        P=[(196,164,112),(186,150,104),(168,136,100),(146,124,100),(122,112,100),(100,100,98)] if c=='paysage' else [(206,192,156),(188,180,152),(164,166,150),(140,150,144),(116,134,136),(96,116,124)]
        im=pal_(np.clip(1-y*1.7+.05*n+.05*np.sin(xx/9+yy/3),0,1),P);x=xx/32.;h0=.50
        nu=(np.sin(xx/11.+g)+np.sin(xx/5.3+2)*.4+n*.35>.75)&(np.abs(y-.20-.03*np.sin(xx/7))<.05);im[nu]=np.array(P[0])*1.08
        def crete(b,a,f,ph,col,cl):
            r=b-a*(np.abs(np.sin(xx/32*f+ph))+.35*np.abs(np.sin(xx/32*f*2.7+ph*2))+.10*np.sin(xx*.9)*.5);m=y>r;im[m]=np.array(col,float);e=m&(y<r+.05)&(np.gradient(r,axis=1)<0);im[e]=np.array(cl,float)
        crete(.50,.20,1.1,g+.4,(112,112,106),(150,138,114));crete(.58,.13,1.7,g+2,(84,92,78),(112,112,84))
        w_=(y>.60);im[w_]=pal_(np.clip(.25+(y-.6)*1.6+.05*n,0,1),P)[w_]*.86;rf=w_&((yy%4)==0)&(np.sin(xx/6.+yy)>.2);im[rf]*=1.13
        ri=y>.80+.05*np.sin(xx/13.+g)+.02*np.sin(xx/3.);im[ri]=(62,58,40);im[ri&((xx*7+yy*3)%5==0)]=(86,80,50)
        for q in range(max(2,W//26)):                                  # arbres
            cx=(.12+.10*R.random() if q%2 else .84+.08*R.random())*W if q<2 else R.random()*W;b_=H*(.86 if q<2 else .66);ht=H*(.42 if q<2 else .10)
            tr=(np.abs(xx-cx)<max(.6,ht*.02))&(yy<b_)&(yy>b_-ht*.5);im[tr]=(48,38,28)
            for j in range(9): a,b1,r=cx+R.normal()*ht*.17,b_-ht*(.45+R.random()*.5),ht*(.11+.07*R.random());dd=np.hypot((xx-a),(yy-b1)*1.25)+n*.5;m=dd<r;im[m]=np.where(((xx-a)+(yy-b1)<-r*.3)[m][:,None],np.array([92.,92,52]),np.array([56.,62,40]))
        return im*(1.0+.02*n[...,None])
    if c=='papillon':
        im=np.array([206.,192,160])*(1+.03*np.round(n)[...,None]);C=[((176,98,48),(92,52,36),(214,168,88)),((84,112,140),(44,52,70),(170,190,196)),((150,140,84),(84,72,46),(206,190,130)),((120,58,66),(60,36,44),(196,150,120))]
        a_=np.where(I.any(0))[0];b_=np.where(I.any(1))[0];X0,Y0,W1,H1=a_[0],b_[0],len(a_),len(b_);nx,ny=max(1,round(W1/24)),max(1,round(H1/24));e=min(W1/nx,H1/ny)/24*(.92 if W1>26 else 1.)
        for i in range(nx):
            for j in range(ny):
                cx,cy=X0+(i+.5)*W1/nx,Y0+(j+.5)*H1/ny+1;a,b,c_1=C[(i*2+j*3+g)%4];x=np.abs(xx+.5-cx)/e;y_=(yy+.5-cy)/e
                hh=(((x-5.2)*.86-(y_+3.4)*-.5)/5.4)**2+(((x-5.2)*.5*-1+(y_+3.4)*-.86*-1*1)/3.3)**2;hh=(((x-5)*.82-(y_+3.2)*.57)/5.6)**2+(((x-5)*.57+(y_+3.2)*.82)/3.4)**2;ba=((x-3.6)/3.3)**2+((y_-3.4)/3.7)**2
                for q in(ba,hh): im[q<1]=a;im[(q<1)&(q>.66)]=b;im[(q<.16)]=c_1
                im[(np.abs(x)<.9)&(np.abs(y_)<5)]=(52,40,32);an=(np.abs(x-(-y_-4.5)*.55)<.6)&(y_<-4.5)&(y_>-9);im[an]=(70,54,42)
        return im
    q=T_(c);return q[yy%q.shape[0],xx%q.shape[1]].copy()               # n'importe quel bloc
def coquille(W,mat):
    """couronnement : une coquille et deux volutes"""
    H=22;yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2;y=H-yy-.5;M=T_(mat[1])[yy%256,xx%256];z=np.zeros((H,W));r=np.hypot(x,y*1.0);a=np.arctan2(y,x);R_=15+1.3*np.abs(np.sin(a*4.5));A=(r<R_)&(y>0)
    k=np.where(A,np.array([1.35,1.1,.88,.55])[np.clip((((a/pi*9)%1)*4).astype(int),0,3)],1.);k=np.where(A&(r>R_-1.6),np.where(y>x*-.4,1.3,.75),k);k=np.where(A&(r<5),np.where(y-x*.7>1.5,1.3,.75),k);k=np.where(A&(np.abs(r-5.4)<.7),.45,k)
    for s in(1,-1):
        X_=x*s
        for cx,cy,rr in((18.5,4.6,5.2),(26.5,.6,3.4)):
            q=np.hypot(X_-cx,y-cy);m=(q<rr)&~A;sp=(q+np.arctan2(y-cy,X_-cx)/(2*pi)*2.6)%2.6;A2=m;k=np.where(m,np.where(sp<.9,.55,np.where((y-cy)-(x-s*cx)*.6>0,1.34,.98)),k);A|=m
        pass
    return np.clip(M*k[...,None],0,255),A
def poser(g,x,y,*a,z=.02,passe=False,fronton=False,**kw):
    im,F,v,I=cadre(*a,**kw);e_=EP_[a[3]]/32;x-=e_;y-=e_;vide=not((len(a)>5 and a[5]) or kw.get('cont'));CR[0]+=1;n=f'k{CR[0]}';tex(n,im);tex(n+'v',v);tex(n+'s',im*0+T_(a[4] [0] if len(a)>4 else 'or_p').reshape(-1,3).mean(0)*.5);H,W=F.shape
    dl,(iy,ix)=edt(~I,return_indices=True);tex(n+'v',v[iy,ix]);masque(g,F,z+3/32,n,x,y)
    for s in(0,1,2): masque(g,F&((edt(np.pad(F,1))[1:-1,1:-1]<=2.1)),z+s/32,n+'s',x,y)
    if not vide: masque(g,dl<=4,z,n+'v',x,y)
    if fronton:
        q,A=coquille(W,a[4] if len(a)>4 else OP);tex(n+'c',q);masque(g,A,z+4/32,n+'c',x,y+H/32-9/32)
        for s in(1,2): masque(g,A,z+(4-s)/32,n+'s',x,y+H/32-9/32)
def mur_cadres(L=17,hm=8):
    g=G();B=('b_cadre','b_champ',None);Bn=('b_cadre','b_cadre','or_p');EB=('ebene','or_p','or_p')
    g.quad((-1,0,-1),(L,0,-1),(L,0,9),(-1,0,9),'parquet',[(-1,-1),(L,-1),(L,9),(-1,9)])
    for c in range(-1,L):
        for y in range(hm):
            if y<1: lamb(g,c,y,'seul')
            else: g.box(c,y,-1,c+1,y+1,0,'papier')
    poser(g,1,2,'droit',1,1,'simple',Bn);poser(g,1,4,'droit',1,2,'torsade',Bn);poser(g,3,2,'droit',2,4,'laurier',OP);poser(g,6,4,'droit',5,2,'rinceaux',('b_cadre','or_p','or_p'));poser(g,6,2,'ovale',2,1,'perles',OP);poser(g,9,2,'ovale',2,1,'torsade',Bn);poser(g,12,2,'cintre',2,4,'perles',OP);poser(g,15,2,'ovale',1,3,'laurier',EB)
    return g
def planche_v():
    Bn=('b_cadre','b_cadre','or_p');EB=('ebene','ebene','or_p');LW=2210;out=[]
    for t,s,l in(('CADRES VIDES : la taille est celle de l’ouverture, en blocs entiers',3,[('1 × 1',('droit',1,1,'simple',Bn)),('2 × 1',('droit',2,1,'perles',OP)),('3 × 5',('droit',3,5,'laurier',OP)),('8 × 3',('droit',8,3,'rinceaux',('b_cadre','or_p','or_p'))),('1 × 4',('droit',1,4,'torsade',EB))]),
      ('LES FORMES COURBES AUSSI',3,[('ovale 1 × 1',('ovale',1,1,'perles',OP)),('ovale 2 × 3',('ovale',2,3,'laurier',Bn)),('ovale 6 × 3',('ovale',6,3,'torsade',OP)),('cintré 2 × 5',('cintre',2,5,'perles',OP)),('cintré 5 × 4',('cintre',5,4,'laurier',('noir','or_p','or_p')))]),
      ('MIROIRS : un remplissage à part, à la même taille',3,[('1 × 2',('droit',1,2,'simple',Bn,'miroir')),('ovale 2 × 3',('ovale',2,3,'perles',OP,'miroir')),('7 × 4',('droit',7,4,'perles',('blanc_veine','or_p','or_p'),'miroir')),('cintré 3 × 5',('cintre',3,5,'torsade',('argent',)*3,'miroir'))])):
        Q=[]
        for n,a in l: im,F,v,I=cadre(*a);Q.append((n,np.where(F[...,None],im,v),(F|I) if len(a)>5 else F))
        hm=max(q[2].shape[0] for q in Q)*s;I0=Image.new('RGB',(LW,hm+100),(204,201,192));d=ImageDraw.Draw(I0);d.rectangle((0,0,LW,44),fill=(29,28,27));d.text((14,9),t,font=ft(24),fill=(236,232,220));gp=(LW-sum(q[2].shape[1]*s for q in Q))/(len(Q)+1);x=gp
        for n,im,A in Q:
            h_,w_=A.shape;P=Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((w_*s,h_*s),0);I0.paste(P,(int(x),56+(hm-h_*s)//2),Image.fromarray((A*255).astype('uint8')).resize((w_*s,h_*s),0));d.text((x+w_*s/2,64+hm),n,font=ft(22),fill=(30,28,26),anchor='ma');x+=w_*s+gp
        out.append(I0)
    return out
if __name__=='__main__':
    kw=dict(sI=0,amb=1.,aod=.35,ss=2,ao=16);g=mur_cadres();g.rendu('k1.png',(8,3.9,9.8),(8,3.9,0),50,2210,1000,**kw);P=planche_v()
    I=Image.new('RGB',(2210,1000+sum(p.height for p in P)));I.paste(Image.open('k1.png'),(0,0));y=1000
    for p in P: I.paste(p,(0,y));y+=p.height
    I.save('cadres.png')
