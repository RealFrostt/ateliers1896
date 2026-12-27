from sa import *
import subprocess,os
def st(n):
    choisir(1);jv.KO='/tmp/e/k/o3';os.environ['JAVA_TOOL_OPTIONS']=f'-Dstyle={n}'
    # bois tourne : meme teinte, fil beaucoup plus calme
    for k,s in(('t_p','v_cadre'),('t_d','v_champ')):
        a=X.T['bois_brun_cire_'+s[2:]].astype(float);m=a.reshape(-1,3).mean(0);tex(k,m*(1.04 if k=='t_p' else 1)+(a-m)*.42)
def garde(n,out):
    st(n);w=Mo();C=('v_cadre','v_champ','or','x') if n==0 else ('t_p','t_d','ore','x')
    for x in range(4): w.p('RAMPE',x,0,0,C)
    for y in range(4): w.p('COLONNE',5,y,0,C)
    for x in range(6,8): w.p('EPIS',x+.0 if 0 else x+1,0,0,C)
    w.g.quad((-3,0,-4),(12,0,-4),(12,0,5),(-3,0,5),'dalle',[(0,0),(15,0),(15,9),(0,9)])
    w.rendu(out,(1.6,3.3,4.4),(3.4,1.2,0),52,1000,760,sun=(-.5,.7,.55),sI=.5,amb=.85,aod=.8,ss=3)
def arches(n,out):
    st(n);w=Mo();C=('v_cadre','v_champ','or','x') if n==0 else ('t_p','t_d','ore','x')
    w.bloc(-1,0,-1,16,7,0,'enduit' if 'enduit' in TX and False else 'pierre_unie_10' if 'pierre_unie_10' in TX else 'mur')
    for x in(0,7,14):
        for y in range(6): w.p('COLONNE',x,y,0,C,0,2)
    for p,x in(('DENTELLE',1),('ACCOLADE',8)):
        for i in range(6):
            for j in range(3 if p=='DENTELLE' and n<3 else 4): w.p(p,x+i,(3 if p=='DENTELLE' else 2)+j,0,C,0,2,0,6,i,j)
    w.g.quad((-3,0,0),(18,0,0),(18,0,7),(-3,0,7),'parquet',[(0,0),(21,0),(21,7),(0,7)])
    w.rendu(out,(6.2,3,10.4),(7.5,3.1,0),62,1000,620,sun=(-.45,.55,.7),sI=.5,amb=.85,aod=.8,ss=3)
def goth2(n,out):
    st(n)
    if n==0: jv.KO='/tmp/e/k/o'
    w=Mo();B=('v_cadre','v_champ','or' if n==0 else 'v_champ','x')
    for x in range(9):
        for y in range(4): w.p('LAMBRIS' if x<3 or x>5 else 'GOTHIQUE',x,y,-1,('v_cadre','v_champ','v_champ','x') if x<3 or x>5 else B)
    w.g.quad((-1,0,0),(10,0,0),(10,0,4),(-1,0,4),'parquet',[(0,0),(11,0),(11,4),(0,4)])
    w.rendu(out,(4.5,2.2,5.6),(4.5,1.95,0),64,1300,680,sun=(-.5,.45,.7),sI=.45,amb=.88,aod=.8,ss=3)
def salle2(n,out):
    st(2);w=Mo();L=16;H=8;Z=7
    if n==0: jv.KO='/tmp/e/k/o2'
    B=('v_cadre','v_champ','v_champ','x');C=('v_cadre','v_champ','ore','x')
    w.g.quad((0,0,0),(L,0,0),(L,0,Z),(0,0,Z),'parquet',[(0,0),(L,0),(L,Z),(0,Z)])
    def mur(p,a,tour):
        for i in range(a):
            x,z=p(i)
            for y in range(H):
                if n and tour==0 and i%5==0 and y<H-1: w.p('PILASTRE',x,y,z,B,tour,15)
                elif y<2: w.p('LAMBRIS',x,y,z,B,tour,15)
                elif y==H-1: w.p('CORNICHE',x,y,z,B,tour,15)
                else: w.bloc(x,y,z,x+1,y+1,z+1,'papier_ovale_vert')
    mur(lambda i:(i,-1),L,0);mur(lambda i:(-1,i),Z,3);mur(lambda i:(L,i),Z,1)
    if not n:
        for x in(0,5,10,15):
            for y in range(H-1): w.p('COLONNE',x,y,0,C,0,2)
    for x in range(L):
        for z in range(0,Z): w.p('PLAFOND_CAISSONS',x,H,z,B)
    w.rendu(out,(8,2.6,11.2),(8,3.95,0),66,1500,850,sun=(0,1,0),sI=.0,amb=1.12,aod=.8)
if __name__=='__main__':
    from PIL import Image,ImageDraw,ImageFont
    P=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
    def coller(fs,ts,out):
        i=[Image.open(f) for f in fs];l,h=i[0].size;W=Image.new('RGB',((l+20)*len(i)-20,h+56),(30,28,26));d=ImageDraw.Draw(W)
        for k,a in enumerate(i): W.paste(a,(k*(l+20),56));d.text((k*(l+20)+18,10),ts[k],font=P,fill=(235,228,214))
        W.save(out)
    T=('AVANT (0.11.0)','A : mêmes formes, bois calmé','B : formes de menuiserie')
    for n in(0,1,2): garde(n,f'g{n}.png');arches(n,f'h{n}.png')
    for n in(0,2): goth2(n,f'i{n}.png');salle2(n,f'j{n}.png')
    coller(['g0.png','g1.png','g2.png'],T,'F1.png');coller(['h0.png','h1.png','h2.png'],T,'F2.png')
    coller(['i0.png','i2.png'],('AVANT (0.11.0), à côté du lambris','APRÈS : même dessin que le lambris'),'F3.png');coller(['j0.png','j2.png'],('AVANT (proposition précédente)','APRÈS : pilastres dans le mur'),'F4.png')
    W=Image.new('RGB',(2000,2110));y=0
    for f in('F1','F2','F3','F4'): a=Image.open(f+'.png');a=a.resize((2000,int(a.height*2000/a.width)));W.paste(a,(0,y));y+=a.height+6
    W.crop((0,0,2000,y)).save('fin4.png');print(y)
