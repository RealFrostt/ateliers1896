"""claire-voie, pics et crete en panneaux plats : une image par face, comme une vitre du jeu"""
from nv import *
from peintre import bez as bzz, dist as dd
from PIL import Image,ImageDraw
n=32;from PIL import ImageFont;P_=lambda k:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",k)
class Pan:
    def __init__(s,w,h,T1='t_p',T2='ore'):
        s.w,s.h=w,h;y,x=np.mgrid[:h*n,:w*n];s.X=(x+.5)/n;s.Y=h-(y+.5)/n;s.Q=np.stack([s.X,s.Y],-1);s.k=np.zeros(s.X.shape);s.g=np.zeros(s.X.shape,bool)
        s.b=[TX[t].astype(float)[y%256,x%256] for t in(T1,T2)]
    def trait(s,C,r,or_=0,ombre=1):
        """un jonc : clair en haut a gauche, sombre en bas a droite. r en pixels"""
        C=np.array(C,float);d=np.full(s.X.shape,9.);u=np.zeros(s.X.shape)
        for a,b in zip(C,C[1:]):
            ab=b-a;t=np.clip(((s.Q-a)@ab)/max(1e-9,ab@ab),0,1);q=s.Q-(a+t[...,None]*ab);l=np.hypot(q[...,0],q[...,1]);m=l<d;d=np.where(m,l,d);u=np.where(m,(-q[...,0]*.75+q[...,1]*.65)*n/r,u)
        M=d*n<r;s.pose(M,np.where(u>.45,1.28,np.where(u>.05,1.08,np.where(u>-.4,.84,.56))),or_,ombre)
    def pose(s,M,k,or_=0,ombre=1):
        if ombre:   # ombre portee sur ce qui est derriere
            for q,v in((1,.55),(2,.78)):
                O=np.vstack([M[:1].repeat(q,0),M[:-q]])&~M;s.k=np.where(O,s.k*v,s.k)
        s.k=np.where(M,k,s.k);s.g=np.where(M,bool(or_),s.g)
    def tour(s,cx,y,prof,or_=0):
        """piece tournee vue de face : (hauteur, demi-largeur) en pixels, a partir de y"""
        p=np.array(prof,float);v=(s.Y-y)*n;r=np.interp(v,p[:,0],p[:,1],left=0,right=0);u=(s.X-cx)*n;M=(np.abs(u)<r)&(v>=p[0,0])&(v<=p[-1,0]);q=u/np.maximum(r,.01)
        pente=np.interp(v+.6,p[:,0],p[:,1])-np.interp(v-.6,p[:,0],p[:,1]);k=np.where(q<-.55,.98,np.where(q<-.1,1.26,np.where(q<.4,1.,np.where(q<.75,.76,.54))));k=k*np.where(pente<-.35,1.12,np.where(pente>.35,.72,1));s.pose(M,k,or_)
    def boite(s,x0,y0,x1,y1,or_=0):
        M=(s.X>x0)&(s.X<x1)&(s.Y>y0)&(s.Y<y1);s.pose(M,np.where(s.Y>y1-1.2/n,1.28,np.where(s.Y<y0+1.2/n,.52,.92)),or_)
    def fini(s): return np.clip(np.where(s.g[...,None],s.b[1],s.b[0])*s.k[...,None],0,255).astype('uint8'),s.k>0
def claire(w,h):
    p=Pan(w,h);yo=h-1.02
    for i in range(-1,w+1):
        f=lambda c:np.stack([c[:,0]+i,c[:,1]+yo],1)
        for m in(0,1):
            g=(lambda c:np.stack([1-c[:,0],c[:,1]],1)) if m else (lambda c:c)
            p.trait(f(g(bzz((.30,.36,.17,.50,.30,.72,.5,.74)))),2.0);p.trait(f(g(bzz((.02,.10,.06,.36,.18,.42,.30,.36)))),2.0)
        for m in(0,1):
            g=(lambda c:np.stack([1-c[:,0],c[:,1]],1)) if m else (lambda c:c)
            p.trait(f(g(bzz((0,.0,0,.42,.16,.74,.5,.95)))),3.0)
    for i in range(w+1):
        p.tour(i,0,[(0,2.6),((h-.0)*n,2.6)]);p.tour(i,0,[(0,5.4),(4,5.4),(5,4),(7,3.4)]);p.tour(i,.32,[(0,3),(1,4.6),(4,4.6),(5,3)],1);p.tour(i,yo-.06,[(0,3),(1,4.4),(3.6,4.4),(5,3)],1)
    return p.fini()
