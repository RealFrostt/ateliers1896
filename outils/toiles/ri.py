from bi import *
import v3
#        tissu, galon, doublure
TI={'Gris bleu':(c_(118,130,128),c_(158,184,170),c_(58,68,70)),'Bordeaux':(c_(122,40,44),c_(184,152,100),c_(62,26,30)),'Vert':(c_(58,92,74),c_(176,162,118),c_(32,50,44)),
    'Nuit':(c_(52,66,104),c_(150,160,176),c_(30,36,58)),'Creme':(c_(196,184,154),c_(150,120,80),c_(118,104,82)),'Prune':(c_(96,56,86),c_(180,152,160),c_(50,30,48))}
NIV=np.array([.46,.60,.74,.88,1.0,1.13,1.26])
def pli(f):
    """profil d'un pli : flanc clair, crete, flanc sombre, creux net ; paliers francs"""
    f=f%1;v=np.interp(f,[0,.08,.24,.42,.60,.78,.92,1],[.45,.84,1.18,1.24,1.02,.80,.58,.45]);return NIV[np.abs(v[...,None]-NIV).argmin(-1)]
def irr(s,n,gr=0):                                                     # plis de largeurs inegales
    return s*n+.30*np.sin(s*n*1.7+gr)+.16*np.sin(s*n*3.1+1+gr)
def trame(a,b,m):
    """tissage discret, en pixels du tissu"""
    if m=='chevrons': q=(b+np.abs((a%12)-6)*1.0)%8;return np.where(q<1,.90,1.)*np.where((a%12)<.8,.93,1)
    if m=='damas':
        u=np.abs((a%16)-8);v=(b+(np.floor(a/16)%2)*12)%24-12;d=np.abs(v)/11+u/6.2;return np.where(d<.42,1.10,np.where(d<.62,.93,np.where((d>.92)&(d<1.12),1.09,1.)))
    if m=='rayures': return np.where((a%8)<2.4,.86,1.)
    return np.ones_like(a)
def frange(im,al,cols,ybas,W,H,gal,hau=6,k=None):
    """galon + franges qui pendent. ybas : bord du tissu par colonne, en hauteur"""
    for x in cols:
        y0=ybas[x]
        if y0<0: continue
        kk=1. if k is None else k[x]
        for j in range(-3,hau):
            y=int(H-1-(y0-j))
            if not 0<=y<H: continue
            if j<0: v={-3:.86,-2:1.16 if x%4<2 else .94,-1:.70}[j];im[y,x]=gal*v*kk;al[y,x]=True
            elif x%3!=2 and j<hau-(1 if x%6 in(0,1) else 0): im[y,x]=gal*(1.02 if x%3==0 else .72)*(1-.05*j)*kk;al[y,x]=True
            else: al[y,x]=False
def doublure(W,H,x0,x1,col,ph=0):
    yy,xx=np.mgrid[:H,:W];s=(xx-x0)/8.5;k=pli(irr(s,1,ph))*.92;return np.clip(col*(k*trame(xx*1.,(H-yy)*1.,'damas'))[...,None],0,255),(xx>=x0)&(xx<x1)
