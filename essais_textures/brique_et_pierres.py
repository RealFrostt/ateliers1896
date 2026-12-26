import sys;sys.path.insert(0,'/home/claude/ateliers1896/outils')
import pickle,numpy as np,cv2,pierres as P
from bruit import fbm,noise,hx
N=256;yg,xg=np.mgrid[:N,:N]
A=pickle.load(open('/tmp/e/p2/t.pkl','rb'));B=pickle.load(open('/tmp/e/p3/t.pkl','rb'))
def mel(n,q): return A[n].astype(float)*(1-q)+B[n].astype(float)*q
r0=np.random.default_rng(1);PX=r0.normal(0,1,(N,N))
def pts(d,seed,ani=1.25,mixte=0):
    r=np.random.default_rng(seed);L=[]
    for _ in range(9000):
        p=r.random(2)*N;s=d*(1+mixte*(r.random()**2*1.6-.35))
        if all((((abs(p[0]-q[0])+N/2)%N-N/2)*ani)**2+(((abs(p[1]-q[1])+N/2)%N-N/2)/ani*1.0)**2>((s+q[2])/2)**2 for q in L): L.append((p[0],p[1],s))
    return L
def vor(L,ani,wob=3):
    wx=(fbm(71,28,28,2)-.5)*wob*2;wy=(fbm(72,28,28,2)-.5)*wob*2;d1=np.full((N,N),1e9);d2=d1.copy();I=np.zeros((N,N),int)
    for n,(y,x,s) in enumerate(L):
        dy=((yg+wy-y+N/2)%N-N/2)*ani;dx=((xg+wx-x+N/2)%N-N/2)/ani;d=np.hypot(dx,dy)-s*.5;m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));I[m]=n;d1=np.where(m,d,d1)
    return I,d2-d1
def galet(L,ani,j=1.5,seed=3,wob=3,ton=.10):
    """pierres serrees : joint fin et sombre, bord qui s'assombrit, coeur clair et grenu"""
    I,e=vor(L,ani,wob);r=np.random.default_rng(seed);tn=np.clip(r.normal(0,1,len(L)),-1.7,1.7)[I];D=np.clip(e/2,0,5)
    v=tn*ton+np.interp(D,[0,j*.5,1.6,2.6,4,5],[-.42,-.36,-.14,.05,.15,.17])+PX*.055+(fbm(81,32,32,2)-.5)*.30
    return fin(v,I,r,len(L))
def fin(v,I=None,r=None,n=0,t=4):
    v=v-v.mean();v=np.round(v/.035)*.035;im=P.teinte(t)[None,None]*(1+v)[...,None]*.93
    if I is not None:
        o=r.random(n)[I];im[o<.12]*=[1.03,1,.95];im[o>.86]*=[.95,.97,1.0]
    return np.clip(im,0,255)
def rangs(h,larg,seed): return [(y,x,w,hh) for y,x,w,hh,*_ in P.assises(seed,h,larg)]
def cob_rangs():
    r=np.random.default_rng(6);R=rangs(8,[8,9,10,11,12,14,16],6);R=[(y+r.normal(0,.5),x,w,h) for y,x,w,h in R]
    I=P.voronoi(R,.9,2.8,51);b=(I!=np.roll(I,1,0))|(I!=np.roll(I,1,1));D=P.distance(~b);tn=np.clip(r.normal(0,1,len(R)),-1.7,1.7)[I]
    v=tn*.09+np.interp(D,[0,1,2,3,4],[-.42,-.13,.06,.15,.17])+PX*.055+(fbm(81,32,32,2)-.5)*.28;return fin(v,I,r,len(R))
def pierre1():   # pierre naturelle, grain et petites trainees
    v=(fbm(91,10,22,4)-.5)*.62+(fbm(95,22,64,2)-.5)*.42+PX*.045;v-=((fbm(97,14,44,3)-.5)>.085)*.13;return fin(v)
def pierre2():   # rocher casse : facettes serrees, aretes claires et creux sombres
    L=pts(26,14,1.15,.8);I,e=vor(L,1.15,7);r=np.random.default_rng(5);g=r.normal(0,1,(len(L),3));c=np.array(L);dy=(yg-c[I,0]+N/2)%N-N/2;dx=(xg-c[I,1]+N/2)%N-N/2
    v=np.clip(g[I,2],-1.6,1.6)*.09+np.clip((dx*g[I,0]+dy*g[I,1])/26,-1,1)*.13+np.interp(e,[0,1.2,2.5,4],[-.30,-.12,.07,0])
    L2=pts(10,15,1.3,.8);I2,e2=vor(L2,1.3,5);v+=np.clip(np.random.default_rng(8).normal(0,1,len(L2)),-1.6,1.6)[I2]*.065-(e2<.9)*.07
    return fin(v+PX*.05+(fbm(81,32,32,2)-.5)*.2)
def pierre3():   # falaise : bancs horizontaux
    w=(fbm(101,5,7,3)-.5)*34;y=(yg+w)%N;r=np.random.default_rng(9);b=np.cumsum(r.integers(5,14,60));b=np.r_[0,b[b<N-5],N];k=np.searchsorted(b,y,'right')-1;k=np.clip(k,0,len(b)-2)
    d=np.minimum(y-b[k],b[k+1]-y);v=r.normal(0,1,len(b))[k]*.07+np.interp(d,[0,1,2,3.5],[-.30,-.12,.07,.02])*(.35+1.1*(fbm(105,10,10,2)))+PX*.05+(fbm(107,18,40,3)-.5)*.45
    return fin(v)
S=.62
def brique(h,w,cs,jt,seed=3,jc=.10):
    r=np.random.default_rng(seed);im=np.zeros((N,N,3));C=np.array([hx(c) for c in cs])
    for row in range(N//h):
        off=(row%2)*(w//2)
        for k in range(N//w):
            c=C[r.integers(0,len(C))]*(1+r.normal(0,.045));y=row*h+np.arange(h);x=(off+k*w+np.arange(w))%N;im[np.ix_(y,x)]=c
    j=(yg%h==h-1)|(((xg-(yg//h%2)*(w//2))%w)==w-1);yy=yg%h;xx=(xg-(yg//h%2)*(w//2))%w
    d=np.minimum(np.minimum(yy,h-2-yy),np.minimum(xx,w-2-xx));f=1+np.interp(d,[0,1,2],[-.10,.02,.05])+PX*.035+(fbm(121,30,30,3)-.5)*.35;im*=f[...,None]
    ec=(fbm(125,48,48,2)>.68)&(d<=0);jj=hx(jt)*(1+PX*.04+(fbm(127,20,20,2)-.5)*.3)[...,None];im[j|ec]=jj[j|ec];return np.clip(im,0,255)
