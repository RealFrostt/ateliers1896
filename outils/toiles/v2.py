import sys;sys.path.insert(0,'/home/claude/ateliers1896/outils/toiles')
from fin import *
import formes
from scipy.ndimage import distance_transform_edt as edt,binary_opening,label
from PIL import ImageFont,ImageDraw
for k in('','_cadre','_cadre_h','_champ','_creux','_arete','_arete_h'): tex('b'+k,X.T['bois_brun_cire'+k])
tex('papier',X.T['papier_ovale_vert'])
for n in('blonde',): tex('blonde',X.G['pierre_moulure']*hx('#d8c9a6'));tex('blonde2',X.G['pierre_unie']*hx('#cdbd99'));tex('gap',X.G['pierre_grand_appareil']*hx('#cdbd99'))
tex('gris2',X.G['pierre_moulure']*hx('#a8a69c'));tex('gris3',X.G['pierre_unie']*hx('#98978e'))
MT={'p':'b','c':'b_cadre','ch':'b_cadre_h','champ':'b_champ','creux':'b_creux','arete':'b_arete','arete_h':'b_arete_h'}
def T_(n): return TX[n].astype(float) if n in TX else np.asarray(X.T[n],float)[...,:3]
c_=lambda *a:np.array(a,float)
CL=np.array([[222,231,226],[211,224,222],[231,234,222],[201,217,219],[226,228,212],[216,229,216]],float)
CH=np.array([[236,228,204],[230,218,190],[240,234,214],[224,214,188],[236,222,196],[228,222,202]],float)
RO=np.array([[234,222,220],[226,214,216],[238,230,224],[220,206,210],[232,218,212],[226,220,216]],float)
#            clairs, bord 1, bord 2, accent, coeur
PAL={'Ambre et bleu':(CL,c_(150,182,196),c_(222,186,118),c_(222,186,118),c_(240,214,156)),
 'Vert et or':(CL,c_(142,176,146),c_(212,184,112),c_(110,152,118),c_(206,216,160)),
 'Feu':(CH,c_(214,142,92),c_(232,190,120),c_(200,112,72),c_(244,206,142)),
 'Rose et prune':(RO,c_(168,132,158),c_(222,176,172),c_(150,104,136),c_(228,190,204)),
 'Tout clair':(CL,c_(204,216,216),c_(224,228,218),c_(196,212,214),c_(236,238,228)),
 'Bleu profond':(CL,c_(104,142,178),c_(176,202,214),c_(78,116,160),c_(184,212,228))}
PLOMB=c_(92,97,98)
class F_:
    def __init__(s,w,h):
        s.w,s.h=w,h;s.W,s.H=w*32,h*32;s.yy,s.xx=np.mgrid[:s.H,:s.W];s.x=s.xx+.5;s.X=np.minimum(s.x,s.W-s.x);s.Y=s.H-s.yy-.5
        Z=lambda:np.zeros((s.H,s.W),bool)
        s.lan=[];s.quat=[];s.jours=Z();s.creux=Z();s.verre=Z();s.arc=None;s.fan=None;s.pq=[]
    def og(s,x0,x1,ys,m=0):
        r=x1-x0;return np.where(s.Y<ys,(s.x>x0+m)&(s.x<x1-m),(np.hypot(s.x-x1,s.Y-ys)<r-m)&(np.hypot(s.x-x0,s.Y-ys)<r-m))
    def lancette(s,x0,x1,ys,bas=9,e=3,droit=False):
        c=(x0+x1)/2;q=(x1-x0)/33.
        if droit: z=(s.x>x0)&(s.x<x1)&(s.Y<ys)
        else:
            z=(s.og(x0-1,x1+1,ys)&(s.Y<ys-1))|(np.hypot(s.x-(c-7.5*q),s.Y-ys-3*q)<9.2*q)|(np.hypot(s.x-(c+7.5*q),s.Y-ys-3*q)<9.2*q)|(s.og(c-10.5*q,c+10.5*q,ys+8*q)&(s.Y>ys+q));z&=s.og(x0-1,x1+1,ys,1)
        z&=s.Y>bas;s.lan.append((z,c,ys,e));s.verre|=z
        return s.og(x0-5,x1+5,ys)
    def quatre(s,cx,cy,r,n=4):
        z=np.hypot(s.x-cx,s.Y-cy)<r*.72
        for i in range(n): a=2*pi*i/n+pi/2;z|=np.hypot(s.x-cx-r*.52*cos(a),s.Y-cy-r*.52*sin(a))<(r*.485 if n==4 else r*.44)
        if n>4:
            z=np.zeros_like(z)
            for i in range(n): a=2*pi*(i+.5)/n;z|=np.hypot(s.x-cx-r*.70*cos(a),s.Y-cy-r*.70*sin(a))<r*.225;z|=(abs(-(s.x-cx)*sin(a)+(s.Y-cy)*cos(a))<r*(.04+.27*np.hypot(s.x-cx,s.Y-cy)/r))&(np.hypot(s.x-cx,s.Y-cy)>r*.40)&(np.hypot(s.x-cx,s.Y-cy)<r*.72)&((s.x-cx)*cos(a)+(s.Y-cy)*sin(a)>0)
            z|=np.hypot(s.x-cx,s.Y-cy)<r*.29
        s.quat.append((z,cx,cy,r,n));s.verre|=z
