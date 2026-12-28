"""Deux meubles cote a cote n'en font qu'un : le dessin s'elargit jusqu'au voisin, colonnes comprises. Aucun panneau invente.
Tout est compte en pixels depuis le bord rattache (0), K : plan qui ne bouge pas."""
import numpy as np,forme
from raccords import normale,region
# jeter : (x0,x1,y0,y1) disparait ; bord : (y0,y1,x) le dessin est rogne la ; ferme : intervalles qui gardent leur largeur ; copie : (x0,x1,y0,y1, vers x0,x1)
R=dict(
 bureau_ministre=dict(jeter=[(-1,10.3,-1,14.45)],copie=[(9.3,22.7,11.5,14.5,0,9.6)],dessus=5),
 bureau_cuir=dict(jeter=[(-1,4.6,-1,11.65)],bord=[(4,5.6,5)],dessus=5),
 bureau_simple=dict(jeter=[(-1,4.4,-1,11.75),(-1,2.5,-1,14.4)],bord=[(3.5,5.5,5),(11.6,14.45,2.9)],dessus=2.5),
 bureau_arcades=dict(jeter=[(-1,4.45,-1,13.1)],ancien=[(1.3,13.05,3.65,3.54)],dessus=2.5),
 bureau_gothique=dict(ferme=[(0,3.5),(8.2,11)],fixe=38.75,dessus=2.5),
 armoire_gothique=dict(jeter=[(-1,4.2,39.3,60)],ferme=[(0,4.6)],fixe=39.55,dessus=2.5),
 buffet_gothique=dict(jeter=[(-1,3.75,35.35,60),(-1,3.4,-1,2.35)],bord=[(-1,2.45,3.5)],ferme=[(0,3.1)],ancien=[(36.3,36.7,6.4,3.2)],double=[(4,5.6,37,38,3.2)],fixe=36.3,dessus=2.5),
 cabinet_gothique=dict(jeter=[(-1,3.75,43.85,60),(-1,3.4,-1,2.35)],bord=[(-1,2.45,3.5)],ferme=[(0,3.1),(5.5,16)],ancien=[(44.6,45.2,6.4,3.2)],double=[(4,5.6,45.5,46.5,3.2)],fixe=44.6,dessus=2.5),
 commode=dict(ferme=[(0,3.45)],dessus=2.5),commode_simple=dict(dessus=2),armoire_simple=dict(dessus=2),
 vitrine_plate=dict(jeter=[(-1,1.8,10.95,18.35)],propre=[(10.95,18.2)],dessus=2.5),
 console=dict(jeter=[(-1,5.6,-1,10.48)],deplie=1,dessus=2.5),vitrine=dict(reflet=(9.9,16),dessus=3,propre=[(-1,60)],fixe=39.25,jeter=[(-1,4.9,39.1,60)]),
 lit_simple=dict(jeter=[(-4,1.95,-1,60)],K=14.6,propre=[(-1,60)]),
 etagere_murale=dict(jeter=[(-1,1.7,-1,60)]),table_ronde=dict(ancien=[(12.65,99,10.5,3)],seul=12.65),table_basse=dict(ancien=[(0,99,10.5,3)]))
def _x(q): v=q[0]*16;return v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max()
def _dans(q,z): a,b,c,d=_x(q);return a>=z[0]-.05 and b<=z[1]+.05 and c>=z[2]-.05 and d<=z[3]+.05
def _rogner(q,P):
    """coupe la face au plan x=P (px), garde ce qui est au-dela"""
    v=q[0];x=v[:,0]*16
    if x.min()>=P-1e-3: return q
    A,C=forme.axes(q,0)
    if A and C: return q
    e=v[1]-v[0] if A else v[3]-v[0];t=lambda y:(y/16-v[0][0])/e[0];b=x.max();return forme.rebatir(q,0,[(t(P),t(b),P/16,b/16)])
def _carte(b,K,F):
    """x -> x' : b va en 0, K reste, les intervalles fermes gardent leur largeur"""
    P=sorted({b,K}|{min(max(p,b),K) for f in F for p in f});dur=lambda m:any(f[0]<=m<=f[1] for f in F);L=sum(q-p for p,q in zip(P,P[1:]) if not dur((p+q)/2));s=1+b/max(L,1e-6);X=[0.]
    for p,q in zip(P,P[1:]): X.append(X[-1]+(q-p)*(1 if dur((p+q)/2) else s))
    return lambda x:np.where(x>=K,x,np.interp(x,P,X))
