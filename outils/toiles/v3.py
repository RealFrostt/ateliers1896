from v2 import *
import v2
tex('fer',X.G['enduit']*hx('#34373a'));tex('blanc',X.G['enduit']*hx('#d9d3c4'))
B=('b_cadre','b_champ',None);BL=('blonde','blonde2',None);GR=('gris2','gris3',None);NO=('bois_noyer_dore_cadre','bois_noyer_dore_champ',None);BLEU=('menuiserie_bleue_cadre','menuiserie_bleue_champ',None);FE=('fer','fer',None);BC=('blanc','blanc',None)
def tr_h(h,hmax): return [128*i for i in range(1,h//4+1) if 128*i<hmax-44]       # traverses, tous les 4 blocs
def comps(f,G_,e=3,ys=None,mini=60,fers=False):
    """chaque jour devient un vitrage ; les tout petits sont d'une seule teinte"""
    lb,n=label(G_)
    for i in range(1,n+1):
        z=lb==i
        if z.sum()<6: continue
        xs=np.where(z.any(0))[0];ec=min(xs[-1]-xs[0]+1,2*edt(z).max())
        f.verre|=z
        if z.sum()<mini or ec<9: f.acc.append((z,1));continue
        f.lan.append((z,(xs[0]+xs[-1]+1)/2,1e9 if not fers else (ys or 1e9),e if ec>16 else 0))
def pann(f,O,bas,m=6,rond=True):
    """ecoincons en creux hors de l'arc O"""
    d=edt(~O);f.hors=lambda q:(d>-q) if q<0 else (edt(O)<=q);f.pan=bas
    if rond:
        c=(d>4)&(f.X>m)&(f.Y<f.H-m)&(f.Y>bas);t=2*edt(c).max();px,py=m+max(6,t*.62),f.H-m-max(6,t*.62)
        if t>13:
            s_=min(1.8,t/19);p=np.hypot(f.X-px,f.Y-py)<3*s_
            for dx,dy in((0,3),(0,-3),(3,0),(-3,0)): p|=np.hypot(f.X-px-dx*s_,f.Y-py-dy*s_)<2.75*s_
            if not(p&~c).any(): f.pq=[(p,py)]
    hh=f.hors;c=hh(-2.2)&(f.X>m)&(f.Y<f.H-m)&(f.Y>bas);f.creux=binary_opening(c,np.ones((3,3)))
def grand(w,h):
    """six blocs et plus : arcs dans l'arc, toutes les naissances a la meme hauteur, une rose dans chaque ecart"""
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;m=6;Rr=W-2*m;ys=H-8-round(.866*Rr);O=f.og(m,W-m,ys);A=np.zeros((H,W),bool);Q=np.zeros((H,W),bool);J=np.zeros((H,W),bool)
    def niveau(x0,x1,n,ep,haut):
        nonlocal A,Q,J
        if n==0: A|=f.lancette(x0,x1,ys-3,e=3);return
        R=x1-x0;c=ys+.559*R;r=.25*R-ep*.55;xc=(x0+x1)/2;Q|=np.hypot(f.x-xc,f.Y-c)<r+ep*.7;f.quatre(xc,c,r,8 if haut else 4)
        q=f.og(x0,x1,ys,0 if haut else 1)
        for a,b in((x0,xc-ep/2),(xc+ep/2,x1)): niveau(a,b,n-1,max(4,ep-1.5),False);q&=~f.og(a-ep*.6,b+ep*.6,ys)
        J|=q
    niveau(m+6,W-m-6,2 if w<9 else 3,7,True);j=J&(f.Y>ys)&f.og(m,W-m,ys,6)&~Q&~A;j=binary_opening(j,np.ones((3,3)));lb,k=label(j)
    for i in range(1,k+1):
        if (lb==i).sum()>=14: f.jours|=lb==i
    f.verre|=f.jours;t=np.zeros((H,W),bool);T=tr_h(h,ys)
    for y in T: t|=np.abs(f.Y-y)<3
    N=[]
    for z,c,y1,e in f.lan:
        f.verre&=~(z&t);cut=[0]+T+[H]
        for a,b in zip(cut,cut[1:]): N.append((z&~t&(f.Y>a)&(f.Y<b),c,y1 if b==H else b-6,e))
    f.lan=N;pann(f,O,ys+8,m);return f
def gothique(w,h):
    if w>5: return grand(w,h)
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;m=6 if w>2 else 5 if w==2 else 3;Rr=W-2*m;ys=H-8-round(.866*Rr) if w>1 else H-34
    O=f.og(m,W-m,ys);n=(0,1,2,2,3,3,4,5,5,6,6,7,7)[w]
    ep=0 if n<2 else 6 if w>2 else 5;b0=m+(6 if w>2 else 1.5);g=(W-2*b0-ep*(n-1))/n;hauts=[]
    if n>1:
        r=W*(.177 if w==3 else .21 if w>3 else .235);dy=sqrt((Rr-r-9)**2-(Rr/2)**2);cy=ys+dy;ysl=ys-9 if n%2==0 else min(ys-6,cy-r-8-.9*g)
        if n==4: ysl=min(ysl,cy-r-8-.45*g)
    else: ysl=ys
    A=np.zeros((H,W),bool);T=tr_h(h,ysl)
    for i in range(n):
        x0=b0+i*(g+ep);y1=ysl-(8 if n>2 and i in(0,n-1) else 0);A|=f.lancette(x0,x0+g,y1,e=3 if g>30 else 2)
    if T:
        t=np.zeros((H,W),bool)
        for y in T: t|=np.abs(f.Y-y)<3
        N=[]
        for z,c,y1,e in f.lan:
            f.verre&=~(z&t);cut=[0]+T+[H]
            for a,b in zip(cut,cut[1:]): N.append((z&~t&(f.Y>a)&(f.Y<b),c,y1 if b==H else b-6,e))
        f.lan=N
    if n>1:
        f.quatre(W/2,cy,r,4 if w<4 else 8);j=f.og(m,W-m,ys,5.5)&~A&(np.hypot(f.x-W/2,f.Y-cy)>r+5)&(f.Y>ysl-10)&(f.Y<cy+r*.62);j=binary_opening(j,np.ones((3,3)));lb,k=label(j)
        for i in range(1,k+1):
            if (lb==i).sum()>=14: f.jours|=lb==i
        f.verre|=f.jours
    pann(f,O,ys+8 if w>1 else ys+4,m if w>1 else 2);return f
def arcO(f,ry,m=6,p=2.,fer=0):
    """ouverture : jambages + arc de hauteur ry ; p : 2 ellipse, plus = plus plat"""
    a=f.W/2-m;ys=f.H-m-2-ry;t=np.abs(f.x-f.W/2)/a;return ((t<1)&(f.Y<ys+ry*(1-np.clip(t,0,1)**p)**(1/p))&(f.Y>9)),ys,a
def cle(f,y0,l=5):
    q=np.abs(f.x-f.W/2);z=(f.Y>y0)&(f.Y<f.H-1)&(q<l+(f.Y-y0)*.22);f.cle=(z,)
def bar(f,x0,x1,y0,y1): return (f.x>x0)&(f.x<x1)&(f.Y>y0)&(f.Y<y1)
def montants(f,n,ep=6,m=6,fin=3):
    """n vantaux, chacun a 1 ou 2 colonnes de carreaux ; petits-bois tous les blocs"""
    W=f.W;b=np.zeros((f.H,W),bool);g=(W-2*m-ep*(n-1))/n
    for i in range(1,n): x=m+i*(g+ep)-ep/2;b|=np.abs(f.x-x)<ep/2
    for i in range(n):
        k=max(1,round(g/20));x0=m+i*(g+ep)
        for j in range(1,k): b|=np.abs(f.x-(x0+j*g/k))<fin/2
    return b
def rangs(f,pas=32,fin=3,ymax=1e9): return (np.abs((f.Y-9+pas/2)%pas-pas/2)<fin/2)&(f.Y>20)&(f.Y<ymax)
def croisee(w,h):
    f=F_(w,h);f.acc=[];O=bar(f,6,f.W-6,9,f.H-6);yi=f.H-6-28;n=max(1,w//2 if w>2 else w)
    b=montants(f,n)|(np.abs(f.Y-yi)<3)|(rangs(f)&(f.Y<yi-14));comps(f,O&~b,0);f.pan=None;return f
def cintre(w,h):
    f=F_(w,h);f.acc=[];a0=f.W/2-6;O,ys,a=arcO(f,a0);r=np.hypot(f.x-f.W/2,f.Y-ys);th=np.degrees(np.arctan2(f.Y-ys,f.x-f.W/2));q=a*.36
    n=max(1,w//2);b=(montants(f,n)|(rangs(f)&(f.Y<ys-14)))&(f.Y<ys)|(np.abs(f.Y-ys)<3);k=6 if w>2 else 4;ray=np.zeros_like(b)
    for i in range(1,k): t=radians(180/k*i);ray|=np.abs((f.x-f.W/2)*-sin(t)+(f.Y-ys)*cos(t))<1.6
    b|=(f.Y>ys)&((ray&(r>q))|(np.abs(r-q)<1.6));comps(f,O&~b,0)
    f.acc.append((O&(f.Y>ys+3)&(r<q-1.6),2));pann(f,O,ys+6);cle(f,f.H-9 if 0 else ys+a+1);return f
def anse(w,h):
    f=F_(w,h);f.acc=[];O,ys,a=arcO(f,(f.W/2-6)*.46,p=2.4);c=ys-14+10*np.cos((f.x-f.W/2)/a*pi/2);n=max(1,w//2);b=montants(f,n)|(np.abs(f.Y-c)<3)|(rangs(f)&(f.Y<ys-32));comps(f,O&~b,0);pann(f,O,ys+4);cle(f,f.H-9);return f
def segment(w,h):                                                    # meneaux Renaissance : croix de pierre
    f=F_(w,h);f.acc=[];O=bar(f,7,f.W-7,9,f.H-7);n=max(1,round(w/1.5));ep=8;g=(f.W-14-ep*(n-1))/n;b=np.zeros_like(O)
    for i in range(1,n): b|=np.abs(f.x-(7+i*(g+ep)-ep/2))<ep/2
    yi=f.H-7-38;b|=np.abs(f.Y-yi)<4
    for y in tr_h(h,yi): b|=np.abs(f.Y-y)<4
    comps(f,O&~b,3);f.pan=None;return f
def rond(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;a,b_=W/2-6,H/2-6;dx,dy=(f.x-W/2)/a,(f.Y-H/2)/b_;r=np.hypot(dx,dy);O=r<1;th=np.arctan2(dy,dx);n=8 if w>2 else 4;b=np.abs(r-.34)*a<1.8
    for i in range(n): t=2*pi*(i+.5)/n;b|=(np.abs(-dx*sin(t)+dy*cos(t))*a<1.7)&(dx*cos(t)+dy*sin(t)>.34)
    z=O&~b&(r>.36);f.verre|=z;d=edt(z);tt_=((th/(2*pi)*n)+.5)%1-.5;pet=z&(d>5)&(np.abs(tt_)*2*pi/n*r*a<a*.135*np.sin(pi*np.clip((r-.46)/.44,0,1)));bp=(edt(~pet)<=1)&~pet&z;f.acc+=[(z,1),(z&(d>3),0),(pet,3),(pet&(edt(pet)>2.6),4)]
    c=O&(r<.34-1.8/a);f.verre|=c;f.acc+=[(c,2),(c&(r<.19),3),(c&(r<.10),4)];f.fil=(O&(d>3)&(d<=4))|bp|(c&(np.abs(r-.19)*a<.6))
    dd=edt(~O);f.hors=lambda q:(dd>-q) if q<0 else (edt(O)<=q);f.pan=0;cc=(dd>2.2)&(f.X>6)&(f.Y<H-6)&(f.Y>6);f.creux=binary_opening(cc,np.ones((3,3)));f.rond=True;return f
def serlienne(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;a=W*.23;ys=H-9-a;q=f.x-W/2;C=(np.abs(q)<a)&(f.Y<ys)|(np.hypot(q,f.Y-ys)<a)&(f.Y>=ys);C&=f.Y>9;L=(np.abs(q)>a+11)&(np.abs(q)<W/2-6)&(f.Y>9)&(f.Y<ys-9);O=C|L
    r=np.hypot(q,f.Y-ys);b=(np.abs(f.Y-ys)<2.5)&C|((np.abs(q)<1.7)&(f.Y<ys))|((np.abs(r-a*.4)<1.6)&(f.Y>ys))|(rangs(f)&(f.Y<ys-20))
    for i in range(1,5): t=radians(36*i);b|=(np.abs(q*-sin(t)+(f.Y-ys)*cos(t))<1.5)&(r>a*.4)&(f.Y>ys)
    comps(f,O&~b,0);f.acc.append((C&(f.Y>ys+2.5)&(r<a*.4-1.6),2))
    O2=(np.abs(q)<a)&(f.Y>ys)&(r<a)|((f.Y<ys)&(f.Y>9)&(np.abs(q)<W/2-6));pann(f,O2,ys+5);cle(f,H-9,4);return f
def nouveau(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;O,ys,a=arcO(f,(W/2-6)*.78,p=2.);q=np.abs(f.x-W/2);b=np.zeros_like(O);yt=ys-10
    def tige(P,e):
        nonlocal b
        P=[np.array(p) for p in P]
        for p0,p1 in zip(P,P[1:]):
            ab=p1-p0;t=np.clip(((q-p0[0])*ab[0]+(f.Y-p0[1])*ab[1])/(ab@ab),0,1);b|=np.hypot(q-p0[0]-t*ab[0],f.Y-p0[1]-t*ab[1])<e
    t_=a*.34;tige([(t_,9),(t_,yt)],2.2);tige(bez((t_,yt),(t_,ys+a*.25),(a*.62,ys+a*.42),(a*.98,ys+a*.12),14),2.1);tige(bez((t_,yt),(t_,ys+a*.22),(a*.30,ys+a*.55),(0,ys+a*.80),14),2.1)
    tige(bez((0,yt+a*.02),(a*.12,ys+a*.02),(a*.16,ys+a*.18),(0,ys+a*.36),10),1.7);tige([(0,9),(0,yt)],1.6)
    for y in tr_h(h,yt): b|=np.abs(f.Y-y-7*np.cos(q/a*pi))<2
    comps(f,O&~b,3);pann(f,O,ys+4,rond=False);f.ligne=True;return f
def verriere(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;O=bar(f,4,W-4,9,H-4);yh=H-4-26;b=np.abs(f.Y-yh)<2;x=(f.x-4)%((W-8)/round((W-8)/18));g=(W-8)/round((W-8)/18);b|=((np.abs(x-g/2)>g/2-1.3)&(f.Y<yh));b|=rangs(f,32,2.6,yh-10)
    G2=(W-8)/max(1,round((W-8)/26));xx_=(f.x-4)%G2-G2/2;b|=(f.Y>yh)&((np.abs(np.hypot(xx_,f.Y-yh-13)-min(G2/2,13)+1)<1.3)|(np.abs(np.abs(xx_)-G2/2)<1.4));comps(f,O&~b,0,mini=30);f.pan=None;return f
def mauresque(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;q=np.abs(f.x-W/2);a=W/2-7;cy=H-9-a;O=((q<a*.86)&(f.Y<cy-a*.4)|(np.hypot(q,f.Y-cy)<a*.80))&(f.Y>9)
    for i in range(9): t=radians(-24+28.5*i);O|=np.hypot(f.x-W/2-a*.80*cos(t),f.Y-cy-a*.80*sin(t))<a*.205
    n=2 if w<5 else 3;m=a*.86;ep=6;g=(2*m-ep*(n-1))/n;I=np.zeros_like(O);yb_=cy-a*.62
    for i in range(n): c=W/2-m+g/2+i*(g+ep);R_=g/2;I|=(np.abs(f.x-c)<g/2*.99)&(f.Y<yb_-R_*.3)|(np.hypot(f.x-c,f.Y-yb_)<R_*1.0)|((np.abs(f.x-c)<R_*.72)&(f.Y>yb_)&(f.Y<yb_+R_*1.32-np.abs(f.x-c)*.9))
    I&=f.Y>9;T=np.zeros_like(O)
    for y in tr_h(h,yb_): T|=np.abs(f.Y-y)<3
    k=(edt(I|~O if 0 else ~I)<=5)&~I;G_=(I&O&(edt(O)>.5)&~T);H_=O&~I&~k&(f.Y>yb_)
    comps(f,G_,3);r=a*.30;cc=cy+a*.24;ro=np.hypot(f.x-W/2,f.Y-cc);f.quatre(W/2,cc,r,8 if w>3 else 4);comps(f,H_&(ro>r+4),0);pann(f,O,cy-a*.2);return f
def tudor(w,h):
    f=F_(w,h);f.acc=[];W,H=f.W,f.H;a=W/2-6;t=np.clip(np.abs(f.x-W/2)/a,0,1);ry=a*.52;ys=H-8-ry;O=(np.abs(f.x-W/2)<a)&(f.Y>9)&(f.Y<ys+ry*(.60*(1-t)+.40*np.sqrt(1-t**5)));n=max(2,round(w*.9));ep=5;g=(W-12-ep*(n-1)-0)/n;b=np.zeros_like(O)
    for i in range(1,n): b|=np.abs(f.x-(6+i*(g+ep)-ep/2))<ep/2
    yi=ys-16;tt=[yi]+tr_h(h,yi-20)
    for y in tt:
        b|=np.abs(f.Y-y)<2.5
    for i in range(n):
        c=6+i*(g+ep)+g/2
        for y in tt: u=np.abs(f.x-c)/(g/2);b|=(u<1.05)&(f.Y<y)&(f.Y>y-4-g*.42)&(f.Y>y-3-g*.42*np.clip(u,0,1)**2.6)
    comps(f,O&~b,3 if g>24 else 2);pann(f,O,ys+3);return f
ST=dict(gothique=gothique,croisee=croisee,cintre=cintre,anse=anse,meneaux=segment,rond=rond,serlienne=serlienne,nouveau=nouveau,verriere=verriere,mauresque=mauresque,tudor=tudor)
def parties(st,w,h,motif,pal):
    f=ST[st](w,h);f.lan=[l for l in f.lan if l[0].any()]
    k,part=ombres(f)
    if hasattr(f,'cle'):
        z=f.cle[0]&~f.verre;g=z&~np.roll(z,1,1);d=z&~np.roll(z,-1,1);k=np.where(z,1.08,k);k=np.where(g,1.38,k);k=np.where(d,.5,k);k=np.where(z&(np.roll(~z,1,0)),1.4,k);ec=~z&(np.roll(z,1,1));k=np.where(ec&~f.verre,.5,k);part[z]=0
    v=verre(f,motif,pal)
    if hasattr(f,'fil'): v[f.fil]=PLOMB
    return f,k,part,v
def image(st,w,h,motif='Losanges',pal='Ambre et bleu',mat=B):
    f,k,part,v=parties(st,w,h,motif,pal);t=[T_(m or mat[0]) for m in mat];A=[q[f.yy%q.shape[0],f.xx%q.shape[1]] for q in t]
    b=np.where((part==1)[...,None],A[1],np.where((part==2)[...,None],A[2],A[0]))*k[...,None];return Image.fromarray(np.clip(np.where(f.verre[...,None],v,b),0,255).astype('uint8'))
def rangee(t,s,l,LW):
    P_=[(n,image(*a)) for n,a in l];hm=max(p.height for _,p in P_)*s;im=Image.new('RGB',(LW,hm+100),(204,201,192));d=ImageDraw.Draw(im);d.rectangle((0,0,LW,44),fill=(29,28,27));d.text((14,9),t,font=ft(24),fill=(236,232,220));g=(LW-sum(p.width*s for _,p in P_))/(len(P_)+1);x=g
    for n,p in P_: q=p.resize((p.width*s,p.height*s),0);im.paste(q,(int(x),56+hm-q.height));d.text((x+q.width/2,64+hm),n,font=ft(22),fill=(30,28,26),anchor='ma');x+=q.width+g
    return im
def colle(I,out):
    W_=Image.new('RGB',(I[0].width,sum(i.height for i in I)));y=0
    for i in I: W_.paste(i,(0,y));y+=i.height
    W_.save(out)
def styles():
    L=2160;colle([rangee('CLASSIQUES',3,[('1. Croisée à petits-bois',('croisee',4,6,'Clair','Tout clair',BC)),('2. Plein cintre',('cintre',4,6,'Clair','Ambre et bleu',BL)),('3. Anse de panier',('anse',4,6,'Clair','Tout clair',BLEU)),('4. Serlienne',('serlienne',7,6,'Clair','Ambre et bleu',GR))],L),
    rangee('CHÂTEAU ET FANTAISIE',3,[('5. Meneaux Renaissance',('meneaux',3,6,'Losanges','Ambre et bleu',BL)),('6. Art nouveau',('nouveau',5,6,'Vagues','Vert et or',NO)),('7. Mauresque',('mauresque',5,6,'Étoiles','Bleu profond',GR)),('8. Tudor',('tudor',5,5,'Cives','Ambre et bleu',B))],L),
    rangee('ATELIER ET PETITS JOURS',3,[('9. Verrière en fer',('verriere',6,5,'Clair','Tout clair',FE)),('10. Œil-de-bœuf',('rond',3,3,'','Ambre et bleu',BL)),('10. en grand',('rond',5,5,'','Rose et prune',NO)),('10. en ovale',('rond',3,5,'','Vert et or',B))],L)],'fenetres-styles.png')
def tailles():
    colle([rangee('LE MÊME DESSIN, DE 5 À 20 BLOCS DE HAUT',2,[('3×5',('gothique',3,5)),('3×9',('gothique',3,9)),('5×20',('gothique',5,20,'Vagues','Ambre et bleu',BL)),('4×20',('cintre',4,20,'Clair','Ambre et bleu',BL)),('5×20',('nouveau',5,20,'Vagues','Vert et or',NO)),('3×14',('croisee',3,14,'Clair','Tout clair',BC)),('5×12',('mauresque',5,12,'Étoiles','Bleu profond',GR))],2160),
    rangee('EN LARGEUR',2,[('gothique 7×10',('gothique',7,10,'Losanges','Feu',B)),('Tudor 9×6',('tudor',9,6,'Fuseaux','Bleu profond',GR)),('verrière 14×5',('verriere',14,5,'Clair','Tout clair',FE))],2160)],'fenetres-tailles.png')
def verif():
    import hashlib
    for st,w,mo in(('gothique',3,'Losanges'),('gothique',5,'Vagues'),('gothique',3,'Cives'),('gothique',3,'Carreaux'),('gothique',3,'Étoiles'),('gothique',3,'Fuseaux'),('croisee',3,'Clair'),('cintre',4,'Clair'),('anse',4,'Clair'),('meneaux',3,'Losanges'),('nouveau',5,'Vagues'),('mauresque',5,'Étoiles'),('tudor',5,'Cives'),('verriere',4,'Clair'),('serlienne',7,'Clair')):
        S=set();N=[]
        for h in list(range(17,29))+list(range(29,37)):
            f,k,p,v=parties(st,w,h,mo,'Ambre et bleu');k=np.round(np.where(f.verre,0,k),2);q=np.where(f.verre[...,None],np.round(v),0)
            for i in range(h):
                for j in range(w): c=(slice(i*32,i*32+32),slice(j*32,j*32+32));S.add(hashlib.md5((k[c]+0.).tobytes()+p[c].tobytes()+(q[c]+0.).tobytes()).digest())
            N.append(len(S))
        print(st,w,mo,N[0],N[11],N[-1],'STABLE' if N[-1]==N[11] else 'NON',flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]: globals()[a]()
