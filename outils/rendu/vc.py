from pc import *
import formes as Fo
from bruit import fbm,noise
B32=256
# ============ matieres
def ram(v,cs): 
    c=np.array([hx(q) for q in cs]);t=np.clip(v,0,.9999)*(len(cs)-1);i=t.astype(int);f=(t-i)[...,None];return c[i]*(1-f)+c[i+1]*f
def vieux(seed,cs,veines=.5):
    a=fbm(seed,3,3,5);b=fbm(seed+9,5,4,4);y,x=np.mgrid[:256,:256];sh=((b-.5)*70).astype(int);w=a[(y+sh)%256,(x+sh.T)%256];g=noise(seed+3,64,64)
    l=np.abs(fbm(seed+20,3,5,4)[(y+sh)%256,(x-sh)%256]-.5);v=(w-w.min())/(np.ptp(w));v=v*.75+.12+(g-.5)*.10-np.clip(.012-l,0,1)*veines*22;return ram(v,cs)
tex('dalle',vieux(31,['#6f6054','#857466','#978676','#a89987','#b6a997']));tex('dalle2',vieux(77,['#65564b','#7a695c','#8c7a6b','#9c8b7a','#ab9c8a']))
tex('prune',vieux(55,['#3a2f2a','#483b34','#564840','#65554b','#746357'],.8));tex('ocre',vieux(91,['#8a6a42','#9c7b4f','#ad8c5d','#bb9b6c','#c8aa7c'],.7));tex('griot',vieux(13,['#3f221f','#502d28','#613932','#71463d','#82554a'],-1.0))
for k in('cadre','cadre_h','champ','creux','arete','arete_h'): tex('v_'+k,X.T[f'bois_brun_cire_{k}'])
tex('rose',vieux(61,['#553a31','#684a3e','#79594b','#896858','#987767'],.6))
def foncer(m,k):
    n=f'{m}*{k}'
    if n not in TX: TX[n]=np.clip(TX[m]*k,0,255).astype('uint8')
    return n
# ============ sols : marbre use, ton sur ton
def cases_hex(x,z):       # grands carres sur la pointe et hexagones allonges
    w,h,a,b=1.5,1.0,.60,.42;i=np.rint(x/w);j=np.rint(z/h);dx=np.abs(x-i*w);dz=np.abs(z-j*h);q=dx/a+dz/b;L=hypot(1/a,1/b);k=q<1
    c=np.where(k,i*31+j*7+900,np.floor(x/w)*57+np.floor(z/h)*13+77);e=np.abs(q-1)/L;e2=np.where(k,9,np.minimum(np.where(dx<1e9,dx,9)+np.where(dz<b,9,0),dz+np.where(dx<a,9,0)));return c,np.minimum(e,e2)
def cases_dalles(x,z,w=2.5,h=2.):
    i=np.floor(x/w);j=np.floor(z/h);return i*17+j*5+3,np.minimum(np.minimum(x-i*w,(i+1)*w-x),np.minimum(z-j*h,(j+1)*h-z))
def cases_grand(x,z): i=np.floor(x);j=np.floor(z);return i*17+j*5+3,np.minimum(np.minimum(x-i,i+1-x),np.minimum(z-j,j+1-z))
def peindre(w,h,fn,m,seed=1,joint=.030,ton=.055,x0=0,z0=0):
    N=32*4;z,x=np.mgrid[:h*N,:w*N];x=(x+.5)/N+x0;z=(z+.5)/N+z0;c,e=fn(x,z);r=np.random.default_rng(seed);dec=r.integers(0,256,(4096,2));to=1+r.normal(0,ton,4096);ci=(np.abs(c)*7919).astype(int)%4096
    X_=((x*32).astype(int)+dec[ci,0])%256;Z_=((z*32).astype(int)+dec[ci,1])%256;t=TX[m].astype('float32')[Z_,X_]*to[ci][...,None]
    s=1-.42*np.clip((joint/2-e)/.012+.5,0,1)+.07*np.clip(1-np.abs(e-joint*1.1)/.02,0,1);t=t*s[...,None];return t.reshape(h*32,4,w*32,4,3).mean((1,3))
