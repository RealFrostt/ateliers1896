from me import *
def im_(r,P='t_p',D='t_d',F='ore',**k):
    f=lambda q:TX[q] if isinstance(q,str) else q;return r.rendre(f(P),f(D),f(F),**k)
def pan(g,im,x0,y0,z,w=None,h=None,ux=(1,0,0)):
    """image posee face a nous, pleine ou percee ; ux : direction de sa largeur"""
    a,m=im;H,W=m.shape;w=w or W/32;h=h or H/32;ux=np.array(ux,float);o=np.array((x0,y0,z),float)
    if m.all():
        t=nom(a);A=o;B=o+ux*w;q=np.array((0,h,0));g.quad(tuple(A),tuple(B),tuple(B+q),tuple(A+q),t,[(0,H/32),(W/32,H/32),(W/32,0),(0,0)])
    else: trous(g,im,tuple(o),tuple(ux*w),(0,h,0))
def plafond(g,im,x0,z0,x1,z1,y):
    a,_=im;t=nom(a);g.quad((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),t,[(0,0),(x1-x0,0),(x1-x0,z1-z0),(0,z1-z0)])
def caisse_(g,im,x0,y0,x1,y1,z0,z1,T,haut=True):
    """boite : image devant, matiere simple sur les cotes"""
    pan(g,im,x0,y0,z1);g.quad((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),T);g.quad((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),T)
    if haut: g.quad((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),T);g.quad((x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0),T)
def lamb(w):
    r=R(w,1.5);r.pose(r.x>-1,5,'P');r.profil(r.y,[(0,8,'P'),(6,8,'P','d'),(8,5,'P')]);r.profil(np.where(r.y>42,r.y-42,-1),[(0,6,'F','b'),(1.4,6,'P'),(4,8.5,'P'),(6,8)])
    for i in range(w): r.profil(r.dcadre(i*32+3,11,i*32+29,39.5),[(0,5,'P'),(1.4,2.6,'P','c'),(2.4,3.6,'P'),(3.4,2.4,'D'),(5,2.2,'D'),(8,4.4,'D','d'),(99,4.4)])
    return r
def piece(g,W,Z,H,mur='papier_ovale_vert'):
    g.quad((0,0,0),(W,0,0),(W,H,0),(0,H,0),mur,[(0,H),(W,H),(W,0),(0,0)]);g.quad((0,0,Z),(0,0,0),(0,H,0),(0,H,Z),mur,[(0,H),(Z,H),(Z,0),(0,0)]);g.quad((W,0,0),(W,0,Z),(W,H,Z),(W,H,0),mur,[(0,H),(Z,H),(Z,0),(0,0)])
    g.quad((0,0,0),(W,0,0),(W,0,Z),(0,0,Z),'parquet',[(0,0),(W,0),(W,Z),(0,Z)])
def cheminee(g,x,P,D,z=0):
    """5 de large, 3 de haut"""
    j=im_(ch_jamb(2.5),P,D);l=im_(ch_lint(5),P,D);t=im_(tablette(5.4),P,D)
    for a in(x,x+4): caisse_(g,j,a,0,a+1,2.5,z,z+.62,P,False)
    caisse_(g,l,x-.0,2.5,x+5,3.5,z,z+.68,P);caisse_(g,t,x-.2,3.5,x+5.2,4,z,z+.84,P)
    pan(g,im_(foyer(3,2.5)),x+1,0,z+.03);pan(g,im_(plaque()),x+1.5,.0,z+.40);g.box(x-.2,0,z,x+5.2,.06,z+1.3,P)
def biblio(g,x,w,h,z=0):
    H=1+h;p=im_(pilastre_r(H));caisse_(g,im_(placard_r(w)),x+.5,0,x+.5+w,1,z,z+.62,'t_p');pan(g,im_(livres_r(w,h,5)),x+.5,1,z+.36);g.quad((x+.5,1,z+.62),(x+.5+w,1,z+.62),(x+.5+w,1,z+.36),(x+.5,1,z+.36),'t_p')
    for a in(x,x+.5+w): caisse_(g,p,a,0,a+.5,H,z,z+.66,'t_p',False)
    caisse_(g,im_(corn_r(w+1)),x,H,x+w+1,H+1,z,z+.78,'t_p')
def rideaux(g,x,y,w,h,c,z):
    a,m=im_(rideau_r(2,h,c,True));pan(g,(a,m),x,y,z);pan(g,(a[:,::-1],m[:,::-1]),x+w-2,y,z);pan(g,im_(lambr_r(w,c)),x,y+h-.9,z+.12)
    for s_ in(0,1): X0=x+(w if s_ else 0);g.quad((X0,y+h-.2,0),(X0,y+h-.2,z+.12),(X0,y+h+.35,z+.12),(X0,y+h+.35,0),'t_p')