def forme(n):
    if n=='1x4':
        f=F_(1,4);f.lancette(4.5,27.5,92,e=2);f.arc=(2,30,92);f.pan=100
    elif n=='2x4':
        f=F_(2,4);a=f.lancette(6.5,29.5,58,e=2);b=f.lancette(34.5,57.5,58,e=2);f.quatre(32,95,15);f.arc=(3,61,68);f.pan=80
    elif n=='3x5':
        f=F_(3,5);a=f.lancette(12,45,69);b=f.lancette(51,84,69);f.quatre(48,119,17);f.arc=(6,90,78);f.pan=86
    elif n=='5x7':
        f=F_(5,7);A=[f.lancette(12,53,64),f.lancette(59.5,100.5,72),f.lancette(107,148,64)];f.quatre(80,154,35,8);f.arc=(6,154,84);f.pan=100
        j=f.og(6,154,84,6)&~A[0]&~A[1]&~A[2]&(np.hypot(f.x-80,f.Y-154)>40)&(f.Y>84)&(f.Y<176)
    elif n=='2x3':
        f=F_(2,3);f.lancette(5.5,28.5,60,e=2,droit=True);f.lancette(35.5,58.5,60,e=2,droit=True);f.pan=None
        for x0 in(5.5,35.5): z=(f.x>x0)&(f.x<x0+23)&(f.Y>66)&(f.Y<89);f.lan.append((z,x0+11.5,1e9,2));f.verre|=z
    elif n=='8x4':
        f=F_(8,4);r=np.hypot(f.x-128,f.Y-9);a=np.degrees(np.arctan2(f.Y-9,f.x-128));f.fan=(r,a);f.pan=60
        f.sec=[]
        for i in range(6):
            m=radians(30*i);M=radians(30*i+30);b=(f.x-128)*-sin(m)+(f.Y-9)*cos(m);B=-((f.x-128)*-sin(M)+(f.Y-9)*cos(M));z=(b>(1 if i==0 else 2.5))&(B>(1 if i==5 else 2.5))&(r>52)&(r<112);f.sec.append(z);f.verre|=z
        z=(r<46)&(f.Y>10);f.sec.append(z);f.verre|=z
    if n in('2x4','3x5'):
        x0,x1,ys=f.arc;cx,cy,qr=f.quat[0][1:4];j=f.og(x0,x1,ys,5)&~a&~b&(np.hypot(f.x-cx,f.Y-cy)>qr+5)&(f.Y<cy+qr*.6)&(f.Y>9)
    if n in('2x4','3x5','5x7'):
        j=binary_opening(j,np.ones((3,3)));lb,k=label(j)
        for i in range(1,k+1):
            if (lb==i).sum()>=14: f.jours|=lb==i
        f.verre|=f.jours
    if f.pan:
        if f.fan: hors=lambda m:f.fan[0]>=118-m
        else: hors=lambda m:~f.og(*f.arc,m)
        f.hors=hors;q=2 if n=='1x4' else 6
        c=hors(-2.2)&(f.X>q)&(f.Y<f.H-q)&(f.Y>f.pan);f.creux=binary_opening(c,np.ones((3,3)))
        if n!='1x4':
            px,py={'2x4':(11.5,f.H-11.5),'3x5':(15.5,143.5),'5x7':(22,f.H-22),'8x4':(20,f.H-20)}[n];s_={'2x4':.75,'3x5':1,'5x7':1.7,'8x4':1.7}[n];p=np.hypot(f.X-px,f.Y-py)<3*s_
            for dx,dy in((0,3),(0,-3),(3,0),(-3,0)): p|=np.hypot(f.X-px-dx*s_,f.Y-py-dy*s_)<2.75*s_
            f.pq=[(p,py)]
    return f
