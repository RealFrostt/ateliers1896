from pf import *
import ch
kc,pc=ch.dessine(3)
from tons import RT,accorde
def motif(mo,h):
    """une cellule de 32 px, symetrique : elle se repete et retombe juste a chaque angle"""
    yy,xx=np.mgrid[:h,:32];u=xx+.5;y=yy+.5;k=np.ones((h,32));p=np.zeros((h,32),int);a16=(u%16)-8;a8=(u%8)-4
    if mo=='denticules':
        q=xx%4<2;k=np.where(q,1.,.62);k=np.where(q&(yy==0),1.16,k);k=np.where(q&(yy==h-1),.76,k);k=np.where(~q&(yy==0),.52,k)
    elif mo=='oves':
        d=(a16/6.3)**2+((y-h*.36)/(h*.60))**2;k[:]=.56;k=np.where(d<1.55,.86,k);k=np.where((d<1.55)&(d>1.28),1.14,k);k=np.where((d<1.2),.50,k);q=((a16/4.9)**2+((y-h*.34)/(h*.50))**2)<1;l=-a16*.6-(y-h*.4)*.7;k=np.where(q,np.where(l>1.6,1.30,np.where(l>-1.4,1.08,np.where(l>-3.4,.90,.74))),k);t=np.abs(np.abs(a16)-8)<1.1;k=np.where(t&(y<h*.8),1.12,k);p[q]=2
    elif mo=='feuilles':
        f=np.abs(a16)<7.4*np.clip(1-(y/h)**2.6,0,1)**.55;b_=np.abs(((u+8)%16)-8);g=b_<3.4*np.clip(1-(y/(h*.92))**2,0,1)**.5;k[:]=.54;k=np.where(g,.82,k);k=np.where(g&(b_<.6),.66,k);k=rel(k,f,1.18,.78,.44,.62)
        k=np.where(f&(np.abs(a16)<.6),.70,k);k=np.where(f&(np.abs(np.abs(a16)-1.5)<.5),1.16,k);k=np.where(f&(np.abs(np.abs(a16)-4.4+y*.12)<.5),.80,k);p[f]=2
    elif mo=='modillons':
        q=np.abs(a16)<4.6;k=np.where(q,np.interp(y,[0,h*.3,h*.55,h*.8,h],[1.0,1.16,1.02,.80,.56]),.56);k=np.round(k*14)/14;k=np.where(q&(np.abs(np.abs(a16)-4.1)<.5),np.where(a16<0,1.28,.58),k);k=np.where(q&(np.abs(a16)<.6)&(y>2)&(y<h*.66),.68,k);k=np.where(q&(np.abs(np.abs(a16)-1.5)<.5)&(y>2)&(y<h*.66),1.18,k);r=q&(y>h*.70)&(y<h*.92);k=np.where(r,np.where(y<h*.78,1.26,.90),k);k=np.where(~q&(yy<2),.42,k)
        c=~q&(np.abs(np.abs(a16)-8)<2.2)&(np.abs(y-h*.55)<3.);k=rel(k,c,1.0,.6,.46,.52)
    elif mo=='panneaux': K=kc[96-94:96-70,32:64];Q=pc[96-94:96-70,32:64];o=(24-h)//2;k=K[o:o+h].copy();p=Q[o:o+h].copy()
    elif mo=='cannelures':
        c=xx%4;k=np.choose(c,[.56,.84,1.20,1.02]);k=np.where((yy<2)|(yy>=h-2),1.0,k);k=np.where((yy==1),.70,k);k=np.where(yy==h-2,1.22,k)
    elif mo=='gothique':
        c=np.abs(a16);r=9.6;o=(np.hypot(c+3.4,y-h*.66)<r)&(c<6.2);o1=o&~((np.hypot(c-5.6,y-h*.52)<2.3));k=np.where(o1,.66,1.04);k=rel(k,~o1,1.26,.80,.42,.54);f=o1&(c<.6)&(y>h*.40);p[o1]=1;k=np.where((np.abs(c-8)<1.2)&(y>h*.62),1.16,k)
    elif mo=='perles': q=np.hypot((u%4)-2,y-h/2)<1.8;k=np.where(q,np.where((xx%4<2)&(y<h/2),1.32,1.02),.54);p[q]=2
    elif mo=='tore': k[:]=np.interp(y,[0,h*.35,h*.7,h],[1.0,1.24,.96,.62])
    elif mo=='gorge': k[:]=np.interp(y,[0,h*.25,h*.6,h],[.60,.76,.98,1.18])
    # moulures : tons entiers du parquet, une ligne claire contre une ligne sombre, comme la cimaise des lambris
    L=dict(uni={1:[5],2:[7,3],3:[7,5,2],4:[7,6,5,2]},tore={2:[6,3],3:[7,6,3]},gorge={4:[2,3,5,6],5:[1,3,4,5,6],6:[1,3,4,5,5,6]}).get(mo)
    k=RT[np.array(L[h])][:,None]*np.ones((1,32)) if L else accorde(k)
    return k,p