def bande(l,seed=2,sens=0):    # une bande de frise de l blocs, posee en long
    N=32*4;z,x=np.mgrid[:N,:l*N];x=(x+.5)/N;t=(z+.5)/N;b=TX['prune'].astype('float32')[(t*32).astype(int)%256,(x*32).astype(int)%256];q=np.abs(t-.5)
    def hexa(a): f=np.abs((a%1)-.5);return np.clip((.5-f)*1.05,0,.235)
    li=np.zeros(x.shape)
    for d in(0,.5): h=hexa(x+d);f=np.abs(((x+d)%1)-.5);li=np.maximum(li,np.clip((.022-np.abs(q-h)*np.where(f>.28,.72,1))/.008,0,1)*(f<.5))
    o=np.hypot((np.abs((x%1)-.5))*1.0,q*1.15);li=np.maximum(li,np.clip((.018-np.abs(o-.115))/.008,0,1))
    ra=np.zeros(x.shape)
    for p in(.36,.44): ra=np.maximum(ra,np.clip((.013-np.abs(q-p))/.006,0,1))
    so=np.clip((q-.375)/.004,0,1)*np.clip((.43-q)/.004,0,1)
    col=np.array([128,112,84.]);cr=np.array([140,126,108.]);b=b*(1-.22*so[...,None]);b=b*(1-.75*li[...,None])+col*.75*li[...,None];b=b*(1-.6*ra[...,None])+cr*.6*ra[...,None]
    f=np.abs((x%1)-.5);dans=(q<hexa(x)-.02)&(o>.13);b=b*np.where(dans,1.10,1)[...,None];r=b.reshape(32,4,l*32,4,3).mean((1,3));return r
def coin():
    N=128;z,x=np.mgrid[:N,:N];x=(x+.5)/N;z=(z+.5)/N;b=TX['prune'].astype('float32')[(z*32).astype(int),(x*32).astype(int)];e=np.maximum(np.abs(x-.5),np.abs(z-.5));o=np.hypot(x-.5,z-.5);d=np.abs(x-.5)+np.abs(z-.5)
    li=np.maximum(np.clip((.018-np.abs(o-.2))/.008,0,1),np.clip((.018-np.abs(d-.33)*.7)/.008,0,1));ra=np.maximum(np.clip((.013-np.abs(e-.36))/.006,0,1),np.clip((.013-np.abs(e-.44))/.006,0,1))
    b=b*(1-.75*li[...,None])+np.array([128,112,84.])*.75*li[...,None];b=b*(1-.6*ra[...,None])+np.array([140,126,108.])*.6*ra[...,None];return b.reshape(32,4,32,4,3).mean((1,3))
def tapis(A,x,z,w,h,ins=True):
    """cadre de frise autour de grandes dalles"""
    if ins: A[z*32:(z+h)*32,x*32:(x+w)*32]=peindre(w,h,lambda a,b:cases_dalles(a-1,b-1,w-2,(h-2)/2),'dalle',5,.024,.03)
    b=bande(w);A[z*32:z*32+32,x*32:(x+w)*32]=b;A[(z+h-1)*32:(z+h)*32,x*32:(x+w)*32]=b[::-1];v=bande(h).transpose(1,0,2);A[z*32:(z+h)*32,x*32:x*32+32]=v;A[z*32:(z+h)*32,(x+w-1)*32:(x+w)*32]=v[:,::-1]
    for a in(x,x+w-1):
        for c in(z,z+h-1): A[c*32:c*32+32,a*32:a*32+32]=coin()
def user(A,seed=8):       # patine : grandes taches, et passage plus clair
    h,w=A.shape[:2];n=fbm(seed,3,3,5);m=fbm(seed+5,7,7,4);y=np.arange(h)%256;x=np.arange(w)%256;k=1-.26*np.clip((n[np.ix_(y,x)]-.55)*4,0,1)-.10*np.clip((m[np.ix_(y,x)]-.55)*5,0,1);return A*k[...,None]
