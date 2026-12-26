"""Matieres des salles d'apparat : dorure ancienne, bronze patine, enduit peint et patine."""
import numpy as np
from bruit import fbm,noise,hx
from toits_sols import ramp,ligne,warp
N=256
def dorure():
    v=.52+(fbm(3300,12,12,4)-.5)*.95+(noise(3310,128,128)-.5)*.22;im=ramp(np.clip(v,0,.999),['#6b4f24','#80602d','#957138','#a88344','#b99453','#c9a665'])
    u=fbm(3320,20,20,3)>.64;im[u]=im[u]*.62+hx('#5a2f22')*.38;return im                  # l'assiette rouge apparait ou l'or est use
def bronze():
    v=.5+(fbm(3400,9,9,4)-.5)*.9+(noise(3410,128,128)-.5)*.2;im=ramp(np.clip(v,0,.999),['#26231c','#33302a','#433f34','#544e3f'])
    p=fbm(3420,7,12,4);c=ramp(np.clip(.5+(fbm(3430,20,20,3)-.5)*1.4,0,.999),['#35524c','#42655d','#527a70','#678f83']);im=np.where((p>.50)[...,None],c,im);return im
def cuivre(s,cs,use=0,ombre='#3a2018'):
    """metal en feuilles : reflets larges et doux, fines rayures, bords de feuille a peine visibles"""
    y,x=np.mgrid[:N,:N];v=.52+(fbm(s,4,6,3)-.5)*.75+(fbm(s+10,3,60,2)-.5)*.20+(noise(s+20,128,128)-.5)*.10
    j=(x%64==0)|((y+(x//64%2)*32)%64==0);v=np.where(j,v-.20,v);v=np.where(np.roll(j,1,1)|np.roll(j,1,0),v+.07,v);im=ramp(np.clip(v,0,.999),cs)
    if use: u=fbm(s+30,11,14,4);m=u>.60;im[m]=im[m]*.45+hx(ombre)*.55
    return im
def enduit():
    """rapport de clarte : nuages, usures, craquelures fines"""
    v=(fbm(3500,5,5,5)-.5)*.75+(fbm(3510,18,18,3)-.5)*.32+(noise(3520,128,128)-.5)*.07;a=fbm(3530,9,9,4);v=v+np.clip(a-.58,0,1)*1.1
    w=(fbm(3540,4,4,3)-.5)*40;l=ligne(warp(fbm(3550,5,5,4),w,w.T));q=fbm(3560,6,6,2);v=v-((l<.6*q)&(q>.5))*.16;v=v-v.mean();v=np.round(v/.03)*.03
    im=np.repeat((1+v)[...,None],3,2);im*=1+np.clip(a-.50,0,1)[...,None]*np.array([.35,.10,-.25]);return im
def enduit_filets(im):
    """double filet sombre en treillis d'ogives, une fleur aux croisements. Se repete tous les deux blocs"""
    y,x=np.mgrid[:N,:N]+.5;P=64;u=(x%P)-P/2;o=im.copy();d=np.full((N,N),99.)
    for s in(1,-1):
        for k in(-1,0,1): d=np.minimum(d,abs(u-s*(P/4)*np.cos(2*np.pi*y/P)-k*P))
    o[(d<1.0)]*=.52;o[(d>2.4)&(d<3.1)]*=.70
    cx=np.minimum(x%P,P-x%P);cy=(y%P);
    for a,b in((0,P/4),(0,3*P/4),(P/2,P/4),(P/2,3*P/4)):
        dx=(x-a+P/2)%P-P/2;dy=(y-b+P/2)%P-P/2;r=np.hypot(dx,dy);t=np.arctan2(dy,dx);m=r<5.4*(.62+.38*abs(np.cos(2*t)));o[r<6.2]=im[r<6.2];o[m]=(im*np.array([1.55,1.18,.62]))[m];o[r<1.3]*=.55
    return o