EP=[(0,1.4),(1,2.4),(3,3.4),(5,3.2),(7,1.8),(8.4,1.2),(9.6,2.2),(11,1.8),(13,.9),(16,.45)]
def pics(w):
    p=Pan(w,1)
    for i in range(w*2):
        c=i/2+.25;p.tour(c,0,[(0,1.7),(15,1.7)]);p.tour(c,.36,EP,1)
    p.boite(0,.02,w,.10);p.boite(0,.26,w,.35)
    return p.fini()
def crete(w):
    p=Pan(w,1);L=.5
    for i in range(-1,2*w+1):
        for m in(0,1): p.trait([((i+(1-a if m else a))*L,b*.52+.12) for a,b in bzz((0,0,0,.6,.25,.9,.5,1))],2.0)
    for i in range(2*w+1): p.tour(i*L,.10,[(0,1.6),(11,1.6)]);p.tour(i*L,.40,EP,1)
    p.boite(0,.0,w,.12);return p.fini()
def frise(w):
    p=Pan(w,1)
    for i in range(2*w): p.trait([((i+.5)*.5+.215*cos(a),.46+.29*sin(a)) for a in np.linspace(0,2*pi,30)],2.2,1);p.trait([((i+.5)*.5+.09*cos(a),.46+.12*sin(a)) for a in np.linspace(0,2*pi,16)],1.2,1)
    p.boite(0,0,w,.14);p.boite(0,.78,w,1.);return p.fini()
NB=[0]
def panneau(g,im,x,y,z,ep=1/16):
    """rendu : une face devant, une derriere. Dans le jeu : 2 faces par bloc, l'image a des trous"""
    a,m=im;nm=f'pan{len(TX)}';TX[nm]=a;H,W=m.shape;NB[0]+=2*(H//n)*(W//n)
    for j in range(H):
        i=0
        while i<W:
            if m[j,i]:
                e=i
                while e<W and m[j,e]:e+=1
                q=[(x+i/n,y+(H-j)/n),(x+e/n,y+(H-j)/n),(x+e/n,y+(H-j-1)/n),(x+i/n,y+(H-j-1)/n)];uv=[(i/n,j/n),(e/n,j/n),(e/n,(j+1)/n),(i/n,(j+1)/n)]
                g.quad(*[(a_,b_,z) for a_,b_ in q],nm,uv);i=e
            else: i+=1
def scene(deux,out):
    w=Nv();g=w.g;sol(w,-1,-1,13,6);g.box(-1,0,-1.2,13,7,-1,'papier_ovale_vert')
    if not deux:
        for x in range(6):
            for y in range(4): w.p('CLAUSTRA',x,y,0,T)
            w.p('FRISE_CERCLES',x,4,0,T);w.p('EPIS' if x<3 else 'CRETE',x,5,0,T)
    else:
        panneau(g,claire(6,4),0,0,.5);panneau(g,frise(6),0,4,.5);panneau(g,pics(3),0,5,.5);panneau(g,crete(3),3,5,.5)
    # le meme decor colle au mur, sans pied : des meubles prennent la place du bas
    if deux: panneau(g,claire(4,4),7.5,0,-.93)
    else:
        v=Nv();v.g=g
        for x in range(4):
            for y in range(4): v.p('CLAUSTRA',x,y,0,T,0,2)
        n0=len(g.t);v.emet();g.t[n0:]=[tuple(c+(7.5 if i in(0,3,6) else -1 if i in(2,5,8) else 0) if i<9 else c for i,c in enumerate(t)) for t in g.t[n0:]]
    g.box(8.6,.0,-.7,10.4,.85,.1,'v_champ');g.box(8.5,.85,-.75,10.5,1,.15,'v_cadre')
    w.rendu(out,(5.9,2.5,9.6),(5.9,2.75,0),50,1500,900,sun=(-.5,.55,.7),sI=.4,amb=.95,aod=.8,ss=3)
if __name__=='__main__':
    scene(0,'pl0.png');scene(1,'pl1.png');print('faces en 2D (bloc par bloc)',NB[0])
    a,b=[Image.open(f'pl{k}.png') for k in(0,1)];W=Image.new('RGB',(1500,1920),(30,28,26));d=ImageDraw.Draw(W)
    for k,(i,t) in enumerate(((a,'AVANT (0.12.0) : tout en 3D'),(b,"PROPOSITION : panneaux plats, comme une vitre"))): W.paste(i,(0,k*960+56));d.text((16,k*960+12),t,font=P_(28),fill=(235,228,214))
    W.save('pl.png')
