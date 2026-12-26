import numpy as np,cv2
from PIL import Image
E=10
class D:
    def __init__(s,w,h): s.w,s.h=w,h;s.a=np.zeros((h*E,w*E),np.uint8)
    def poly(s,p,v=255):
        p=np.asarray(p,float)*E
        for ox in(-s.w*E,0,s.w*E):
            for oy in(-s.h*E,0,s.h*E): cv2.fillPoly(s.a,[np.round((p+[ox,oy])*16).astype(np.int32)],int(v),cv2.LINE_AA,4)
def bez(P,n=40):
    P=np.asarray(P,float);t=np.linspace(0,1,n)[:,None]
    return (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
class M:
    """motif symetrique : tout est dessine a droite puis reflete"""
    def __init__(s,d,cx,cy,z=1,flip=1): s.d,s.cx,s.cy,s.z,s.f=d,cx,cy,z,flip
    def p(s,P,v=255):
        P=np.asarray(P,float)
        for m in(1,-1): s.d.poly(np.c_[s.cx+m*P[:,0]*s.z,s.cy+s.f*P[:,1]*s.z],v)
    def ruban(s,C,w,v=255,p=(.35,.9)):
        """trait galbe : fin au depart, plein au milieu, effile a la fin"""
        d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.c_[-d[:,1],d[:,0]];t=np.linspace(0,1,len(C))
        e=w/2*(p[0]+(1-p[0])*np.sin(np.pi*np.clip(t*1.0,0,1))**.8)*(1-t**6*p[1]);s.p(np.r_[C+n*e[:,None],(C-n*e[:,None])[::-1]],v)
    def arc(s,x,y,a,l,c,w,k=1.8,v=255,boule=1.,p=(.35,.9)):
        """feuille en crosse : la courbure se resserre vers le bout, qui finit en goutte"""
        t=np.linspace(0,1,44);an=a+c*t**k;C=np.c_[x+np.cumsum(np.cos(an))*l/44,y+np.cumsum(np.sin(an))*l/44];s.ruban(C,w,v,p)
        if boule: r=w*.36*boule;s.p([(C[-1,0]+np.cos(b)*r,C[-1,1]+np.sin(b)*r) for b in np.linspace(0,6.283,18)],v)
        return C,an
    def doigt(s,x,y,a,l,c,w,v,plus=0):
        """lobe en goutte recourbee, plein, bout rond"""
        t=np.linspace(0,1,26);an=a+c*t**1.3;C=np.c_[x+np.cumsum(np.cos(an))*l/26,y+np.cumsum(np.sin(an))*l/26]
        d=np.c_[np.cos(an),np.sin(an)];n=np.c_[-d[:,1],d[:,0]];e=(w/2*(.45+.55*np.sin(np.pi*np.clip(t*.80+.05,0,1)))*np.sqrt(np.clip(1-t**5,0,1))+plus)[:,None];s.p(np.r_[C+n*e,(C-n*e)[::-1]],v)
    def acanthe(s,x,y,a,l,c,w,lobes=4,L=.42,k=1.7):
        """feuille pleine : une main de lobes serres le long d'une nervure qui s'enroule"""
        t=np.linspace(0,1,44);an=a+c*t**k;C=np.c_[x+np.cumsum(np.cos(an))*l/44,y+np.cumsum(np.sin(an))*l/44];sg=np.sign(c)
        for q in range(lobes):
            u=.10+.66*q/max(1,lobes-1);i=int(u*43);m=.62+.38*np.sin(np.pi*(.15+.75*u));g=(C[i,0],C[i,1],an[i]-sg*.50,l*L*m,sg*1.55,w*m)
            s.doigt(*g,0,.62);s.doigt(*g,255)
            if q%2==0 and l>18:
                g=(C[i,0],C[i,1],an[i]+sg*.55,l*L*.55*m,sg*1.2,w*.7*m);s.doigt(*g,0,.5);s.doigt(*g,235)
        i=30;g=(C[i,0],C[i,1],an[i],l*.42,sg*2.2,w*.95);s.doigt(*g,0,.62);s.doigt(*g,255)
        s.ruban(C[:34],w*.62,255,(.7,.3));l>18 and s.ruban(C[2:30],.62,60);return C,an
def pt(h,w,y0): return np.r_[bez([(0,y0),(w*1.25,y0-h*.18),(w*.75,y0-h*.62),(0,y0-h)]),[(0,y0)]]
def palmette(m):
    m.ruban(np.c_[np.zeros(20),np.linspace(8,44,20)],2.0,p=(.6,.6))
    m.acanthe(.8,38,-.75,15,2.3,4.0,2,.50);m.p(pt(-15,5.4,37));m.p(pt(-10,2.0,38.5),60)
    m.acanthe(1.0,25,-.30,24,2.5,5.0,4,.44)
    m.acanthe(.6,-23,-1.40,17,1.5,4.4,3,.50)
    m.acanthe(1.0,-13,-1.12,27,1.8,5.4,4,.46)
    m.acanthe(1.4,-3,-.80,35,2.2,6.0,5,.42)
    m.acanthe(1.4,8,-.38,36,2.6,6.0,5,.42)
    for h,w,y0,v in((39,10.2,15,0),(37,8.8,14,255),(28,6.8,14,40),(26,5.5,13.5,255),(16.5,3.4,13,40),(14.4,2.2,12.6,255)): m.p(pt(h,w,y0),v)
    for h,w,y0,v in((-13,8.0,12,0),(-11.6,6.6,13,255),(-7,2.4,13.8,40)): m.p(pt(h,w,y0),v)
def fleur(m,x,y,r,rot=0,n=6):
    """fleur ouverte : deux rangs de petales et un coeur"""
    c=[(x+np.cos(b)*r*1.12,y+np.sin(b)*r*1.12) for b in np.linspace(0,6.283,30)];m.p(c,0)
    for rr,o,v in((1.,0,215),(.66,np.pi/n,255)):
        for k in range(n):
            a=rot+o+k*2*np.pi/n
            m.doigt(x,y,a,r*rr,.0,r*.86*rr,0,.45);m.doigt(x,y,a,r*rr,.0,r*.86*rr,v)
    for q,v in((.30,0),(.20,255)): m.p([(x+np.cos(b)*r*q,y+np.sin(b)*r*q) for b in np.linspace(0,6.283,20)],v)
def guirlandes(d,W,H,A):
    """les cotes : une guirlande d'acanthe continue, feuilles serrees en chevron ; la tige disparait dessous"""
    f=lambda y:W/4-A*np.cos(2*np.pi*(y-H/4)/H)
    m=M(d,0,0,1);y=np.linspace(0,H,800);C=np.c_[f(y),y];q=np.gradient(C,axis=0);q/=np.linalg.norm(q,axis=1,keepdims=True);nn=np.c_[-q[:,1],q[:,0]]
    an=np.unwrap(np.arctan2(-q[:,1],-q[:,0]));n=24
    m.p(np.r_[C+nn*.9,(C-nn*.9)[::-1]],255)
    for k in range(n):                                  # du haut vers le bas : chaque feuille recouvre la precedente
        u=((k+.5)/n)%1;i=int(u*799);ph=abs(np.cos(2*np.pi*(u-.25)));sg=1 if k%2 else -1;l=17.5-4.5*ph
        t=np.linspace(0,1,44);a0,c0=an[i]+sg*.30,sg*1.75;e=a0+c0*t**1.7;X=np.c_[C[i,0]+np.cumsum(np.cos(e))*l/44,C[i,1]+np.cumsum(np.sin(e))*l/44]
        m.acanthe(C[i,0],C[i,1],a0,l,c0,4.9,3,.46)
    for u,r in((.0,7.6),(.5,7.6)):
        i=min(799,int(u*799))
        for g in(.9,2.24,-.9,-2.24): m.doigt(C[i,0]+np.cos(g)*5,C[i,1]+np.sin(g)*5,g,9,.5*np.sign(g),4.2,0,.5);m.doigt(C[i,0]+np.cos(g)*5,C[i,1]+np.sin(g)*5,g,9,.5*np.sign(g),4.2,235)
        fleur(m,C[i,0],C[i,1],r,.3)
def garnir(d,W,H):
    """petits brins feuillus dans chaque vide restant, des deux cotes de l'axe"""
    for _ in range(26):
        t=np.tile((cv2.resize(d.a,(W,H),interpolation=cv2.INTER_AREA)<60).astype(np.uint8),(3,3));e=cv2.distanceTransform(t,cv2.DIST_L2,5)[H:2*H,W:2*W].copy()
        i=int(e.argmax());y,x=divmod(i,W);r=e[y,x]
        if r<5.4: break
        r=min(r,9);xs=x if x<=W/2 else x-W;m=M(d,0,0,1);axe=min(abs(x),abs(x-W/2),abs(x-W))<1.6
        if axe:
            m=M(d,0 if min(x,W-x)<4 else W/2,0,1);fleur(m,0,y,r*.72,.0) if r>6.4 else m.p([(np.cos(b)*r*.36,y+np.sin(b)*r*.5) for b in np.linspace(0,6.283,20)],235);continue
        cote=1 if xs<W/4 else -1                     # brin courbe : deux feuilles et un bouton
        m.doigt(xs,y+r*.7,-1.57+cote*.75,r*1.35,-cote*1.5,r*.55,240);m.doigt(xs,y+r*.7,-1.57-cote*.85,r*1.0,cote*1.6,r*.45,225)
        m.p([(xs+np.cos(b)*r*.20,y+r*.75+np.sin(b)*r*.20) for b in np.linspace(0,6.283,16)],240)
def damas(W=128,H=192,z=.90):
    d=D(W,H);guirlandes(d,W,H,W*.105)
    for cx,cy in((W/2,H*.25),(0,H*.75)):
        palmette(M(d,cx,cy+1,z));f=M(d,cx,cy+H/2,1)
        # entre deux palmettes : une fleur dans l'etranglement, un brin fleuri au-dessus et au-dessous
        f.acanthe(.5,6,-.95,11,2.0,3.6,2,.55);fleur(f,0,0,6.2,0.);f.p(pt(-11,3.8,8))
        for yy,r in((-31,5.4),(33,4.6)):
            f.doigt(.5,yy+r*.7,.15,r*1.9,-1.3,r*.85,225);f.doigt(.5,yy+r*.8,1.0,r*1.3,-1.0,r*.7,225);fleur(f,0,yy,r,.0)
    return d
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def rendu(d,f0,f1,seed=1,niv=6):
    h=cv2.resize(d.a,(d.w,d.h),interpolation=cv2.INTER_AREA)/255.;h=np.round(np.clip((h-.10)/.75,0,1)*niv)/niv
    r=np.random.default_rng(seed);g=1+r.normal(0,.022,(d.h,d.w,1));tis=1+.025*((np.arange(d.w)%2)[None,:,None]-.5)
    return np.clip((hx(f0)*(1-h[...,None])+hx(f1)*h[...,None])*g*tis,0,255)
if __name__=='__main__':
    a=rendu(damas(),'#38222f','#5a3a50');Image.fromarray(np.tile(a,(2,2,1)).astype('uint8')).crop((0,0,256,288)).resize((1024,1152),0).save('/tmp/e/dam2.png')