# affinees en 0.15.2 : 16 pixels de haut et 9 de saillie, au lieu de 28 et 14
# 0.26 : presque a plat, le relief est dans le dessin ; cinq pixels de saillie au lieu de neuf
C2={'1. Moulurée':[(29,32,5,'uni'),(27,29,4,'tore'),(22,27,2.5,'gorge'),(20,22,1.6,'uni')],
 '2. Denticules':[(29,32,5,'uni'),(27,29,4,'tore'),(23,27,2.2,'denticules'),(20,23,1.6,'uni')],
 '3. Modillons':[(29,32,6,'uni'),(27,29,5,'tore'),(19,27,3.5,'modillons'),(17,19,1.6,'uni')],
 '4. Oves':[(29,32,5,'uni'),(27,29,4,'tore'),(18,27,2.5,'oves'),(16,18,1.6,'uni')],
 '5. Feuilles d’eau':[(29,32,5,'uni'),(27,29,4,'tore'),(17,27,2.5,'feuilles'),(15,17,1.6,'uni')],
 '6. Panneaux sculptés':[(29,32,5,'uni'),(27,29,4,'tore'),(13,27,1.8,'panneaux'),(11,13,2.4,'uni')],
 '7. Cannelée':[(29,32,5,'uni'),(27,29,4,'tore'),(17,27,2,'cannelures'),(15,17,2.4,'uni')],
 '8. Arcature gothique':[(29,32,5,'uni'),(27,29,4,'tore'),(13,27,2,'gothique'),(11,13,2.4,'uni')]}