def medal(A,x,z,w,h):
    N=128;yy,xx=np.mgrid[:h*N,:w*N];a=((xx+.5)/N-w/2)/(w/2);b=((yy+.5)/N-h/2)/(h/2);R=min(w,h)/2;e=(1-np.hypot(a,b))*R;l=2*round(pi*(w+h)/4-1);an=(np.arctan2(b,a)/(2*pi)+.5)*l
    L_=bande(l);sub=L_[np.clip((e*32).astype(int),0,31),(an*32).astype(int)%(l*32)];base=peindre(w,h,lambda p,q:(np.floor(p/(w/2))+np.floor(q/(h/2))*3+9,np.minimum(np.abs(p-w/2),np.abs(q-h/2))),'dalle',9,.024,.03).repeat(4,0).repeat(4,1)
    t=np.where(((e>=0)&(e<1))[...,None],sub,base);m=(e>=0)[...,None];T=A[z*32:(z+h)*32,x*32:(x+w)*32].repeat(4,0).repeat(4,1);r=np.where(m,t,T);A[z*32:(z+h)*32,x*32:(x+w)*32]=r.reshape(h*32,4,w*32,4,3).mean((1,3))
COIN=[False]
# ============ murs : blocs pleins, relief d'un pixel et demi au plus
class Bois: P,H,D,F,S='v_cadre','v_cadre_h','v_champ','or','v_creux'
def mat(p,d,f,s=None,h=None):
    class M: pass
    M.P=p;M.H=h or p;M.D=d;M.F=f;M.S=s or foncer(p,.5);return M
def cad(g,x0,y0,x1,y1,z,pr,centre): g.cadre(x0,y0,x1,y1,[(a/16,b/16,*m) for a,b,*m in pr],z,centre)
def m_panneau(g,x0,y0,x1,y1,z,M,l=2.5,filet=True):      # large bordure biseautee entre deux rainures
    p=[(0,0),(l,0,M.P)]+([(l+.1,.5,M.F),(l+.8,.5,M.F),(l+.9,-.9,M.F)] if filet else [(l,-.9,M.S)])+[(l+1.5,-.9,M.S),(l+1.5,-.1,M.S),(l+4.6,-.6,M.P),(l+4.6,-1.2,M.S),(l+5.2,-1.2,M.S),(l+5.2,-.5,M.S)]
    cad(g,x0,y0,x1,y1,z,p,M.D)
def m_incruste(g,x0,y0,x1,y1,z,M,l=3):                   # marbre a double filet affleurant, angles croises
    g.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),M.P);a=l/16;g.quad((x0+a,y0+a,z+.004),(x1-a,y0+a,z+.004),(x1-a,y1-a,z+.004),(x0+a,y1-a,z+.004),M.D)
    for d,e,m in((l-.1,.8,M.S),(l+1.6,.5,M.F)):
        d/=16;e/=16;r=.0 if m==M.S else -1.6/16
        for q in((x0+d+r,y0+d,x1-d-r,y0+d+e),(x0+d+r,y1-d-e,x1-d-r,y1-d),(x0+d,y0+d+r,x0+d+e,y1-d-r),(x1-d-e,y0+d+r,x1-d,y1-d-r)): g.quad((q[0],q[1],z+.008),(q[2],q[1],z+.008),(q[2],q[3],z+.008),(q[0],q[3],z+.008),m)
def ban(g,x0,x1,y,z,pr,coin=False):      # bandes horizontales : (hauteur, saillie, matiere)
    for a,b in zip(pr,pr[1:]):
        w=hypot(a[0]-b[0],a[1]-b[1])/16;L=int(ceil(x1-x0))
        if COIN[0]:
            e,f=a[1]/16,b[1]/16;g.quad((x0-e,y+a[0]/16,z+e),(x1+e,y+a[0]/16,z+e),(x1+f,y+b[0]/16,z+f),(x0-f,y+b[0]/16,z+f),b[2]);continue
        for i in range(L): u0,u1=x0+i,min(x1,x0+i+1);g.quad((u0,y+a[0]/16,z+a[1]/16),(u1,y+a[0]/16,z+a[1]/16),(u1,y+b[0]/16,z+b[1]/16),(u0,y+b[0]/16,z+b[1]/16),b[2],[(u0,1-a[0]/16),(u1,1-a[0]/16),(u1,1-b[0]/16),(u0,1-b[0]/16)])
