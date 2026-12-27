from pf import *
def ouverture(f,W,H,b,rise=None):
    """b : largeur du bandeau. renvoie O (vide), hauteur de naissance"""
    yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2;Y=H-yy-.5;a=W/2-b;X_=np.abs(x);top=H-b-2
    R={'cintre':1.,'surbaisse':.36,'anse':.55,'ogive':1.45,'accolade':1.25,'trilobe':1.12,'polylobe':1.0,'fer':1.35,'tudor':.55,'epaule':.40}[f]*a;ys=top-R;t=np.clip(X_/a,0,1);v=(Y-ys)/R
    bas=(X_<a)&(Y<ys)
    if f=='cintre' or f=='surbaisse': h=np.sqrt(1-t**2)
    elif f=='anse': h=(1-t**2.6)**(1/2.6)
    elif f=='ogive': r=(a*a+R*R)/(2*a);h=np.sqrt(np.clip(r*r-(X_+r-a)**2,0,None))/R
    elif f=='tudor': h=.42*(1-t)+.58*np.sqrt(1-t**4)
    elif f=='accolade': h=np.where(t>.42,.70*np.sqrt(np.clip(1-((t-.0)/1)**2.4,0,1)),0);j=.70*np.sqrt(1-.42**2.4);h=np.where(t<=.42,j+(1-j)*(1-t/.42)**1.9,h)
    elif f=='epaule':
        q=a*.36;return bas|((X_<a-q)&(Y>=ys)&(Y<ys+R))|((X_<a)&(Y>=ys)&(Y<ys+R)&(np.hypot(X_-a,Y-ys-R*1.0)>q)&(Y<ys+R-0)&~((X_>a-q)&(Y>ys+R-1))),ys
    if f=='trilobe': r=a*.56;O=bas|(np.hypot(X_-a*.44,Y-ys)<r)|(np.hypot(x,Y-(ys+R-r))<r)|((X_<a*.5)&(Y<ys+R-r)&(Y>ys-1));return O,ys
    if f=='polylobe':
        O=bas|(np.hypot(x,Y-ys)<a*.80)&(Y>=ys-2);n=9
        for i in range(n): c=pi*i/(n-1);O|=np.hypot(x-a*.80*cos(c),Y-ys-a*.80*sin(c))<a*.20
        return O,ys
    if f=='fer':
        cy=ys+a*.35;return ((X_<a*.86)&(Y<cy-a*.4))|((np.hypot(x,Y-cy)<a)&(Y>cy-a*.52)),cy-a*.52
    return bas|((X_<a)&(Y>=ys)&(v<h)),ys