def portiere(w,h,pal,motif='chevrons',ty=.46,sag=.13,n=6):
    W,H=w*32,h*32;ti,ga,do=TI[pal];im=np.zeros((H,W,3));al=np.zeros((H,W),bool);c=W/2+.5;ey=H*ty;lw=min(W*.17,26);base=int(H*0+7)
    S=np.linspace(0,1,int(c*3.2));T=np.linspace(0,1,int(H*2.2));tw=max(7,W*.062)
    kf=pli(irr(S,n));L=(H-ey)*1.15
    for i,s in enumerate(S):                                          # drape du haut
        p0=np.array([s*c,H]);p3=np.array([2+s*tw,ey]);p1=p0+np.array([-s*s*c*.13,-(H-ey)*(.42-.10*s)]);p2=p3+np.array([s*c*.72,-H*sag*s*1.5+(1-s)*20])
        P=(1-T)[:,None]**3*p0+3*((1-T)**2*T)[:,None]*p1+3*((1-T)*T**2)[:,None]*p2+(T**3)[:,None]*p3;X_=np.clip(P[:,0].astype(int),0,W-1);Y_=(H-1-np.floor(P[:,1])).astype(int);ok=(Y_>=0)&(Y_<H)
        gal=s>1-2.6/c/1.0;kk=kf[i]*np.interp(T,[0,.07,.75,1],[.72,1,1,.74])
        if s>1-2.5/c: col=ga[None]*(np.where((T*L).astype(int)%4<2,1.03,.88) if s<1-1.0/c else np.full(len(T),.72))[:,None]*np.interp(T,[0,.8,1],[.95,1.0,.8])[:,None]
        else: col=ti[None]*(kk*trame(np.full(len(T),s*c*1.25),T*L,motif))[:,None]
        im[Y_[ok],X_[ok]]=col[ok];al[Y_[ok],X_[ok]]=True
    # tombant sous l'embrasse
    yy,xx=np.mgrid[:H,:W];Y=H-yy-.5;t=np.clip((ey-Y)/(ey),0,1);la=tw+2+(lw-tw)*np.sin(np.clip(t*1.5,0,1)*pi/2);s=(xx+.5-1)/la;z=(Y<ey)&(s>0)&(s<1);k=pli(irr(np.clip(s,0,1),4.4,2.))*np.interp(t,[0,.06,.2],[.66,.84,1.]);v=np.clip(ti*(k*trame(s*24,Y,motif))[...,None],0,255);im[z]=v[z];al|=z
    e=z&(s>1-1.4/la);im[e]=(ga*np.where((Y.astype(int)%4<2),1.1,.88)[...,None])[e]
    sb=irr((np.arange(W)+.5)/la[H-3 if 0 else -1],4.4,2.);yb=(base+np.round(1.6*np.sin(sb*2*pi))).astype(int);cols=[x for x in range(1,int(la[-1].max())+1)]
    for x in cols: al[H-yb[x]:,x]=False
    frange(im,al,cols,yb,W,H,ga)
    # embrasse
    for x in range(0,int(tw)+6):
        y0=ey-2+x*.34
        for j in range(8):
            y=int(H-1-(y0+j-4))
            if 0<=y<H: im[y,x]=ga*(1.1 if j in(0,7) else .74) if j in(0,1,6,7) else ti*(1.05 if j>3 else .72)*(.8+.2*sin(pi*x/(tw+6)));al[y,x]=True
    g=W//2+1;im[:,W-g:]=np.where(al[:,:g][:,::-1][...,None],im[:,:g][:,::-1],im[:,W-g:]);al[:,W-g:]|=al[:,:g][:,::-1]
    d,da=doublure(W,H,0,W,do);X_=np.minimum(xx,W-1-xx);da=X_<W*.115
    return [(im,al,0),(d,da,-.14)]
def droit(w,h,pal,motif='uni',ouvert=True,larg=None):
    W,H=w*32,h*32;ti,ga,do=TI[pal];yy,xx=np.mgrid[:H,:W];Y=H-yy-.5;pw=(larg or max(20,int(W*.17))) if ouvert else W/2;X_=np.minimum(xx,W-1-xx)+.5
    b=pw*(1-.10*np.sin(np.clip((H-Y)/H*1.0,0,1)*pi)) if ouvert else np.full(Y.shape,pw);s=X_/b;n=max(4,round(pw/7));z=(s<1)&(Y<H-5);k=pli(irr(s,n,1.)+.05*np.sin(Y/19))*np.interp(H-Y,[5,9,18],[.70,.86,1.]);im=np.clip(ti*(k*trame(s*pw*1.5,Y,motif))[...,None],0,255);al=z.copy()
    e=z&(s>1-(1.6 if ouvert else 1.0)/pw);im[e]=(ga*np.where(Y.astype(int)%4<2,1.02,.88)[...,None])[e]
    yb=(7+np.round(1.3*np.sin((irr(s[-1],n,1.))*2*pi))).astype(int);cols=[x for x in range(W) if s[-1,x]<1]
    for x in cols: al[H-yb[x]:,x]=False
    frange(im,al,cols,yb,W,H,ga)
    a=(np.abs((X_-4)%9-4.5)<1.1)&(X_<pw)&(Y>H-7)&(Y<H-1.0);im[a]=c_(150,112,58)*.9;al|=a
    return [(im,al,0)]