def cote(i,Q,L,ref):
    """rattache le bord x=0 ; L : largeur du meuble en pixels"""
    r=R[i];K=r.get('K',L/2);o=[];ref=[_x(q) for q in ref if not any(_dans(q,z) for z in r.get('jeter',[]))]
    C=[]
    for x0,x1,y0,y1,a,b in r.get('copie',[]):
        for q in Q:
            if _dans(q,(x0,x1,y0,y1)): v=q[0].copy();v[:,0]=(a+(np.clip(v[:,0]*16,x0+.3,x1-.3)-x0-.3)*(b-a)/(x1-x0-.6))/16;C.append((v,*q[1:]))
    D=[(q[0]-[z[4]/16,0,0],*q[1:]) for z in r.get('double',[]) for q in Q if _dans(q,z)]
    Q=[q for q in Q if not any(_dans(q,z) for z in r.get('jeter',[]))]
    if r.get('deplie')==1:                                     # console bombee : la face du bout revient dans l'alignement
        N=[]
        for q in Q:
            v=q[0].copy();x=v[:,0]*16;z=v[:,2]*16
            if np.ptp(x)<.05 and x.max()<1: continue
            f=(x<1)&(z>3.9)&(z<5.2)&(np.ptp(v[:,1])>.01);v[f,2]-=2.05/16
            im=np.asarray(q[1])
            if np.ptp(v[:,1])<.01 and (region_alpha(q)): im=plein(q);q=(q[0],*im,*q[3:])
            N.append((v,*q[1:]))
        Q=N
    if 'reflet' in r: Q,g=refleter(Q,*r['reflet']);C+=g
    for q in Q:
        a,b,c,d=_x(q);y=(c+d)/2;anc=next((z for z in r.get('ancien',[]) if z[0]<=y<z[1]),None)
        if anc: o+=forme.etendre([q],0,anc[2],-1,0,anc[3]);continue
        if y>=r.get('fixe',99): o.append(q);continue
        if a>=K or 'reflet' in r and (c+d)>0 and q[0][:,2].max()*16<3.2 and np.ptp(q[0][:,1])>.01: o.append(q);continue
        bd=next((z[2] for z in r.get('bord',[]) if z[0]<=y<z[1]),None)
        if bd is None: bd=min([w[0] for w in ref if w[2]-.02<=y<=w[3]+.02 and w[0]<K]+[a])
        if any(z[0]<=y<z[1] for z in r.get('propre',[])) and b>=K-.1 and a<3: bd=max(bd,a)
        if 'dessus' in r and np.ptp(q[0][:,1])<.01 and b-a>6 and a<r['dessus']: bd=max(bd,r['dessus'])
        if b<=bd+.12: continue                                 # la joue du bout
        q=_rogner(q,bd);v=q[0].copy();v[:,0]=_carte(bd,K,r.get('ferme',[]))(v[:,0]*16)/16;o.append((v,*q[1:]))
    return o+C+D
def region_alpha(q): im=np.asarray(q[1]);x0,y0,x1,y1=region(im,q[2]);return (im[y0:y1,x0:x1,3]<128).any()
def plein(q):
    """bouche les coins coupes d'un dessus, du cote rattache"""
    import solide
    im=np.asarray(q[1]);h,w=im.shape[:2];x0,y0,x1,y1=region(im,np.asarray(q[2]));px=im[y0:y1,x0:x1].copy();uv=(np.asarray(q[2])*[w,h]-[x0,y0])/[x1-x0,y1-y0];H,W=px.shape[:2];yy,xx=np.mgrid[:H,:W];p=np.c_[(xx.ravel()+.5)/W,(yy.ravel()+.5)/H,np.ones(H*W)];A=np.linalg.lstsq(np.c_[uv,np.ones(4)],q[0][:,0]*16,rcond=None)[0];X=(p@A).reshape(H,W);f=solide.remplir(px);m=(px[...,3]<128)&(X<X.min()+np.ptp(X)/2);px[m]=f[m];return px,uv
def refleter(Q,a,b):
    """vitrine a pans coupes : au bord rattache, plus de pan ; la facade se prolonge, en reflet de sa travee"""
    o=[];g=[]
    for q in Q:
        x0,x1,y0,y1=_x(q);z0,z1=q[0][:,2].min()*16,q[0][:,2].max()*16;plat=np.ptp(q[0][:,1])<.01
        if not plat and z1<7.9 and (x1<=5.2 or x1<=6.6 and x1-x0>2): continue                    # pan coupe et pilier d'angle
        if not plat and x1<=7.05 and x1-x0>3.5 and z1-z0>3: continue    # verre interieur du pan
        if not plat and x1<2.3: continue                               # joue
        if plat and x1<=7.6 and x1-x0<4 and z1<8 and x0<5.3: continue
        if plat and region_alpha(q) and x1-x0>8: q=(q[0],*plein(q),*q[3:])
        if not plat and z0>2.7 and x0<2.2 and x1>10: o.append(q);continue
        o.append(q)
        if z1<3.2 and x1<=b+.1 and x1>a+.2 and not plat and y1<41.3:
            w=_rogner(q,a) if x0<a else q
            if _x(w)[0]<a-.05: continue
            v=w[0].copy();v[:,0]=(b-v[:,0]*16)/16;g.append((v[::-1].copy(),w[1],np.asarray(w[2])[::-1].copy(),*w[3:]))
    return o,g
def raccorder(i,larg,Q,c,ref=None):
    """c : -1 vers x=0, 1 vers x=largeur ; ref : le meuble entier, si Q n'en est qu'une partie"""
    L=16*larg;ref=Q if ref is None else ref
    return cote(i,Q,L,ref) if c<0 else retourne(cote(i,retourne(Q,L),L,retourne(ref,L)),L)
def retourne(Q,L):
    """symetrie : le sens des points s'inverse pour garder l'endroit"""
    return [((q[0]*[-1,1,1]+[L/16,0,0])[::-1].copy(),q[1],np.asarray(q[2])[::-1].copy(),*q[3:]) for q in Q]