def arche(f,w,h,deco='claveaux',ecoin='plein',mat=('blonde','blonde2',None),mur=None):
    W,H=w*32,h*32;b={'claveaux':12,'moulure':9,'perles':10,'dents':11}[deco]+(2 if w>5 else 0)
    if w<3: b=5 if w==1 else 8;deco='claveaux' if deco=='claveaux' else 'moulure'
    O,ys=ouverture(f,W,H,b);yy,xx=np.mgrid[:H,:W];x=xx+.5-W/2;Y=H-yy-.5
    PO=np.pad(O,((0,40),(0,0)),mode='edge');d,(iy,ix)=edt(~PO,return_indices=True);d=d[:H];iy=iy[:H];ix=ix[:H];k=np.ones((H,W));p=np.zeros((H,W),int)
    bx=ix+.5-W/2;by=H-iy-.5;an=np.arctan2(by-ys,bx);cu={}
    pts=np.argwhere(O&~(np.roll(O,1,0)&np.roll(O,-1,0)&np.roll(O,1,1)&np.roll(O,-1,1)));py=H-pts[:,0]-.5-ys;px=pts[:,1]+.5-W/2;m=py>=0;A_=np.arctan2(py[m],px[m]);o=np.argsort(A_);P=np.stack([px[m][o],py[m][o]],1);q=np.hypot(*np.diff(P,axis=0).T);L=np.r_[0,np.cumsum(np.minimum(q,3))];Aa=A_[o]
    s=np.interp(an,Aa,L);S=L[-1];arcz=(by>=ys);
    band=(d<=b)&~O
    if deco=='claveaux':
        N=max(5,int(round(S/(11 if w>1 else 6))));N+=1-N%2;fr=np.where(arcz,s/S*N,0);j=np.floor(fr).astype(int);js=np.where(arcz,j,-1-np.floor((ys-Y)/14).astype(int));lj=(js!=np.roll(js,1,1))|(js!=np.roll(js,1,0));k=np.where(band,1+.05*((js*7)%5-2)/2,k);cl=arcz&(j==N//2);bb=band|(cl&(d<=b+5));band=bb;p[band]=0;k=np.where(bb&lj&(d>.6),.60,k);k=np.where(bb&~lj&np.roll(lj,1,1),1.20,k);k=np.where(cl&bb&~lj,k*1.10,k);k=np.where((d<=1.1)&~O,1.24,k);k=np.where((d>b-2)&(d<=b-1)&~cl,.70,k)
    else:
        tb={'moulure':[(1,1.20),(3,1.0),(4,.52),(5,1.30),(6,1.02),(7,.56),(8,1.18),(9,.80)],'perles':[(1,1.2),(2,.9),(3,.5),(7,1.),(8,.55),(9,1.22),(12,.86)],'dents':[(1,1.2),(2,.8),(3,.5),(8,1.),(9,.55),(10,1.24),(13,.82)]}[deco];a0=0
        for a1,v in tb: k=np.where(~O&(d>a0)&(d<=a1),v,k);a0=a1
        ss=np.where(arcz,np.interp(np.arctan2(Y-ys,x),Aa,L),Y+400-ys);n_=max(4,round(S/(5 if deco=='perles' else 8)));pas=S/n_;u=(ss%pas)/pas
        if deco=='perles': z=~O&(d>3)&(d<=7);q=np.hypot((u-.5)*pas,d-5)<1.95;k=np.where(z,np.where(q,np.where((bx<0)|(d>5),1.34,1.02),.48),k);p[z&q]=2
        if deco=='dents': z=~O&(d>3)&(d<=8);q=(d-3)<5.2*(1-np.abs(u-.5)*2);k=np.where(z,np.where(q,np.where(u<.5,1.28,.86),.44),k);p[z&q]=2
    hors=~band&~O
    if ecoin=='mur': p[hors]=1
    else:
        ec=hors&(Y>ys-2 if f!='fer' else Y>ys+8);p[hors]=0;cad=np.minimum(np.minimum(W/2-np.abs(x),H-Y),d-b);z=ec&(cad>3.5)&(Y>ys+2);z=binary_opening(z,np.ones((3,3)))
        if ecoin=='ajoure':
            k=np.where(hors,1.,k);trou=z.copy();lb,n=label(z)
            for i in range(1,n+1):
                g=lb==i;e=edt(g);c=np.unravel_index(e.argmax(),e.shape);r=e.max()
                if r<4: trou&=~g;continue
                dd=np.hypot(xx-c[1],yy-c[0]);ring=(np.abs(dd-r+1.2)<1.5);cr=g&(dd<r-2.4)&~quatref(xx-c[1],yy-c[0],(r-3)*1.0) if r>7 else np.zeros_like(g);trou&=~(g&ring);trou&=~cr
                # brins dans les restes
                far=g&(dd>r+1);fe=edt(far);
            k=rel(k,hors&~trou,1.24,.72,.5,.7);O=O|(trou&g_ok(trou));
        elif ecoin=='rond':
            p[z]=1;k=rel(k,~z&hors,1.22,.74,.44,.68);lb,n=label(z)
            for i in range(1,n+1):
                g=lb==i;e=edt(g);c=np.unravel_index(e.argmax(),e.shape);r=e.max()-1.5
                if r<4: continue
                r=min(r,13);dd=np.hypot(xx-c[1],yy-c[0]);k=rel(k,(dd<r)&(dd>r-2),1.26,.74,.5,.7);q=quatref(xx-c[1],yy-c[0],r*.62) if r<8 else etoile(xx-c[1],yy-c[0],r*.80,8);k=rel(k,q,1.3,.74,.5,.7);p[q|((dd<r)&(dd>r-2))]=2
        else:
            p[z]=1;k=rel(k,~z&hors,1.22,.74,.44,.68)
    # impostes
    if f not in('epaule',):
        yi=ys if f!='fer' else ys
        for y0,y1,v,e in((yi-7,yi-5,.62,1),(yi-5,yi-1,1.02,2),(yi-1,yi+1,1.28,3)): z=(Y>y0)&(Y<=y1)&~(np.abs(x)<W/2-b-e)&(np.abs(x)>W/2-b-12)&(np.abs(x)>3);k=np.where(z,v,k);p[z]=0;O&=~z
    m2=[T_(q or mat[0]) for q in mat];A=[q[yy%q.shape[0],xx%q.shape[1]] for q in m2]
    if mur: q=T_(mur);A[1]=q[yy%q.shape[0],xx%q.shape[1]]
    im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None];return np.clip(im,0,255),~O,band