def salon(out):
    g=G();W,Z,H=21,13,8;piece(g,W,Z,H)
    pan(g,im_(lamb(W)),0,0,.02);pan(g,im_(lamb(Z)),0.02,0,Z,ux=(0,0,-1));pan(g,im_(lamb(Z)),W-.02,0,0,ux=(0,0,1))
    c=im_(corn_r(W));caisse_(g,c,0,H-1,W,H,0,.35,'t_p');c=im_(corn_r(Z));pan(g,c,.35,H-1,Z,ux=(0,0,-1));pan(g,c,W-.35,H-1,0,ux=(0,0,1))
    a,_=im_(plaf_caisson());k=W//2+1;plafond(g,(np.tile(a,(8,k+1,1)),None),0,0,W,Z,H)
    biblio(g,.6,4,4)
    # fenetre
    x=6.7;im=im_(verriere(5,5,'art'));e=im_(enc_mont(5));an=im_(enc_ang());l=im_(enc_lint(5))
    F=R(5,5);F.pose(F.x>-1,3,'P');pan(g,im_(F),x+1-.5,1,.04);pan(g,im,x+.5,1,.10)
    y0=1
    for a_ in(x-.5,x+5.5): pan(g,e if a_<x else (e[0][:,::-1],e[1]),a_,1,.16);pan(g,an,a_,6-1+0,.17) if 0 else None
    pan(g,im_(ch_lint(7,False),'t_p','t_d'),x-.5,0,.16)
    rideaux(g,x-.6,0,7.2,5.7,'bordeaux',.62) if 0 else None
    a2,m2=im_(rideau_r(2,5.7,'bordeaux',True));pan(g,(a2,m2),x-.7,0,.5);pan(g,(a2[:,::-1],m2[:,::-1]),x+4.7,0,.5);pan(g,im_(lambr_r(7,'bordeaux')),x-.5,4.95,.62);[g.quad((q,5.8,0),(q,5.8,.62),(q,6.2,.62),(q,6.2,0),'t_p') for q in(x-.5,x+6.5)]
    # cheminee et miroir
    cheminee(g,14.2,'rbr',AP['bordeaux']);TX['bdx']=AP['bordeaux'].astype('uint8')
    pan(g,im_(trum(3,2.8)),15.2,4.02,.12)
    import tc;tp=nom(cv2.rotate(tc.adapte(6,15,'Bordeaux et noir'),cv2.ROTATE_90_CLOCKWISE));g.quad((3,.03,1.8),(18,.03,1.8),(18,.03,7.8),(3,.03,7.8),tp,[(0,0),(15,0),(15,6),(0,6)])
    print('faces du salon',len(g.t)//2);g.rendu(out,(10.5,3.5,12.4),(10.5,3.35,0),52,1900,1000,sun=(-.3,.6,.7),sI=.12,amb=1.02,aod=.55,ss=3)
def arches(out):
    g=G();L=['Plein cintre','Brisée','Anse de panier','Accolade','Trilobée'];x=0;lab=[];n0=0
    WW=30;piece(g,WW,6,5,'papier_ovale_vert')
    g.t=[tuple(c-1.2 if i in(0,3,6) else c-3 if i in(2,5,8) else c for i,c in enumerate(t)) for t in g.t]
    for k,n_ in enumerate(L):
        w=5;h=4;P,D=(('t_p','t_d'),('creme','creme'))[k%2];r=arche_r(w,h,n_);im=im_(r,P,D);x=k*5.2-.2
        pan(g,im,x,0,.25);a,m=im;pan(g,(a[:,::-1],m[:,::-1]),x+w,0,-.25,ux=(-1,0,0))
        O=(~m).astype(np.uint8);O=cv2.copyMakeBorder(O,1,0,1,1,cv2.BORDER_CONSTANT,value=0);C_,_=cv2.findContours(O,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=cv2.approxPolyDP(max(C_,key=len),.8,True)[:,0,:]-1
        q=[(x+(u+.5)/32,h-(v+.5)/32) for u,v in c];nseg=0;l=0
        for a_,b_ in zip(q,q[1:]+q[:1]):
            if a_[1]<.05 and b_[1]<.05: continue
            d=hypot(b_[0]-a_[0],b_[1]-a_[1]);dn=TX[P][:32,:32].astype(float)*np.where(np.abs(np.arange(32)-7.5)<6,.80,.5)[None,:,None];g.quad((*a_,.25),(*b_,.25),(*b_,-.25),(*a_,-.25),nom(dn),[(0,l),(0,l+d),(.5,l+d),(.5,l)]);l+=d;nseg+=1
        print(n_,'pans d intrados',nseg);lab.append(((x+w/2,4.35,.3),n_))
        if k<5: g.box(x-.0,4,-.3,x+w+(.2 if k<4 else 0),4.14,.3,P)
    e,v,f=(12.8,2.4,24),(12.8,2.1,0),14.6;g.rendu(out,e,v,f,1900,430,sun=(-.4,.6,.7),sI=.2,amb=1.0,aod=.6,ss=3);etiq(out,[(p,'') for p,t in lab],e,v,f,1900,430)
def galerie(out):
    g=G();W,Z,H=22,13,8.6;piece(g,W,Z,H,'creme');x=1
    pan(g,im_(verriere(5,6.5,'losanges')),.9,1.5,.06);pan(g,im_(eventail(9)),6.5,2.5,.06);pan(g,im_(verriere(5,6.5,'art'),'creme','creme'),16.1,1.5,.06)
    pan(g,im_(ch_lint(9,False)),6.5,1.5,.1);pan(g,im_(lamb(W)),0,0,.02);pan(g,im_(lamb(Z)),0.02,0,Z,ux=(0,0,-1));pan(g,im_(lamb(Z)),W-.02,0,0,ux=(0,0,1));a,_=im_(plaf_platre(),np.zeros((32,32,3))+(206,196,172));plafond(g,(np.tile(a,(5,7,1)),None),0,0,W,Z+1,H)
    g.rendu(out,(11,3.6,12.6),(11,4.35,0),50,1900,950,sun=(-.3,.6,.7),sI=.1,amb=1.02,aod=.5,ss=3)
if __name__=='__main__':
    q=sys.argv[1:]
    if 's' in q: salon('/tmp/e/f/S1.png')
    if 'a' in q: arches('/tmp/e/f/S2.png')
    if 'g' in q: galerie('/tmp/e/f/S3.png')