def ombres(f):
    """renvoie k (ombre peinte, neutre) et la carte des parties : 0 cadre, 1 fond, 2 filet"""
    k=np.ones((f.H,f.W));part=np.zeros((f.H,f.W),int);xx,yy=f.xx,f.yy
    d,(iy,ix)=edt(~f.verre,return_indices=True);l=-(ix-xx)/np.maximum(d,1)*.55+(yy-iy)/np.maximum(d,1)*.83;a=0
    for w,cl,om in[(1.05,1.02,.44),(1.0,1.42,.86),(1.45,.66,.60)]:
        m=(d>a)&(d<=a+w);k=np.where(m,np.where(l>.30,cl,np.where(l<-.30,om,(cl+om)/2)),k);
        if a>1 and a<2: part[m]=2
        a+=w
    if f.pan:
        c=f.creux;part[c]=1;d=edt(c);k=np.where(c,np.where(d<=1,.30,np.where(d<=2.3,.56,np.where(d<=3.3,1.16,.97))),k)
        for p,py in f.pq:
            an=(edt(~p)<=1.1)&~p;k=np.where(an,np.where(f.Y>py,.80,1.34),k);k=np.where(p,np.where(p&~np.vstack([p[:1],p[:-1]]),.32,.50),k)
        g0,g1,g2=~f.hors(-2.2),~f.hors(-1),~f.hors(1);z=f.Y>10;k=np.where(g0&~g1&z,.48,k);m=g1&~g2&z;k=np.where(m,np.where((f.Y>90)|(xx<f.W/2),1.24,1.02),k);part[m]=2
    bd=np.minimum(f.X,f.H-f.Y);k=np.where(bd<1,.72,k);k=np.where((bd>=1)&(bd<2),1.14,k);return k,part