def m_plinthe(g,x0,x1,y,z,M): ban(g,x0,x1,y,z,[(0,1.4),(8,1.4,M.H),(8.4,1.0,M.H),(8.6,1.0,M.F),(9.4,1.0,M.F),(9.6,.4,M.H),(11,.0,M.H),(11.2,-.6,M.S),(12,-.6,M.S),(12,0,M.S),(16,0,M.H)])
def m_cimaise(g,x0,x1,y,z,M): ban(g,x0,x1,y,z,[(0,0),(1.4,0,M.H),(1.4,-.7,M.S),(2.2,-.7,M.S),(2.2,.3,M.S),(2.4,.8,M.F),(3.1,.8,M.F),(3.4,.2,M.F),(4.2,-.3,M.H),(10.6,-.3,M.D),(11,.4,M.H),(11.2,.9,M.F),(11.9,.9,M.F),(12.2,.5,M.F),(13.2,1.5,M.H),(15.2,1.5,M.H),(16,.8,M.H)])
def m_corniche(g,x0,x1,y,z,M,l='den'):
    ban(g,x0,x1,y,z,[(0,0),(1.6,0,M.H),(1.8,.6,M.F),(2.5,.6,M.F),(2.7,-.4,M.S),(6.4,-.4,M.D),(6.6,.8,M.H),(8,1.0,M.H),(8.3,1.4,M.F),(9,1.4,M.F),(9.4,1.2,M.H),(11.4,2.0,M.H),(12.4,2.4,M.H),(16,2.4,M.H)])
    n=int((x1-x0)*4)
    for i in range(n): a=x0+(i+.25)/n*(x1-x0);g.box(a,y+2.9/16,z-.3/16,a+.125,y+6.5/16,z+.9/16,M.P)
def m_pilastre(g,x,y0,h,z,M):
    ch=.5;xx=x+.5;g.quad((x,y0,z-.4/16),(x+1,y0,z-.4/16),(x+1,y0+h,z-.4/16),(x,y0+h,z-.4/16),M.S)
    def v_(a,b,e,m):
        for j in range(int(h)): g.box(xx+a/16,y0+j,z-.4/16,xx+b/16,y0+j+1,z+e/16,m)
    v_(-6,-4.2,1.4,M.P);v_(4.2,6,1.4,M.P);v_(-4.2,-3.6,1.1,M.F);v_(3.6,4.2,1.1,M.F);v_(-2.7,-1.5,1.2,M.P);v_(-.6,.6,1.2,M.P);v_(1.5,2.7,1.2,M.P);v_(-3.6,3.6,.5,M.S)
    def bl(y,l): 
        for (a,b,w,e,m) in l: g.box(xx-w/16,y+a/16,z-.4/16,xx+w/16,y+b/16,z+e/16,m)
    bl(y0,[(0,7,7.6,2.2,M.H),(7,7.8,7.2,1.9,M.F),(7.8,10,6.8,1.7,M.H)]);y=y0+h-1
    bl(y,[(1,1.8,6.6,1.8,M.F),(1.8,11.6,6.4,1.6,M.P),(11.6,12.4,6.8,1.9,M.F),(12.4,16,7.6,2.3,M.H)]);cad(g,xx-4.6/16,y+2.2/16,xx+4.6/16,y+11.2/16,z+1.62/16,[(0,0),(.1,.5,M.F),(.8,.5,M.F),(.9,-.5,M.S),(2,-.5,M.S)],M.D);g.tour_(xx,0,[],M.F)
    with g.at(xx,y+6.7/16,z+1.1/16): 
        for a in range(8): 
            t0,t1=a*pi/4,(a+1)*pi/4
            for (r0,e0),(r1,e1) in(((2.1,0),(1.5,1.1)),((1.5,1.1),(0,1.6))): g.quad((cos(t0)*r0/16,sin(t0)*r0/16,e0/16),(cos(t1)*r0/16,sin(t1)*r0/16,e0/16),(cos(t1)*r1/16,sin(t1)*r1/16,e1/16),(cos(t0)*r1/16,sin(t0)*r1/16,e1/16),M.F)
