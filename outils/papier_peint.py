"""Damas aux roses, dessine pour le mod. Motif de 8 x 8 blocs, en quinconce."""
import numpy as np,cv2
K=8;N=256;S=N*K
# deux calques : H = hauteur du dessin (0 fond, 1 plein), dessine en 3x3 pour que le bord se raccorde
H=np.zeros((S,S),np.uint8)
def poly(P,v):
    P=np.asarray(P)
    for ox in(-S,0,S):
        for oy in(-S,0,S):
            q=P+[ox,oy]
            if q[:,0].max()<0 or q[:,0].min()>S or q[:,1].max()<0 or q[:,1].min()>S: continue
            cv2.fillPoly(H,[np.round(q*16).astype(np.int32)],int(v),cv2.LINE_AA,4)
def ligne(P,e,v):
    P=np.asarray(P)
    for ox in(-S,0,S):
        for oy in(-S,0,S): cv2.polylines(H,[np.round((P+[ox,oy])*16).astype(np.int32)],False,int(v),int(e),cv2.LINE_AA,4)
def corne(x,y,a,l,w,c,n=26):
    """feuille en corne : part en (x,y) dans la direction a, se courbe de c radians, largeur w"""
    t=np.linspace(0,1,n);an=a+c*t**2.1;d=l/n;px=x+np.cumsum(np.cos(an))*d;py=y+np.cumsum(np.sin(an))*d
    pr=w*(np.clip(t*3.2+.25,0,1))*(1-t**2.6)**.75+w*.10*(t<.97);nx,ny=-np.sin(an),np.cos(an)
    G=np.c_[px+nx*pr,py+ny*pr];D=np.c_[px-nx*pr,py-ny*pr];C=np.c_[px,py]
    return G,D,C
def feuille(x,y,a,l,w,c,fonce=70):
    G,D,C=corne(x,y,a,l,w,c);poly(np.r_[G,D[::-1]],255 if fonce<200 else 170)
    e=max(3,int(w*.16));ligne(np.r_[G,D[::-1],G[:1]],e+3,0);ligne(C[2:-4],e+1,120)
    return C[-1]
def spirale(x,y,a,l,c,serre=2.2,n=150):
    t=np.linspace(0,1,n);an=a+c*t**serre;d=l/n
    return np.c_[x+np.cumsum(np.cos(an))*d,y+np.cumsum(np.sin(an))*d],an
def acanthe(x,y,a,l,c,ep=26,nb=11,serre=2.0,lf=.30):
    """tige qui s'enroule, garnie de feuilles d'acanthe des deux cotes"""
    P,an=spirale(x,y,a,l,c,serre);n=len(P);sg=np.sign(c)
    for k in range(nb,-1,-1):
        q=.03+.80*k/nb;i=int(q*(n-1));ta=np.sin(np.pi*min(1,q*.72+.24))**.9
        L=l*lf*ta;px,py=P[i];alt=1 if k%2 else .80
        feuille(px,py,an[i]-sg*.16,L*alt,L*.17,-sg*2.7)
        if k%2==0: feuille(px,py,an[i]+sg*.20,L*.60,L*.135,sg*2.5)
    e=ep*(1-np.linspace(0,1,n)*.70);nx,ny=-np.sin(an),np.cos(an)
    G=P+np.c_[nx*e,ny*e]*.5;D=P-np.c_[nx*e,ny*e]*.5
    ligne(np.r_[G,D[::-1],G[:1]],8,0);poly(np.r_[G,D[::-1]],255);ligne(P[4:-10],4,135)
    x,y=P[-1];r=ep*.75
    for rr,v in((r+5,0),(r,255),(r*.45,110)): poly([(x+np.cos(q)*rr,y+np.sin(q)*rr) for q in np.linspace(0,6.283,30)],v)
    return P
def rose(x,y,r,rot=0):
    f=lambda x,y,r0,fr,am,ph,v,cx=1:poly([(x+np.cos(q)*r0*(1+am*np.cos(fr*q+ph)),y+np.sin(q)*r0*cx*(1+am*np.cos(fr*q+ph))) for q in np.linspace(0,6.283,90)],v)
    for k in range(5):                              # sepales
        a=rot+k*1.2566+.6;feuille(x+np.cos(a)*r*.75,y+np.sin(a)*r*.75,a,r*.75,r*.15,.7)
    for R,fr,ph,v in((1.08,5,0,0),(1.0,5,0,255),(.80,5,.9,0),(.74,5,.9,215),(.56,4,.3,0),(.50,4,.3,255),(.33,3,1,0),(.27,3,1,190),(.13,3,0,0),(.08,3,0,255)): f(x,y,r*R,fr,.09,ph+rot*fr,v)
    for k in range(5):
        a=rot+k*1.2566+.63;ligne([(x+np.cos(a)*r*.80,y+np.sin(a)*r*.80),(x+np.cos(a+.10)*r*.95,y+np.sin(a+.10)*r*.95)],5,60)