_e=X.G['enduit'];GM=float(_e.mean())
def verre(f,motif,pal):
    P,b1,b2,ac,co=PAL[pal];v=np.tile(P[1],(f.H,f.W,1));pl=np.zeros((f.H,f.W),bool);fer=pl.copy();xx,yy=f.xx,f.yy;yb=(f.H-1-yy)%256
    def teinte(id_,z):
        h=(np.abs(id_)*2654435761%4294967291);v[z]=(P[h%6]*(1+((h//7)%5-2)*.018)[...,None])[z]
    def bord(z,e,haut):
        dz=edt(z);bb=z&(dz<=e);q=z&(dz>e)&(dz<=e+1);seg=np.where(f.Y>haut,0,yb//8);v[bb]=np.where((seg%4==1)[...,None],b2,np.where(((seg%4==3)|(f.Y>haut))[...,None],b1,P[1]))[bb];pl[bb]=((yb%8==0)&(f.Y<=haut))[bb];pl[q]=True;return z&(dz>e+1)
    def cell(id_,z): L=(id_!=np.roll(id_,-1,1))|(id_!=np.roll(id_,-1,0));pl[z]=L[z]
    for n_,(z,c,ys,e) in enumerate(f.lan):
        n_=int(c)*3+int(c>=f.W/2)
        U=xx-int(floor(c));u=-np.abs(U);mil=48 if ys<1e8 else 0
        if motif=='Clair':
            lb_=n_*7+3+(int(f.Y[z].min())%256//16)*37;teinte(np.full(U.shape,lb_),z);dg=(U-int(U[z].min())+yb)%64;v[z&(dg<7)]*=1.05;v[z&(dg>=10)&(dg<12)]*=1.05
        elif motif=='Losanges':
            w=yb//2-4;a,b=u+w,u-w;teinte((a//8)*31+(b//8)*17+n_*7+(U>0)*3,z);fa,fb=a%8,b%8;v[z]=(v*np.where((fa>=6)|(fb<=1),1.045,np.where((fa<=1)|(fb>=7),.94,1))[...,None])[z];pl[z]=((fa==0)|(fb==0))[z]
            if ys<1e8: v[z&(f.Y<ys+4)&(np.abs(u)*2+np.abs((f.Y-16)%64-32)<8)]=ac;v[z&(f.Y<ys+4)&(np.abs(u)*2+np.abs((f.Y-16)%64-32)<3)]=co
        elif motif=='Carreaux':
            a,b=(U+400)//8,yb//16;teinte(a*31+b*17+n_*7,z);fa,fb=(U+400)%8,yb%16;pl[z]=((fa==0)|(fb==0))[z];v[z]=(v*np.where((fa==1)|(fb==15),1.05,np.where((fa==7)|(fb==1),.93,1))[...,None])[z]
            m=(np.minimum(fa,8-fa)+np.minimum(fb,16-fb)<=2)&(((U+404)//8+((yb+8)%256)//16)%2==0);v[z&m]=ac;pl[z&m]=False
        elif motif=='Cives':
            D=12;r0=np.floor(yb/12.8).astype(int);cx=np.round(U/D-.5*(r0%2==0)*0)*D if e==3 else np.round(U/D)*D;cx=np.round((U-6*((r0%2)))/D)*D+6*(r0%2);dx,dy=U-cx,yb-np.floor((r0+.5)*12.8);R=np.hypot(dx,dy);teinte((cx.astype(int)+300)*31+r0*17,z&(R<5.6));v[z&(R>=5.6)]=b1;pl[z]=((R>=5.0)&(R<6.0))[z]
            g=(R<5)&(R>=2.6)&(R<3.6);v[z&g]*=.91;v[z&(R<1.3)]*=.88;v[z&(R<4.6)&(R>=3.6)&(dx-dy*-1<-3)]*=1.05
            m=z&(R<5)&(cx==6*(r0%2))&(r0%4==2);v[m]=np.where((R<2.4)[...,None],co,ac)[m]
        elif motif=='Étoiles':
            a,b=(U+400)//16,yb//16;teinte(a*31+b*17+n_*5+((U+400)%16>8)*3,z);dx,dy=(U+408)%16-8,yb%16-8;dx2,dy2=(U+400)%16-8,(yb+8)%16-8
            s_=(np.sqrt(np.abs(dx))+np.sqrt(np.abs(dy))<2.75);o=(np.sqrt(np.abs(dx))+np.sqrt(np.abs(dy))<3.45)&~s_
            pl[z]=(((dx==0)|(dy==0))&~s_)[z];pl[z&o]=True;v[z&s_]=ac;v[z&(np.abs(dx)+np.abs(dy)<2)]=co
        elif motif=='Vagues':
            q=(U if c<f.W/2+1 else -U)+4.2*np.sin(2*pi*(yb-8)/64);a=np.floor((q+4.5)/9).astype(int);b=np.floor((yb+a*17+3*np.cos(q/3))/32).astype(int);id_=(a+50)*31+(b+50)*17;teinte(id_+n_,z);cell(id_,z);v[z&((id_)%7==0)]=b1*1.03;v[z&((id_)%7==3)]=(b2*.6+P[2]*.4)
        else:                                                           # fuseaux : amandes emboitees
            co_=np.cos(2*pi*(yb-9)/32);best=np.full(U.shape,99.);id_=np.zeros(U.shape,int)
            for i in range(-3,4):
                D=np.abs(U-i*8)-(4+(4.4 if i%2==0 else -4.4)*co_);m=D<best;best=np.where(m,D,best);id_=np.where(m,(i+9)*40+(np.floor((yb-9+(16 if i%2==0 else 0))/32).astype(int)%8)+2,id_)
            teinte(id_*7+n_,z);cell(id_,z);A_=z&(id_//40==9);v[A_]=ac;v[A_&(best<-3)]=co;v[z&(np.abs(id_//40-9)==2)]=b1*1.05
        if e: r=bord(z,e,ys-3 if ys<1e8 else -1)
        if ys<1e8:
            for y0 in range(32,f.H,32):
                if y0<ys-1: fer|=z&(np.abs(f.Y-y0)<1)
    for z,q_ in getattr(f,'acc',[]):
        v[z]=[P[0],b1,b2,ac,co][q_];pl[z]=False
    for z,cx,cy,r,n in f.quat:
        rq=np.hypot(f.x-cx,f.Y-cy);an=np.arctan2(f.Y-cy,f.x-cx);v[z]=P[0]*.99;pl[z]=False;s_=r/17
        dz=edt(z);bq=z&(dz<=(2.3 if r>16 else 1.5));qq=z&(dz>(2.3 if r>16 else 1.5))&(dz<=(3.3 if r>16 else 2.5));v[bq]=b1;pl|=qq
        if n==4: pl|=z&((np.abs(f.x-cx)<.8)|(np.abs(f.Y-cy)<.8))&(rq>6*s_)&(rq<13*s_)
        else: v[z&(rq>r*.62)&~bq&~qq]=b2;pl|=z&(np.abs(rq-r*.62)<.55);
        t=6.2*(s_ if n==4 else 1.0);v[z&(rq<t)]=ac;pl|=z&(rq>=t)&(rq<t+1.1);v[z&(rq<t*.48)]=co;pl|=z&(rq>=t*.48)&(rq<t*.48+.9)
    if f.fan:
        r,a=f.fan
        for i,z in enumerate(f.sec):
            if i<6:
                t=(a-30*i-15)/15;ph=np.clip((r-57)/50,0,1);l1=.40*np.sin(pi*ph**.8);l2=.74*np.sin(pi*np.clip(ph*1.05,0,1)**.62);at=np.abs(t);id_=np.where(at<l1*.45,1,np.where(at<l1,2,np.where(at<l2,np.where(t<0,3,4)+10*(r//17).astype(int),np.where(t<0,5,6)+10*((r+8)//17).astype(int))));teinte(id_*13+i,z);cell(id_,z);v[z&(id_==1)]=co;v[z&(id_==2)]=ac;m=z&((id_%10==3)|(id_%10==4));v[m]=(v*.45+b2*.55)[m]
                dz=edt(z);bb=z&(dz<=3);v[bb]=np.where((np.floor(r/10)%3==1)[...,None],b2,b1)[bb];pl[bb]=((r%10<1))[bb];pl|=z&(dz>3)&(dz<=4)
            else:
                id_=np.floor(a/20).astype(int)*3+(r>30)*50;teinte(id_*7,z);cell(id_,z);dz=edt(z);v[z&(r<16)]=ac;v[z&(r<9)]=co;pl|=z&((np.abs(r-16)<.6)|(np.abs(r-9)<.6));pl[z&(r<15)&(np.abs(r-9)>=.6)]=False;v[z&(dz<=3)]=b1;pl[z&(dz<=3)]=False;pl|=z&(dz>3)&(dz<=4)
    j=f.jours;v[j]=b1*1.04;pl[j]=False
    if f.w>=4:
        U=np.floor(f.X).astype(int);w=yb//2;p1,p2=U+w,U-w;teinte((p1//8)*31+(p2//8)*17,j);pl|=j&((p1%8==0)|(p2%8==0));dj=edt(j);v[j&(dj<=3)]=b1;pl[j&(dj<=3)]=False;pl|=j&(dj>3)&(dj<=4)
    v[j&(edt(j)<=1)]=b1*.8
    gr=X.G['enduit'][yb,xx%256];gr=gr.mean(-1) if gr.ndim==3 else gr;gr=gr/GM;v*=(1+(np.round((gr-1)*4)/4)*.35)[...,None]
    v=np.where(pl[...,None],PLOMB,v);v[fer]=c_(62,64,65);o=f.verre&np.vstack([~f.verre[:1],~f.verre[:-1]]);v[o]*=.80;return v
def fenetre(n,motif='Losanges',pal='Ambre et bleu',mat=('b_cadre','b_champ',None)):
    f=forme(n);k,part=ombres(f);t=[T_(m or mat[0]) for m in mat];A=[q[f.yy%q.shape[0],f.xx%q.shape[1]] for q in t]
    b=np.where((part==1)[...,None],A[1],np.where((part==2)[...,None],A[2],A[0]))*k[...,None];v=verre(f,motif,pal);return f,b,v
def plat(*a): f,b,v=fenetre(*a);return Image.fromarray(np.clip(np.where(f.verre[...,None],v,b),0,255).astype('uint8'))
ft=lambda k,g=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if g else ''),k)
def planche(out):
    B=('b_cadre','b_champ',None)
    R=[('1. MATIÈRES : cadre, fond et filet se peignent séparément',4,[('Brun ciré',('3x5',)),('Pierre blonde',('3x5','Losanges','Ambre et bleu',('blonde','blonde2',None))),('Menuiserie bleue',('3x5','Losanges','Tout clair',('menuiserie_bleue_cadre','menuiserie_bleue_champ',None))),('Pierre grise, fond Campan',('3x5','Losanges','Vert et or',('gris2','campan',None))),('Noyer, filet doré',('3x5','Losanges','Ambre et bleu',('bois_noyer_dore_cadre','bois_noyer_dore_champ','dorure_patinee')))]),
       ('2. MOTIFS DE VERRE',4,[(m,('3x5',m)) for m in('Carreaux','Cives','Étoiles','Vagues','Fuseaux')]),
       ('3. COULEURS DE VERRE',4,[(p,('3x5','Losanges',p,('blonde','blonde2',None))) for p in list(PAL)[1:]]),
       ('4. TAILLES',4,[('1 × 4',('1x4',)),('2 × 3',('2x3','Carreaux')),('2 × 4',('2x4',)),('5 × 7',('5x7',)),('Éventail 8 × 4',('8x4','','Feu'))])]
    LW=2160;I=[];
    for t,s,l in R:
        P_=[(n,plat(*a)) for n,a in l];s=4 if t[0]!='4' else 3;hm=max(p.height for _,p in P_)*s;im=Image.new('RGB',(LW,hm+100),(204,201,192));d=ImageDraw.Draw(im);d.rectangle((0,0,LW,44),fill=(29,28,27));d.text((14,9),t,font=ft(24),fill=(236,232,220));tot=sum(p.width*s for _,p in P_);g=(LW-tot)/(len(P_)+1);x=g
        for n,p in P_: q=p.resize((p.width*s,p.height*s),0);im.paste(q,(int(x),56+hm-q.height));d.text((x+q.width/2,62+hm),n,font=ft(22),fill=(30,28,26),anchor='ma');x+=q.width+g
        I.append(im)
    W_=Image.new('RGB',(LW,sum(i.height for i in I)));y=0
    for i in I: W_.paste(i,(0,y));y+=i.height
    W_.save(out)
CT=[0]
def masque(g,M,z,nm,x0,y0):
    H,W=M.shape
    for j in range(H):
        i=0
        while i<W:
            if M[j,i]:
                e=i
                while e<W and M[j,e]:e+=1
                g.quad((x0+i/32,y0+(H-j)/32,z),(x0+e/32,y0+(H-j)/32,z),(x0+e/32,y0+(H-j-1)/32,z),(x0+i/32,y0+(H-j-1)/32,z),nm,[(i/32,j/32),(e/32,j/32),(e/32,(j+1)/32),(i/32,(j+1)/32)]);i=e
            else:i+=1
def pose(g,x,y,*a):
    f,b,v=fenetre(*a);CT[0]+=1;c=CT[0];d,(iy,ix)=edt(~f.verre,return_indices=True);m=(a[3] if len(a)>3 else ('b_cadre',))[0]
    tex(f'c{c}',b);tex(f'v{c}',v[iy,ix]);tex(f't{c}',T_(m)*.5);tex(f'a{c}',T_(m));z=-.0625;bo=~f.verre
    masque(g,bo,z,f'c{c}',x,y);r=bo&(edt(bo)<=2.1)
    for s in(1,2,3,4): masque(g,r,z-s/32,f't{c}',x,y)
    masque(g,d<=7,z-5/32,f'v{c}',x,y);g.box(x,y,-.3,x+f.w,y+4.5/32,.075,f'a{c}')
def salle(out):
    g=G();g.quad((-1,0,-1),(19,0,-1),(19,0,9),(-1,0,9),'parquet',[(-1,-1),(19,-1),(19,9),(-1,9)])
    B=('blonde','blonde2',None);F=[(1,1,'3x5','Cives','Ambre et bleu',B),(5,2,'8x4','','Feu',B),(14,1,'3x5','Étoiles','Bleu profond',('gris2','campan','dorure_patinee'))]
    S={'3x5':(3,5),'8x4':(8,4)}
    for c in range(-1,19):
        for y in range(8):
            if any(x<=c<x+S[n][0] and b<=y<b+S[n][1] for x,b,n,*_ in F): continue
            g.box(c,y,-1,c+1,y+1,0,'gap')
    for x,b,n,*r in F: pose(g,x,b,n,*r)
    g.rendu(out,(14.2,3.3,8.0),(8.6,3.6,0),68,1800,850,sI=0,amb=1.,aod=.35,ss=2,ao=16)
if __name__=='__main__': salle('/home/claude/ateliers1896/outils/toiles/vitraux-biais.png')