def g_ok(t): return t
def chant(g,M,z1,z0,nm,x0,y0,bord=False):
    """la tranche, pleine : une face continue sur tout le contour"""
    H,W=M.shape;P=np.pad(M,1,constant_values=bord if bord else False);P[0]=P[1];P[-1]=P[-2];P[:,0]=P[:,1];P[:,-1]=P[:,-2]
    V=P[1:-1,1:]!=P[1:-1,:-1];Hh=P[1:,1:-1]!=P[:-1,1:-1]
    for i in range(W+1):
        j=0
        while j<H:
            if V[j,i]:
                e=j
                while e<H and V[e,i]:e+=1
                X=x0+i/32;a,b=y0+(H-j)/32,y0+(H-e)/32;g.quad((X,a,z1),(X,b,z1),(X,b,z0),(X,a,z0),nm,[(z1,-a),(z1,-b),(z0,-b),(z0,-a)]);j=e
            else:j+=1
    for j in range(H+1):
        i=0
        while i<W:
            if Hh[j,i]:
                e=i
                while e<W and Hh[j,e]:e+=1
                Y=y0+(H-j)/32;a,b=x0+i/32,x0+e/32;g.quad((a,Y,z1),(b,Y,z1),(b,Y,z0),(a,Y,z0),nm,[(a,z1),(b,z1),(b,z0),(a,z0)]);i=e
            else:i+=1
def poser_a(g,x,y,z0,ep,*a,**kw):
    im,M,band=arche(*a,**kw);CR[0]+=1;n=f'ar{CR[0]}';tex(n,im);m=(a[5] if len(a)>5 else kw.get('mat',('blonde',)))[0];tex(n+'i',T_(m)*.78);H,W=M.shape;masque(g,M,z0,n,x,y);chant(g,M,z0,z0-ep,n+'i',x,y)
    rb=band&M;
    masque(g,rb,z0+2/32,n,x,y);chant(g,rb,z0+2/32,z0,n+'i',x,y,bord=False)
def scene_a(L,hm,x0,w,h,mur,*a,**kw):
    g=G();g.quad((-2,0,-6),(L,0,-6),(L,0,9),(-2,0,9),'parquet',[(-2,-6),(L,-6),(L,9),(-2,9)])
    for c in range(-2,L):
        for y in range(hm):
            if not(x0<=c<x0+w and y<h): g.box(c,y,-1,c+1,y+1,0,mur)
            g.box(c,y,-6,c+1,y+1,-5,'papier' if y else 'b_champ')
    poser_a(g,x0,0,0,1,*a,**kw);return g