def rameau(x,y,a,l,c,nb,lf):
    P,an=spirale(x,y,a,l,c,1,60);ligne(P,13,0);ligne(P,7,255)
    for k in range(nb):
        i=int((.22+.72*k/nb)*59)
        for s in(1,-1): feuille(P[i][0],P[i][1],an[i]+s*.75,lf*(1-.35*k/nb),lf*.17,s*.45)
    feuille(P[-1][0],P[-1][1],an[-1],lf*.9,lf*.17,.2);return P
def damas(ox,oy):
    X=lambda u:ox+u*S;Y=lambda v:oy+v*S
    for m in(1,-1):
        A=lambda a:a if m>0 else np.pi-a
        acanthe(X(m*.010),Y(.400),A(-1.42),.50*S,m*5.6,22,12,1.55,.25)    # grande volute en lyre, vers l'exterieur
        acanthe(X(m*.012),Y(.420),A(.62),.33*S,-m*5.0,18,9,1.6,.27)       # volute basse
        acanthe(X(m*.012),Y(.215),A(-1.30),.25*S,m*5.0,15,8,1.5,.28)      # volute de couronne
        rameau(X(m*.008),Y(.455),A(1.15),.12*S,m*.5,3,.040*S)
        feuille(X(m*.010),Y(.075),A(-1.10),.080*S,.0145*S,m*1.5)
    feuille(X(0),Y(.09),-np.pi/2,.105*S,.018*S,.001)
    feuille(X(0),Y(.21),-np.pi/2,.105*S,.018*S,.001);rose(X(0),Y(.275),.043*S,0)
    feuille(X(0),Y(.440),np.pi/2,.105*S,.018*S,.001);feuille(X(0),Y(.40),-np.pi/2,.07*S,.015*S,.001)
def bouquet(ox,oy):
    X=lambda u:ox+u*S;Y=lambda v:oy+v*S
    for m in(1,-1):
        A=lambda a:a if m>0 else np.pi-a
        acanthe(X(m*.010),Y(.13),A(-.75),.23*S,m*5.0,13,7,1.5,.30)
        acanthe(X(m*.010),Y(.13),A(.95),.17*S,-m*4.8,11,6,1.5,.31)
        P=rameau(X(m*.020),Y(-.035),A(-.95),.115*S,m*.9,3,.040*S);rose(P[-1][0],P[-1][1],.022*S,.8*m)
        feuille(X(m*.03),Y(-.01),A(-.1),.065*S,.012*S,m*.9)
    feuille(X(0),Y(-.03),-np.pi/2,.115*S,.017*S,.001);feuille(X(0),Y(.14),np.pi/2,.085*S,.015*S,.001)
    rose(X(0),Y(.015),.046*S,.6)
damas(.25*S,-.01*S);damas(.75*S,.49*S);bouquet(.75*S,.215*S);bouquet(.25*S,.715*S)
def rendre(fond,ors,fbm,hx):
    h=cv2.resize(H,(N,N),interpolation=cv2.INTER_AREA).astype(float)/255
    f=np.array([hx(c) for c in fond]);o=np.array([hx(c) for c in ors])
    b=np.clip((.5+(fbm(610,16,16,4)-.5)*1.3)*len(f),0,len(f)-1).astype(int)
    v=np.clip((h-.34)/.66,0,1)*(len(o)-1)+(fbm(620,48,48,2)-.5)*1.2
    im=f[b];m=h>.34;im[m]=o[np.clip(np.round(v),0,len(o)-1).astype(int)][m]
    return im

def petit(fond,ors,fbm,hx,n=64):
    """Le meme damas, reduit : n pixels pour le motif entier."""
    h=cv2.resize(H,(n,n),interpolation=cv2.INTER_AREA).astype(float)
    h=np.clip((h-52)/(150 if n<100 else 165),0,1)
    f=np.array([hx(c) for c in fond]);o=np.array([hx(c) for c in ors])
    r=np.random.default_rng(3)
    b=np.clip(np.round(1.5+cv2.GaussianBlur(np.tile(r.normal(0,1,(n,n)),(3,3)),(0,0),1.2)[n:2*n,n:2*n]*2.2),0,len(f)-1).astype(int)
    im=f[b];m=h>.16;im[m]=o[np.clip(np.round(h*(len(o)-1)),0,len(o)-1).astype(int)][m];return im
