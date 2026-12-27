from acc import *
import jv
for k in('papier_ovale_vert','parquet','laiton_vieilli','laiton','bronze','enduit','pierre_unie_10'): 
    if k in X.T: tex(k,X.T[k])
tex('plm',TX['v_champ'])
def choisir(ap):
    jv.KO='/tmp/e/k/o2' if ap else '/tmp/e/k/o'
    T=AP if ap else AV
    for n,k in zip(N,('dalle','dalle2','prune','ocre','griot','rose')): tex(k,T[n])
    for n in ANC: tex(n,T[n])
    for k in[k for k in TX if '@' in k]: del TX[k]
    o=TX['or'].astype(float);g_=o.mean(2,keepdims=True);tex('ore',(o*.80+g_*.20)*np.array([.86,.78,.70]))
def salle(ap,out):
    choisir(ap);w=Mo();L=16;H=8;Z=7
    B=('v_cadre','v_champ','or','x') if not ap else ('v_cadre','v_champ','v_champ','x');C=('v_cadre','v_champ','or','x') if not ap else ('v_cadre','v_champ','ore','x')
    w.g.quad((0,0,0),(L,0,0),(L,0,Z),(0,0,Z),'parquet',[(0,0),(L,0),(L,Z),(0,Z)])
    def mur(p,a,tour):
        for i in range(a):
            x,z=p(i)
            for y in range(H):
                if y<2: w.p('LAMBRIS',x,y,z,B,tour,15)
                elif y==H-1 and ap: w.p('CORNICHE',x,y,z,B,tour,15)
                else: w.bloc(x,y,z,x+1,y+1,z+1,'papier_ovale_vert')
    mur(lambda i:(i,-1),L,0);mur(lambda i:(-1,i),Z,3);mur(lambda i:(L,i),Z,1)
    for x in(0,5,10,15):
        for y in range(H-1): w.p('COLONNE',x,y,0,C,0,2)
    for x in range(L):
        for z in range(0,Z):
            if ap: w.p('PLAFOND_CAISSONS',x,H,z,B)
            else: w.p('PLANCHER',x,H,z,('v_cadre','v_champ','v_champ','x'))
    w.rendu(out,(8,2.6,11.2),(8,3.95,0),66,1500,850,sun=(-.2,-.3,.9),sI=.28,amb=.98,aod=.8)
def marbre(ap,out):
    choisir(ap);w=Mo();L=16;H=8;Z=7
    RO=('rose','breche_doree','or','x') if not ap else ('rose','breche_doree','ore','x');BL=('blanc_veine','rouge_royal','or','x') if not ap else ('blanc_veine','rouge_royal','ore','x');CO=('rose','bronze','or','x') if not ap else ('rose','bronze','ore','x')
    for x in range(L):
        for y in range(H):
            p,m=('PLINTHE',RO) if y==0 else ('CIMAISE',RO) if y==1 else ('CORNICHE',RO) if y==H-1 else ('DEMI_LUNE',BL) if y>4 else ('PANNEAU',BL) 
            if x%5==0: p,m=('PANNEAU',BL) if 1<y<H-1 else (p,m)
            if x%5==0 and 1<y<H-1: w.bloc(x,y,-1,x+1,y+1,0,'blanc_veine')
            else: w.p(p,x,y,-1,m)
    for x in(0,5,10,15):
        for y in range(H-1): w.p('COLONNE',x,y,0,CO,0,2)
    for x in range(L):
        for z in range(Z):
            if not ap: w.p('SOL_LOSANGES',x,-1,z,('dalle','dalle2','prune','x'))
            else: w.p('SOL_CABOCHONS',x,-1,z,('dalle','prune','prune','x'))
    w.rendu(out,(8,4.6,11.4),(8,2.9,0),66,1500,850,sun=(-.35,.6,.8),sI=.45,amb=.9,aod=.8)
def goth(ap,out):
    choisir(ap);w=Mo();B=('v_cadre','v_champ','or' if not ap else 'ore','x')
    for x in range(6):
        for y in range(6): w.p('PLINTHE' if y==0 else 'CORNICHE' if y==5 else 'GOTHIQUE',x,y,-1,B)
    w.g.quad((-1,0,0),(7,0,0),(7,0,4),(-1,0,4),'parquet',[(0,0),(8,0),(8,4),(0,4)])
    w.rendu(out,(1.2,3,6.5),(3,3,0),58,1000,850,sun=(-.6,.45,.6),sI=.5,amb=.85,aod=.8)
if __name__=='__main__':
    for f,n in((salle,'A'),(marbre,'B'),(goth,'C')):
        for ap in(0,1): f(ap,f'/tmp/e/f/{n}{ap}.png')
    from PIL import Image,ImageDraw,ImageFont
    P=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
    for n,h in(('A',850),('B',850),('C',850)):
        i=[Image.open(f'{n}{a}.png') for a in(0,1)];l=i[0].width;W=Image.new('RGB',(l*2+20,h+56),(30,28,26));d=ImageDraw.Draw(W)
        for a in(0,1): W.paste(i[a],(a*(l+20),56));d.text((a*(l+20)+18,10),('AVANT (0.11.0)','APRÈS (proposition, non codée dans le mod)')[a],font=P,fill=(235,228,214))
        W.save(f'{n}.png')
