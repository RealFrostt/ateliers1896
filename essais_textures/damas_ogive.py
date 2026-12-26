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
def lianes(d,W,H,A,n=9):
    """deux tiges ondulees et continues : elles dessinent l'ogive autour des palmettes"""
    f=lambda y:W/4-A*np.cos(2*np.pi*(y-H/4)/H)-A*.10*np.cos(6*np.pi*(y-H/4)/H)
    m=M(d,0,0,1);y=np.linspace(0,H,400);C=np.c_[f(y),y]
    q=np.gradient(C,axis=0);q/=np.linalg.norm(q,axis=1,keepdims=True);nn=np.c_[-q[:,1],q[:,0]]
    an=np.arctan2(-q[:,1],-q[:,0]);an=np.unwrap(an)           # on remonte : les feuilles poussent vers le haut
    # feuilles seulement la ou le fond est vide : sur les pentes, jamais face aux palmettes
    for yy,sg,l in((.605,1,17),(.515,-1,24),(.425,1,19),(.105,-1,17),(.015,1,24),(.925,-1,19)):
        i=int(yy*399);m.acanthe(C[i,0],C[i,1],an[i]+sg*.42,l,sg*2.0,4.6,3,.48)
    m.p(np.r_[C+nn*.95,(C-nn*.95)[::-1]],255)
def damas(W=128,H=192,z=1.0):
    d=D(W,H);lianes(d,W,H,W*.128)
    for cx,cy in((W/2,H*.25),(0,H*.75)):
        palmette(M(d,cx,cy-4,z))
        f=M(d,cx,cy+H/2-6,1)                      # petit fleuron dans l'etranglement
        f.acanthe(.5,5,-1.15,9,1.9,3.4,2,.55);f.p(pt(15,4.6,6));f.p(pt(9,1.7,4.5),60);f.p(pt(-9,3.0,6.5))
    return d
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
def rendu(d,f0,f1,seed=1,niv=6):
    h=cv2.resize(d.a,(d.w,d.h),interpolation=cv2.INTER_AREA)/255.;h=np.round(np.clip((h-.10)/.75,0,1)*niv)/niv
    r=np.random.default_rng(seed);g=1+r.normal(0,.022,(d.h,d.w,1));tis=1+.025*((np.arange(d.w)%2)[None,:,None]-.5)
    return np.clip((hx(f0)*(1-h[...,None])+hx(f1)*h[...,None])*g*tis,0,255)
if __name__=='__main__':
    a=rendu(damas(),'#1b3a49','#4f6f78');Image.fromarray(np.tile(a,(2,2,1)).astype('uint8')).crop((0,0,256,288)).resize((1024,1152),0).save('/tmp/e/dam.png')
