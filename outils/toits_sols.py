"""Ardoise, brique, marbres rouges, dallages, menuiserie peinte."""
import numpy as np
from bruit import fbm,noise,hx
N=256;yg,xg=np.mgrid[:N,:N]
GR=noise(40,128,128)-.5;M1=fbm(311,16,16,4)-.5;M2=fbm(360,4,4,3)-.5;M3=fbm(312,40,40,3)-.5
BASE=.84
def gris(v,b=BASE,pas=.028): v=np.round(v/pas)*pas;return np.clip((1+v)*b,0,1)[...,None]*np.ones(3)*255
def ardoise(ecaille):
    r=np.random.default_rng(12 if ecaille else 11);v=np.zeros((N,N));bord=np.zeros((N,N),bool);H=8
    ID=np.zeros((N,N),int);fin=np.zeros((N,N),int);n=0
    for row in range(N//H):
        # pureau : 8 pixels visibles, joints decales d'une demi-ardoise
        L=8 if ecaille else 0;x=(row%2)*4 if ecaille else int(row%2*6+r.integers(0,3))
        larg=[8]*(N//8) if ecaille else None
        if larg is None:
            while True:
                w=list(r.integers(10,15,40));k=0;s=0
                while s+w[k]<=N-10: s+=w[k];k+=1
                if 10<=N-s<=14: larg=w[:k]+[N-s];break
        for w in larg:
            base=int(r.integers(-1,1)) if not ecaille else 0
            for i in range(w):
                q=(x+i)%N;e=0
                if ecaille: e=[4,2,1,0,0,1,2,4][i]          # bas arrondi : l'ardoise du dessous se voit
                for h in range(H):
                    y=(row*H+h)%N
                    if h<H-e: ID[y,q]=n;bord[y,q]=i==0 or h==H-e-1
                    else: ID[y,q]=n+10000;bord[y,q]=False
            x+=w;n+=1
    t=r.normal(0,1,20001);t=np.clip(t,-1.7,1.7);o=r.random(20001)
    # l'ardoise vue sous l'arrondi appartient au rang suivant
    v=t[ID]*.075+M1*.12+M3*.13+GR*.05+(fbm(320,48,8,2)-.5)*.10+M2*.10
    v[ID>=10000]-=.10
    v[bord]=(-.27+GR*.08+M3*.12)[bord];h=np.roll(bord,1,0)&~bord;v[h]+=.045
    im=gris(v);c=o[ID];im[(c<.10)&~bord]*=[1.06,1.0,.92];im[(c>.90)&~bord]*=[.95,.99,1.03];return np.clip(im,0,255)
def brique_ancienne(i,h=8,w=16):
    """briques de 8 pixels, usees aux aretes ; i de 0 (sombre) a 12 (claire), 6 = la teinte choisie. 4 x 4 blocs"""
    P=128;q=(i-6)/4;f=1+q*(.36 if q>0 else .36);g=max(0,q)*.16;r=np.random.default_rng(7);im=np.zeros((P,P,3))
    C=[];
    for c in('#7d473a','#854f41','#744035','#8c5748','#6b3a31','#7a4b40'): c=hx(c);C.append((c*(1-g)+c.mean()*g*1.05)*f)
    fb=lambda s,k,o:fbm(s,k,k,o,P)
    for row in range(P//h):
        for k in range(P//w): im[np.ix_(row*h+np.arange(h),((row%2)*(w//2)+k*w+np.arange(w))%P)]=C[r.integers(0,6)]*(1+r.normal(0,.045))
    Y,X=np.mgrid[:P,:P];xx=(X-(Y//h%2)*(w//2))%w;yy=Y%h;j=(yy==h-1)|(xx==w-1);px=r.normal(0,1,(P,P))
    d=np.minimum(np.minimum(yy,h-2-yy),np.minimum(xx,w-2-xx));im*=(1+np.interp(d,[0,1,2],[-.10,.02,.05])+px*.035+(fb(121,30,3)-.5)*.35)[...,None]
    e=(fb(125,48,2)>.68)&(d<=0);jo=(hx('#a19380')*(1+q*.24))*(1+px*.04+(fb(127,20,2)-.5)*.3)[...,None];im[j|e]=jo[j|e];return np.clip(im,0,255)
def nrm(a): r=a.ravel().argsort().argsort().reshape(a.shape);return r/(a.size-1)
def warp(a,dx,dy): return a[(yg+np.round(dy).astype(int))%N,(xg+np.round(dx).astype(int))%N]
def ramp(v,cs): c=np.array([hx(s) for s in cs]);return c[np.clip((v*len(cs)).astype(int),0,len(cs)-1)]
def ligne(n):
    for _ in range(2): n=(n*2+np.roll(n,1,0)+np.roll(n,-1,0)+np.roll(n,1,1)+np.roll(n,-1,1))/6
    c=n-np.median(n);gx=(np.roll(c,-1,1)-np.roll(c,1,1))/2;gy=(np.roll(c,-1,0)-np.roll(c,1,0))/2
    return abs(c)/(np.hypot(gx,gy)+.006)
def amandes(s,corps,v1,v2,v3,plage,sens=1,blanc=.90,large=1.):
    """meme construction que le Campan : amandes etirees dans un reseau de veines ; plage = taches claires"""
    wx=(fbm(s,3,3)-.5)*62;wy=(fbm(s+10,3,3)-.5)*50
    b=warp(fbm(s+20,4,8,4),wx,wy);n2=warp(fbm(s+30,2,7,4),wy*.8,wx*.8);n3=warp(fbm(s+40,2,5,3),wx,wy);b2=warp(fbm(s+70,8,22,3),wx,wy)
    g=.52+(nrm(b)-.5)*.34+(nrm(b2)-.5)*.48+(noise(s+50,64,64)-.5)*.10;im=ramp(np.clip(g,0,.999),corps)
    e=fbm(s+80,8,8,2);l1=ligne(n2);l2=ligne(warp(fbm(s+90,3,8,3),wx,wy));l3=ligne(n3)
    p=nrm(warp(fbm(s+95,6,16,4),wx,wy));q=ramp(np.clip(.5+(fbm(s+97,24,24,3)-.5)*1.7,0,.999),plage)
    im[p>blanc-.03]=hx(v1[0]);im=np.where((p>blanc)[...,None],q,im)
    im[l1<1.5*e*large]=hx(v1[0]);im[(l1<1.0*e*large)&(e>.38)]=hx(v1[1])
    im[(l2<.75*e*large)&(e>.48)]=hx(v2)
    m=fbm(s+60,3,3,2)>.5;im[(l3<1.2*e)&m]=hx(v3[0]);im[(l3<.6*e)&m]=hx(v3[1]);return im
def languedoc(): return amandes(1400,['#6b2f27','#77372d','#834135','#8f4c3e','#9b5849','#a76655','#b27563'],('#b08a7c','#d2c1b3'),'#c9b0a2',('#5a2822','#4d211d'),['#b3a398','#c2b4a8','#cfc3b6','#dbd1c5'],blanc=.88)
def pourpre(): return amandes(1702,['#371f29','#422531','#4d2c39','#583441','#643d4a','#704754','#7b5260'],('#8d683f','#bf9a62'),'#a9834f',('#8d683f','#d0b88f'),['#8a6640','#9d784a','#b18c57','#c5a26c'],blanc=.94)
def dalles(damier):
    P=32;cx=xg%P;cy=yg%P;ID=(yg//P)*8+xg//P;r=np.random.default_rng(15);n=64
    oy=r.integers(0,N,n)[ID];ox=r.integers(0,N,n)[ID];li=lambda a:a[(yg+oy)%N,(xg+ox)%N]
    wx=(fbm(570,4,4)-.5)*50;ve=ligne(warp(fbm(575,4,4,4),wx,wx.T));t=np.clip(r.normal(0,1,n),-1.6,1.6)[ID]
    v=.5+t*.13+li(M1)*.9+li(M3)*.5+GR*.12
    cl=ramp(np.clip(v,0,.999),['#b7ab95','#c1b6a1','#cbc1ad','#d4cbb9','#ddd5c5'] if damier else ['#ab9c80','#b6a78b','#c0b296','#cabca1','#d3c7ae'])
    no=ramp(np.clip(v,0,.999),['#25272b','#2b2d32','#32343a','#3a3d43','#444750'])
    e=li(fbm(580,8,8,2));lv=li(ve)
    if damier:
        cl[(lv<.9*e)&(e>.45)]=hx('#a59b8b');no[(lv<.8*e)&(e>.48)]=hx('#6f7278')
        im=np.where((((yg//P)+(xg//P))%2==0)[...,None],cl,no);b=(cx==0)|(cy==0);im[b]*=.80
    else:
        d=np.minimum(cx,P-cx)+np.minimum(cy,P-cy);ca=d<=7;im=np.where(ca[...,None],no,cl);b=((cx==0)|(cy==0))&~ca;im[b]*=.76;im[d==8]*=.74
    return im
def peint(s,f1=.7):
    """bois peint : presque uni, le fil se devine"""
    w=(fbm(s+30,3,2,2)-.5)*5;v=.5+(warp(fbm(s+50,64,3,2),w,0)-.5)*.62*f1+(warp(noise(s+20,128,5),w,0)-.5)*.35*f1+(fbm(s+60,5,5,3)-.5)*.55
    return v
