"""Marbres employes en France au XIXe siecle. Trois constructions : amandes (toits_sols), veines, breches."""
import numpy as np
from bruit import fbm,noise,hx
from toits_sols import amandes,warp,ramp,ligne,nrm
N=256;yg,xg=np.mgrid[:N,:N]
def veine(s,corps,v,etire=(3,5),force=1.,nuage=.7):
    """fond presque uni, nuages doux et veines fines qui se ramifient. v : (couleur, coeur, epaisseur, densite)"""
    wx=(fbm(s,3,3)-.5)*66;wy=(fbm(s+10,3,3)-.5)*66
    g=.5+(nrm(warp(fbm(s+20,etire[0],etire[1],4),wx,wy))-.5)*nuage+(nrm(warp(fbm(s+30,14,18,3),wx,wy))-.5)*.30+(noise(s+40,64,64)-.5)*.10
    im=ramp(np.clip(g,0,.999),corps);e=fbm(s+50,7,7,2)
    for k,(bord,coeur,ep,seuil) in enumerate(v):
        l=ligne(warp(fbm(s+60+k*9,etire[0]+k,etire[1]+k,3+k%2),wx if k%2 else wy,wy if k%2 else wx));m=e if k%2 else np.roll(e,90,1)
        im[(l<1.6*ep*m)&(m>seuil)]=hx(bord);im[(l<.8*ep*m)&(m>seuil+.03)]=hx(coeur)
    return im
def breche(s,cailloux,ciment,filet,n=70,ani=1.4,ecart=2.2):
    """fragments anguleux de plusieurs couleurs pris dans un ciment"""
    r=np.random.default_rng(s);wx=(fbm(s+1,9,9,3)-.5)*16;wy=(fbm(s+2,9,9,3)-.5)*16;d1=np.full((N,N),1e9);d2=d1.copy();I=np.zeros((N,N),int);P=r.random((n,2))*N;t=r.uniform(-.5,.5,n);T=r.uniform(-9,13,n)
    for k,(cy,cx) in enumerate(P):
        dy=(yg+wy-cy+N/2)%N-N/2;dx=(xg+wx-cx+N/2)%N-N/2;u=dx*np.cos(t[k])+dy*np.sin(t[k]);w=dy*np.cos(t[k])-dx*np.sin(t[k]);d=np.maximum(abs(u)/ani+abs(w)*.35,abs(w)*ani+abs(u)*.25)-T[k]
        m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));I[m]=k;d1=np.where(m,d,d1)
    e=d2-d1;fam=r.choice(len(cailloux),n,p=np.array([c[0] for c in cailloux])/sum(c[0] for c in cailloux))[I]
    g=np.clip(.5+(fbm(s+5,10,14,4)-.5)*1.3+(noise(s+6,64,64)-.5)*.14+r.normal(0,.10,n)[I],0,.999);im=ramp(g,ciment)
    ep=ecart*(.35+1.3*fbm(s+7,8,8,2))
    for k,(_,cs) in enumerate(cailloux): m=(fam==k)&(e>ep);im[m]=ramp(g,cs)[m]
    b=(e>ep)&(e<ep+1.0);im[b]=im[b]*.86 if filet is None else im[b]*.45+hx(filet)*.55
    l=ligne(warp(fbm(s+8,4,5,4),wx*3,wy*3));q=fbm(s+9,6,6,2);im[(l<.6*q)&(q>.52)]=hx(ciment[-1]);return im
def coule(s,corps,v,etire=(2,6),tordu=26,nuage=.85):
    """meme famille que veine(), mais les veines filent dans le sens du lit, comme sur les grands marbres rouges et jaunes. v : (bord, coeur, epaisseur, densite)"""
    wx=(fbm(s,3,3)-.5)*tordu*1.6;wy=(fbm(s+10,2,3)-.5)*tordu*2.2
    g=.5+(nrm(warp(fbm(s+20,2,6,4),wx,wy))-.5)*nuage+(nrm(warp(fbm(s+30,8,22,3),wx,wy))-.5)*.34+(noise(s+40,64,64)-.5)*.10
    im=ramp(np.clip(g,0,.999),corps);e=fbm(s+50,6,6,2)
    for k,(bord,coeur,ep,seuil) in enumerate(v):
        l=ligne(warp(fbm(s+61+k*9,etire[0],etire[1]+k,4),wx,wy));m=np.roll(e,k*77,1)
        im[(l<1.7*ep*m)&(m>seuil)]=hx(bord);im[(l<.8*ep*m)&(m>seuil+.03)]=hx(coeur)
    return im