def rib(g,p,l,h,z,M,fer=False):                          # nervure fine, avec son ombre de chaque cote
    g.sweep(p,[(-(l/2+.7)/16,.02/16),(-l/2/16,.02/16),(-l*.22/16,h/16),(l*.22/16,h/16),(l/2/16,.02/16),((l/2+.7)/16,.02/16)],[M.S,M.P,M.P,M.P,M.S,None],ferme=fer,bouts=False,plan=lambda u,v,w:(u,v,z+w))
_q=G.quad
def quad(s,a,b,c,d,m,uv=None):
    if m is not None: _q(s,a,b,c,d,m,uv)
G.quad=quad
def m_gothique(g,x0,n,y0,H,z,M):
    """travees d'un bloc : fut, tete trilobee, puis bulbes entrelaces"""
    for i in range(n):
        for j in range(int(H)): g.quad((x0+i,y0+j,z),(x0+i+1,y0+j,z),(x0+i+1,y0+j+1,z),(x0+i,y0+j+1,z),M.D)
    yo=y0+H-1.95;t=y0+H-.10
    ban(g,x0,x0+n,y0,z,[(0,1.4),(2.6,1.4,M.H),(3,1.0,M.F),(3.6,1.0,M.F),(4,.02,M.S),(5,.02,M.S)]);ban(g,x0,x0+n,y0+H-1/16*2,z,[(0,.02),(.3,1.2,M.H),(2,1.4,M.H)])
    for i in range(n+1): rib(g,[(x0+i,y0+.2),(x0+i,yo+.1)],1.5,1.5,z,M)
    for i in range(n):
        a=x0+i;L=lambda pts:[(a+u,yo+v) for u,v in pts];R=lambda pts:[(a+1-u,yo+v) for u,v in pts]
        g1=bez((0,0),(0,.42),(.20,.62),(.5,.86),8);tr1=bez((.03,.02),(.06,.26),(.20,.34),(.30,.28),6);tr2_=bez((.30,.28),(.20,.46),(.34,.62),(.5,.66),6)
        for f in(L,R): rib(g,f(g1),1.5,1.5,z,M);rib(g,f(tr1),.9,1.0,z,M);rib(g,f(tr2_),.9,1.0,z,M)
        # bulbe : part de la pointe, s'ouvre jusqu'au voisin, se referme en accolade
        b1=bez((.5,.86),(.62,1.02),(1.0,1.04),(1.0,1.32),8);b2=bez((1.0,1.32),(1.0,1.58),(.62,1.60),(.5,t-yo),8)
        for f in(L,R): rib(g,f(b1),1.3,1.4,z,M);rib(g,f(b2),1.3,1.4,z,M)
        for (u,v,k) in((.5,.99,.06),(.5,1.34,.10)):
            for q in range(4): 
                t0,t1=q*pi/2,(q+1)*pi/2;g.quad((a+u+k*cos(t0),yo+v+k*1.3*sin(t0),z+.003),(a+u+k*cos(t1),yo+v+k*1.3*sin(t1),z+.003),(a+u,yo+v,z+.09),(a+u,yo+v,z+.09),M.F)
def m_lune(g,x0,y0,w,h,z,M):
    g.quad((x0,y0,z),(x0+w,y0,z),(x0+w,y0+h,z),(x0,y0+h,z),M.P);cx=x0+w/2;R=w/2-.12;ry=h-.24;yb=y0+.12
    def disque(r,k,m,e): 
        o=arc(cx,yb+k,r,pi,0,24,ry-(R-r)-k*.0)
        for a,b in zip(o,o[1:]): g.quad((a[0],yb+k,z+e),(b[0],yb+k,z+e),(b[0],max(b[1],yb+k),z+e),(a[0],max(a[1],yb+k),z+e),m)
    disque(R,0,M.S,.003);disque(R-.05,.05,M.P,.006);disque(R-.14,.14,M.F,.009);disque(R-.18,.18,M.P,.012);disque(R-.26,.26,M.D,.015)
B=Bois