if __name__=='__main__':
    B=('b_cadre','b_champ',None);BL=('blonde','blonde2',None);GR=('gris2','gris3',None);NO=('bois_noyer_dore_cadre','bois_noyer_dore_champ',None);BB=('menuiserie_bleue_cadre','menuiserie_bleue_champ','or_p')
    if 'planche' in sys.argv or len(sys.argv)==1:
        N=[('1. Plein cintre',('cintre',4,5,'claveaux','rond',BL)),('2. Surbaissée',('surbaisse',4,5,'claveaux','plein',GR)),('3. Anse de panier',('anse',4,5,'moulure','plein',BB)),('4. Ogive',('ogive',4,5,'dents','rond',BL)),('5. Accolade',('accolade',4,5,'moulure','rond',B)),('6. Trilobée',('trilobe',4,5,'perles','plein',('blanc_veine','campan','or_p'))),('7. Polylobée',('polylobe',4,5,'moulure','rond',GR)),('8. Fer à cheval',('fer',4,5,'claveaux','plein',('blonde','bordeaux',None))),('9. Tudor',('tudor',4,5,'moulure','rond',B)),('10. À épaules',('epaule',4,5,'moulure','plein',NO)),('11. Cintre ajouré',('cintre',4,5,'perles','ajoure',('b_cadre','b_cadre','or_p'))),('12. Ogive ajourée',('ogive',4,5,'moulure','ajoure',B))]
        s=3;c=4;LW=20+c*(4*32*s+20);I=Image.new('RGB',(LW,60+3*(5*32*s+62)),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,LW,48),fill=(29,28,27));d.text((14,10),'ARCHES : douze modèles, ici en 4 × 5 blocs',font=ft(26),fill=(236,232,220))
        for i,(n,a) in enumerate(N):
            im,M,_=arche(*a);P=Image.fromarray(im.astype('uint8')).resize((384,480),0);x=20+(i%c)*404;y=62+(i//c)*542;I.paste(P,(x,y),Image.fromarray((M*255).astype('uint8')).resize((384,480),0));d.text((x+192,y+486),n,font=ft(26),fill=(30,28,26),anchor='ma')
        I.save('arches-modeles.png')
        T=[('1 × 3',('cintre',1,3,'claveaux','mur',BL)),('3 × 4',('cintre',3,4,'claveaux','rond',BL)),('6 × 6',('cintre',6,6,'claveaux','rond',BL)),('14 × 7 surbaissée',('surbaisse',14,7,'claveaux','rond',BL))]
        s=2;LW=1640;I=Image.new('RGB',(LW,60+7*64+50),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,LW,48),fill=(29,28,27));d.text((14,10),'LA MÊME ARCHE, DE 1 À 14 BLOCS DE LARGE',font=ft(26),fill=(236,232,220));x=18
        for n,a in T:
            im,M,_=arche(*a);h_,w_=M.shape;I.paste(Image.fromarray(im.astype('uint8')).resize((w_*2,h_*2),0),(x,60+448-h_*2),Image.fromarray((M*255).astype('uint8')).resize((w_*2,h_*2),0));d.text((x+w_,512),n,font=ft(24),fill=(30,28,26),anchor='ma');x+=w_*2+26
        I.save('arches-tailles.png')
    if 'scene' in sys.argv or len(sys.argv)==1:
        kw=dict(sI=0,amb=1.,aod=.35,ss=2,ao=12)
        g=scene_a(10,8,2,5,6,'gap','cintre',5,6,'claveaux','rond',BL);g.rendu('a1.png',(4.5,3.0,8.4),(4.5,3.4,0),52,1100,900,**kw);g.rendu('a2.png',(8.8,2.3,4.8),(3.6,3.2,-.5),60,1100,900,**kw)
        g=scene_a(10,8,2,5,6,'papier','ogive',5,6,'moulure','ajoure',B);g.rendu('a3.png',(4.5,3.0,8.4),(4.5,3.4,0),52,1100,900,**kw);g.rendu('a4.png',(8.8,2.3,4.8),(3.6,3.2,-.5),60,1100,900,**kw)
        I=Image.new('RGB',(2210,1810),(28,27,26));[I.paste(Image.open(f'a{i+1}.png'),((i%2)*1110,(i//2)*910)) for i in range(4)];I.save('arches-scene.png')