def feston(w,pal,motif='uni',bl=2):
    """lambrequin : un feston tous les bl blocs, 1 bloc de haut environ"""
    W,H=w*32,48;ti,ga,do=TI[pal];yy,xx=np.mgrid[:H,:W];Y=H-yy-.5;n=max(1,round(w/bl));B_=W/n;u=((xx+.5)%B_)/B_*2-1;dp=36*(1-.72*u**2);q=(H-Y)/dp;z=q<1;f=q*4.2+.12*np.sin(u*5);k=pli(1-(f%1))*(1-.30*np.abs(u)**6)*np.interp(H-Y,[0,4],[.7,1]);im=np.clip(ti*(k*trame((xx+.5)%B_,q*30,motif))[...,None],0,255);al=z.copy();yb=np.array([H-round(float(d)) for d in dp[0]]);frange(im,al,range(W),yb+3,W,H,ga,5)
    # chutes entre les festons
    for i in range(n+1):
        cx=i*B_
        for x in range(int(cx-6),int(cx+6)):
            if not 0<=x<W: continue
            m=abs(x+.5-cx);lo=int(30-m*1.5)
            for j in range(lo): im[j,x]=ti*[.62,1.2,.9,.55][int(m*1.3)%4]*(1 if j>3 else .8);al[j,x]=True
            for j in range(lo,lo+4): im[j,x]=ga*(1.1 if (x+j)%2 else .75);al[j,x]=True
    return [(im,al,0)]
CR=[0]
def place(g,L,x,y,z):
    for im,al,dz in L:
        CR[0]+=1;n=f'r{CR[0]}';tex(n,im);tex(n+'s',im*.55);masque(g,al,z+dz,n,x,y);masque(g,al,z+dz-1/32,n+'s',x,y)
def tringle(g,x0,x1,y,z):
    tex('lait',np.asarray(X.T['laiton_vieilli'],float)*.9);g.box(x0,y-.05,z-.05,x1,y+.05,z+.05,'lait')
    for x in(x0,x1): g.box(x-.09,y-.09,z-.09,x+.09,y+.09,z+.09,'lait')
def echelle(g,x,h,z0,z1,m='b_cadre'):
    tex('ec',T_(m));tex('ech',T_(m).transpose(1,0,2));f=lambda y:z0+(z1-z0)*y/h
    def bar(xa,xb,ya,yb,e,mt):
        A=[(xa,ya,f(ya)-e),(xb,ya,f(ya)-e),(xb,yb,f(yb)-e),(xa,yb,f(yb)-e),(xa,ya,f(ya)+e),(xb,ya,f(ya)+e),(xb,yb,f(yb)+e),(xa,yb,f(yb)+e)]
        for q in((4,5,6,7),(0,3,7,4),(1,2,6,5),(3,2,6,7),(0,1,5,4)): g.quad(*[A[i] for i in q],mt)
    for a in(0,.80): bar(x+a,x+a+.11,0,h,.05,'ec')
    n=int(h/.36)
    for i in range(1,n+1): bar(x+.11,x+.80,i*.36-.02,i*.36+.045,.075,'ech')
def salle_arche(pal,motif):
    """passage en plein cintre dans un mur en grand appareil, comme sur la capture"""
    g=G();g.quad((-2,0,-6),(11,0,-6),(11,0,8),(-2,0,8),'parquet',[(-2,-6),(11,-6),(11,8),(-2,8)]);w,h=5,7;x0=2
    for c in range(-2,11):
        for y in range(9):
            if not(x0<=c<x0+w and y<h): g.box(c,y,-1,c+1,y+1,0,'gap')
    W,H=w*32,h*32;yy,xx=np.mgrid[:H,:W];O=((np.hypot(xx+.5-W/2,H-yy-.5-(H-W/2-0))<W/2-7)|(H-yy-.5<H-W/2))&(np.abs(xx+.5-W/2)<W/2-7);M=~O;d=edt(M);k=np.where(d<=1.5,1.18,np.where(d<=5,.96,np.where(d<=6,.55,1.)));q=T_('gap');q2=T_('blonde');im=np.where((d<=6)[...,None],q2[yy%q2.shape[0],xx%q2.shape[1]],q[yy%q.shape[0],xx%q.shape[1]])*k[...,None];tex('arc',im);tex('arcs',T_('blonde')*.62);masque(g,M,0,'arc',x0,0)
    r=M&(edt(M)<=2.2)
    for s in range(1,33): masque(g,r,-s/32,'arcs',x0,0)
    for c in range(-2,11):
        for y in range(9): g.box(c,y,-6,c+1,y+1,-5,'papier') if y else lamb_loin(g,c)
    L=portiere(w,h,pal,motif);A=~M;L=[(i,a&(edt(~M)>0),z) for i,a,z in L];place(g,L,x0,0,-.42);return g