def tous(): return {
 'use_clair':coule(31,['#857464','#8f7f6e','#9a8a78','#a49583','#ae9f8d','#b7a997'],[('#8a7967','#7d6b58',.8,.52),('#b0a290','#bfb29e',.8,.50)],nuage=.7),
 'use_brun':coule(77,['#6f5f52','#7a695b','#857465','#907f6f','#9b8a7a','#a59584'],[('#6c5a49','#5b4a3a',.8,.50),('#a89a88','#b9ac98',.8,.50)],nuage=.7),
 'use_fonce':coule(58,['#352a25','#3e322c','#483b34','#52443c','#5d4e45','#68584e'],[('#6b5a4c','#8f7b67',.8,.47),('#6a5136','#94754a',.6,.55)]),
 'miel':coule(93,['#97774b','#a28256','#ad8d61','#b8986c','#c2a378','#ccae84'],[('#8a6641','#74502f',.9,.46),('#cdb288','#dfcba5',1.0,.46)]),
 'bordeaux':coule(16,['#421f1b','#4d2621','#582e28','#633730','#6e4038','#794a41'],[('#7d5140','#a57a55',.9,.46),('#391a16','#2d120f',.9,.48)]),
 'rose_brun':coule(64,['#5d4035','#694a3e','#755548','#816053','#8d6c5f','#99786b'],[('#93796a','#aa9080',.8,.48),('#523529','#432920',.8,.50)]),
 'campan_rose':amandes(2100,['#7c5049','#8a5c54','#986961','#a5776d','#b1867b','#bc9589'],('#8d9079','#c8c2ab'),'#7e8a72',('#5e6f5b','#4f6150'),['#66775f','#75866c','#85957b','#97a48c'],blanc=.86),
 'sarrancolin':amandes(2203,['#6d6157','#7b6e61','#897a6b','#978775','#a5947f','#b2a18b'],('#7c3a2e','#a04e3b'),'#c9b083',('#5a2a24','#d0b98e'),['#8a3f30','#a05240','#c08a5c','#cda873'],blanc=.87),
 'blanc_veine':veine(2400,['#b9b6b0','#c4c1ba','#cecbc4','#d7d4cd','#dfdcd5','#e6e3dc'],[('#aeaca8','#96969a',1.3,.42),('#b9b5ad','#a3a1a0',.9,.48),('#c9bfae','#bba98d',.7,.55)]),
 'noir_veine':veine(2500,['#17181b','#1c1d20','#212225','#27282b','#2d2e32'],[('#6d6c69','#c9c5bb',.95,.46),('#4b4b4b','#908d86',.7,.50),('#6b5a3c','#b0935c',.55,.58)],nuage=.6),
 'grand_antique':breche(2603,[(6,['#141518','#191a1d','#1f2023','#26272b']),(1,['#3a3b3f','#46474b','#525357'])],['#a9a7a2','#bcbab4','#cecbc5','#dedbd4'],None,95,1.3,4.6),
 'bleu_turquin':veine(2700,['#4f5b68','#5a6673','#65727f','#717e8a','#7e8a95','#8b96a0'],[('#93a0aa','#c3cace',1.0,.44),('#475361','#3c4754',1.1,.48)],(2,9),nuage=.95),
 'breche_violette':breche(2801,[(4,['#b6a79f','#c4b6ad','#d1c5bb','#dcd1c6']),(3,['#8d6a72','#9b7880','#a98790','#b5969c']),(2,['#a98a62','#b89a72','#c6ab84'])],['#3f2935','#4c3340','#5a3f4d','#6a4d5b'],'#8a6670',60,1.5,2.4),
 'jaune_dore':amandes(2951,['#a87f45','#b48b50','#bf985d','#c9a56b','#d2b17a','#dbbe8b'],('#c9ab77','#ead9b4'),'#8a5f3a',('#6e4540','#7f554a'),['#d9c08e','#e2cd9f','#ebdab3','#f1e4c5'],blanc=.92),
 'vert_mer':breche(2902,[(5,['#1c2e29','#233731','#2b413a','#344c44']),(3,['#33513f','#3e5f4b','#4a6d58'])],['#6f8a79','#8aa292','#a8bbab','#c4d0c3'],None,120,1.7,1.7),
 'rouge_royal':amandes(3100,['#371a17','#43211c','#4f2822','#5b3029','#673931','#73433a'],('#8f6a35','#c49a52'),'#a87e41',('#2b1311','#8a4a3a'),['#7d5a30','#96703c','#ad864a','#c29c5c'],blanc=.955),
 'breche_doree':breche(3203,[(6,['#b39a62','#c0a870','#ccb580','#d6c191']),(3,['#a1854e','#ae935b','#baa06a']),(1,['#8a6a3c','#977747','#a48553'])],['#5e4527','#6d5230','#7c603a','#8d7047'],None,110,1.35,1.5),
}