def cor(g,nom,mat,path,y0,de=True):
    """suit le mur : path = coins (x,z) en blocs, piece a gauche. de : un de a chaque angle"""
    CR[0]+=1;c=CR[0];bois='b_' in mat[0] or 'bois' in mat[0];n=len(path);D=[];N=[]
    for i in range(n-1): a=np.subtract(path[i+1],path[i]).astype(float);L=np.hypot(*a);D.append(a/L);N.append(np.array([a[1],-a[0]])/L)
    T_i=lambda i:0 if i in(0,n-1) else (1 if np.dot(N[i],D[i-1])>.5 else -1)   # 1 angle rentrant, -1 saillant
    for i in range(n-1):
        L=np.hypot(*np.subtract(path[i+1],path[i]));ti,tj=T_i(i),T_i(i+1)
        for q,(a,b,s,mo) in enumerate(C2[nom]):
            k,p=motif(mo,b-a);nb=int(round(L))+2;k=np.tile(k,(1,nb));p=np.tile(p,(1,nb));yy,xx=np.mgrid[:b-a,:nb*32];M=[T_(m or mat[0]) for m in mat];m0=M[0];A=[m0[xx%m0.shape[1],(yy+a)%m0.shape[0]] if bois else m0[(yy+a)%m0.shape[0],xx%m0.shape[1]]]+[m[(yy+a)%m.shape[0],xx%m.shape[1]] for m in M[1:]];im=np.where((p==1)[...,None],A[1],np.where((p==2)[...,None],A[2],A[0]))*k[...,None];nm=f'c2{c}_{i}_{q}';tex(nm,im);tex(nm+'b',A[0]*.62);z=s/32;Y0,Y1=y0+a/32,y0+b/32;v=(b-a)/32
            l0,l1=ti*z,L-tj*z;P=lambda l,e,y:(path[i][0]+D[i][0]*l+N[i][0]*e*-1,y,path[i][1]+D[i][1]*l+N[i][1]*e*-1)
            g.quad(P(l0,z,Y1),P(l1,z,Y1),P(l1,z,Y0),P(l0,z,Y0),nm,[(l0+1,0),(l1+1,0),(l1+1,v),(l0+1,v)]);g.quad(P(0,0,Y0),P(L,0,Y0),P(l1,z,Y0),P(l0,z,Y0),nm+'b',[(0,0),(L,0),(l1,z),(l0,z)])
    if de:
        S=C2[nom];mv=[t for t in S if t[3] not in('uni','tore','gorge')]
        if not mv: return
        a,b,s,_=max(mv,key=lambda t:t[1]-t[0]);h=b-a+2;w=int(s)+9
        yy,xx=np.mgrid[:h,:64]
        for i in range(1,n-1):
            t=T_i(i);e=(s+2.5)/32;lg=(s+8)/32 if t==1 else 6/32;V=np.array(path[i],float)
            for sg,Dv,Nv,k_ in((1,D[i],N[i],0),(-1,D[i-1],N[i-1],1)):
                x0=-e if t==-1 else 0;ln=int(round((lg-x0)*32));z_=np.zeros((h,ln));K=np.ones((h,ln));yy,xx=np.mgrid[:h,:ln];K=np.where(yy==0,1.2,K);K=np.where(yy==h-1,.62,K);x_=xx;vis=x_>=(s+2.5 if t==1 else 0);lo=(s+2.5 if t==1 else 0);cad=np.minimum(np.minimum(x_-lo,ln-1-x_),np.minimum(yy,h-1-yy));pn=cad>=2;K=rel(K,~pn,1.18,.76,.50,.72)
                m0=T_(mat[0]);im=(m0[(yy+a)%m0.shape[0],xx%m0.shape[1]])*K[...,None]
                if mat[1] and 0: pass
                nm=f'cd{c}_{i}_{k_}';tex(nm,im);Pt=lambda l,q,y:(V[0]+Dv[0]*sg*l-Nv[0]*q,y,V[1]+Dv[1]*sg*l-Nv[1]*q);Y0,Y1=y0+(a-1)/32,y0+(b+1)/32;L1=lg
                g.quad(Pt(x0,e,Y1),Pt(L1,e,Y1),Pt(L1,e,Y0),Pt(x0,e,Y0),nm,[(0,0),(ln/32,0),(ln/32,h/32),(0,h/32)]);tex(nm+'b',m0*.62)
                g.quad(Pt(L1,0,Y1),Pt(L1,0,Y0),Pt(L1,e,Y0),Pt(L1,e,Y1),nm+'b');g.quad(Pt(x0,0,Y0),Pt(L1,0,Y0),Pt(L1,e,Y0),Pt(x0,e,Y0),nm+'b')
if __name__=='__main__':
    B=('b_cadre','b_champ',None);kw=dict(sI=0,amb=1.08,aod=.35,ss=2,ao=12)
    MS={'5. Feuilles d’eau':('blonde','blonde2',None),'4. Oves':('bois_noyer_dore_cadre','bois_noyer_dore_champ',None),'8. Arcature gothique':B}
    LW=1640;I=Image.new('RGB',(LW,60+4*430),(204,201,192));d=ImageDraw.Draw(I);d.rectangle((0,0,LW,48),fill=(29,28,27));d.text((14,10),'CORNICHES REFAITES : angle rentrant à gauche, angle saillant à droite',font=ft(26),fill=(236,232,220))
    path=[(0,5),(0,0),(3,0),(3,1),(7,1)]
    for i,n in enumerate(C2):
        g=G()
        for y in(-1,0):
            for z in range(-1,5): g.box(-1,y,z,0,y+1,z+1,'papier')
            for x in range(0,3): g.box(x,y,-1,x+1,y+1,0,'papier')
            for x in range(3,7): g.box(x,y,-1,x+1,y+1,1,'papier')
        g.box(-1,1,-1,7,1.2,6,'b_champ');cor(g,n,MS.get(n,B),path,0);g.rendu('q.png',(4.3,-.25,5.0),(2.7,.42,.4),36,790,370,**kw);x=20+(i%2)*810;y=62+(i//2)*430;I.paste(Image.open('q.png'),(x,y));d.text((x+395,y+376),n,font=ft(28),fill=(30,28,26),anchor='ma')
    I.save('corniches.png')