def lamb_loin(g,c): g.box(c,0,-6,c+1,1,-5,'b_champ')
def mur_f(L,hm,x0,wf,hf,fen,yf=1):
    g=G();g.quad((-1,0,-1),(L,0,-1),(L,0,8),(-1,0,8),'parquet',[(-1,-1),(L,-1),(L,8),(-1,8)])
    for c in range(-1,L):
        for y in range(hm):
            if x0<=c<x0+wf and yf<=y<yf+hf: continue
            if y<1: lamb(g,c,y,'seul')
            else: g.box(c,y,-1,c+1,y+1,0,'papier')
    if fen:
        CR[0]+=1;fA,fB,fC=[q+str(CR[0]) for q in('fA','fB','fC')];f,k,p,v=v3.parties(*fen[:5]);mt=[T_(m or fen[5][0]) for m in fen[5]];A=[q[f.yy%q.shape[0],f.xx%q.shape[1]] for q in mt];b=np.where((p==1)[...,None],A[1],A[0])*k[...,None];d,(iy,ix)=edt(~f.verre,return_indices=True);tex(fA,b);tex(fB,v[iy,ix]);tex(fC,mt[0]*.5);masque(g,~f.verre,-.0625,fA,x0,yf);masque(g,d<=7,-.0625-5/32,fB,x0,yf);r=~f.verre&(edt(~f.verre)<=2.1);[masque(g,r,-.0625-s/32,fC,x0,yf) for s in(1,2,3,4)]
    return g
if __name__=='__main__':
    B=('b_cadre','b_champ',None);kw=dict(sI=0,amb=1.,aod=.35,ss=2,ao=16)
    if 'plat' in sys.argv:
        for i,(L) in enumerate((portiere(5,7,'Gris bleu'),droit(5,6,'Bordeaux'),feston(5,'Bordeaux'))):
            A=np.zeros((*L[0][1].shape,3))+c_(204,201,192)
            for im,al,_ in L[::-1]: A=np.where(al[...,None],im,A)
            Image.fromarray(np.clip(A,0,255).astype('uint8')).resize((A.shape[1]*4,A.shape[0]*4),0).save(f'rp{i}.png')
        sys.exit()
    g=salle_arche('Gris bleu','chevrons');g.rendu('r1.png',(4.5,3.6,8.6),(4.5,3.75,0),52,1100,1060,**kw);g.rendu('r2.png',(8.3,2.5,4.6),(3.7,3.6,-.5),62,1100,1060,**kw)
    I=Image.new('RGB',(2210,1640),(28,27,26));I.paste(Image.open('r1.png'),(0,0));I.paste(Image.open('r2.png'),(1110,0))
    a=mur_f(8,7,2,4,5,('croisee',4,5,'Clair','Tout clair',('blanc','blanc',None)));place(a,droit(6,6,'Bordeaux','damas'),1,0,.20);place(a,feston(6,'Bordeaux','uni'),1,4.75,.30);a.box(.9,6.2,0,7.1,6.32,.42,'b_cadre_h')
    b=mur_f(8,7,2,4,5,None,1);[b.box(c,y,-1,c+1,y+1,0,'papier') for c in range(2,6) for y in range(1,6)];place(b,droit(6,6,'Vert','rayures',False),1,0,.20);tringle(b,.8,7.2,6.0,.2)
    c=mur_f(7,9,2,3,7,('gothique',3,7,'Losanges','Ambre et bleu',B));place(c,portiere(5,8,'Nuit','damas',ty=.40),1,0,.20);tringle(c,.8,6.2,8.03,.2)
    for i,(g,q) in enumerate(((a,((4,3.3,8.6),(4,3.3,0))),(b,((4,3.3,8.6),(4,3.3,0))),(c,((3.5,4.2,10.4),(3.5,4.2,0))))): g.rendu('r3.png',*q,48,730,640,**kw);I.paste(Image.open('r3.png'),(i*740,1000+0 if 0 else 1080-80+0) if 0 else (i*740,1000)) if 0 else I.paste(Image.open('r3.png').crop((0,40,730,600)),(i*740,1080))
    I.save('rideaux.png')
    g=piece(8,[(1,5,6,B,'cuir',{(1,3):'T'})],7);echelle(g,4.3,4.6,1.75,.95);g.box(1,4.48,.86,6,4.55,.93,'b_cadre_h');g.rendu('echelle.png',(6.2,2.8,7.4),(3.9,2.75,0),52,1100,900,**kw)
