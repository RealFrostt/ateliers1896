from jv import *
BO=('v_cadre','v_champ','or','verre');BR=('v_cadre','griot','or','x');RO=('rose','ocre','or','x');OC=('ocre','griot','prune','x');SO=('dalle','dalle2','prune','x');FR=('prune','dalle','ocre','x');CO=('rose','bronze','prune','x');AN=('v_cadre','v_champ','or','x')
TX['bleu']=np.clip(TX['griot'][...,::-1]*np.array([.75,.95,.95]),0,255).astype('uint8');CB=('creme','bleu','laiton','x')
q=sys.argv[1:] or list('abc')
def sols(w,x0,x1,z0,z1,p='SOL_LOSANGES',m=SO,y=-1):
    for x in range(x0,x1):
        for z in range(z0,z1):
            if f'{x} {y} {z}' not in w.m: w.p(p,x,y,z,m)
if 'a' in q:      # escalier : panneaux inclines nouveaux, puis anciens
    w=Mo();N=7
    def pan(x0,haut,L=N):
        for i in range(L):
            for z in range(0,3): w.marche(x0+i,i,z,0,'creme')
            if i: w.g.box(x0+i,0,0,x0+i+1,i,3,'creme')
            c=haut
            for k,(p,m) in enumerate(c): w.p(p,x0+i,i+k,-1,m,0,5,0,1)
            w.bloc(x0+i,i+len(c),-1,x0+i+1,12,0,'mur');w.bloc(x0+i,-1,-1,x0+i+1,0,0,'mur') 
            w.p('RAMPE' if x0<10 else 'BALUSTRADE',x0+i,i+1,2,BO if x0<10 else CO)
    pan(0,[('PLINTHE',BO),('PANNEAU',BO),('PANNEAU',BO),('CIMAISE',BR),('INCRUSTE',OC)]);
    pan(12,[('PLINTHE',AN),('LAMBRIS',AN),('LAMBRIS',AN),('ENCADRE',BR),('ENCADRE',BR)])
    for x in range(-4,0):
        for y,(p,m) in enumerate([('PLINTHE',BO),('PANNEAU',BO),('PANNEAU',BO),('CIMAISE',BR),('INCRUSTE',OC)]): w.p(p,x,y,-1,m)
        w.bloc(x,5,-1,x+1,12,0,'mur')
    for x in range(7,12):
        for y,(p,m) in enumerate([('PLINTHE',AN),('LAMBRIS',AN),('LAMBRIS',AN),('ENCADRE',BR),('ENCADRE',BR)]): w.p(p,x,y,-1,m)
        w.bloc(x,5,-1,x+1,12,0,'mur')
    sols(w,-4,22,-1,8);w.rendu('/tmp/e/f/d1.png',(8,6.2,17),(8.4,4.4,0),62,2000,1000,sun=(-.35,.7,.8),sI=.5,amb=.85,aod=.9)
if 'b' in q:      # comme un tableau : pieces a demi dans le mur
    w=Mo();W=24;w.bloc(0,0,-1,W,12,0,'mur')
    for x in(0,7,14,23):
        for y in range(8): w.p('COLONNE',x,y,0,CO if x in(14,23) else BO,0,2)
    w.arc('DENTELLE',1,5,0,6,BO,3) if 0 else None
    def arc_(p,x,y,L,m,r):
        for i in range(L):
            for j in range(r): w.p(p,x+i,y+j,0,m,0,2,0,L,i,j)
    arc_('DENTELLE',1,5,6,BO,3);arc_('ACCOLADE',8,4,6,BO,4);arc_('DENTELLE',15,4,8,CO,4)
    for x in range(8,14):
        for y in range(1,4): w.p('CLAUSTRA',x,y,0,BO,0,2)
    for x in range(W): w.p('FRISE_CERCLES',x,8,0,BO,0,2);w.p('EPIS' if x<14 else 'CRETE',x,9,0,BO,0,2)
    for x in(2,5): w.p('CULOT',x,2,0,BO,0,2)
    for x in(17,20): w.p('CHAPITEAU_SUSPENDU',x,3,0,CO,0,2)
    for x in(3,4): w.p('CHAPITEAU',x,3,0,('rose','bronze','or','x'),0,2)
    sols(w,-1,W+1,0,6);w.rendu('/tmp/e/f/d2.png',(9,4.4,15.5),(11.6,5.1,0),66,2000,1000,sun=(-.5,.6,.7),sI=.5,amb=.85,aod=.9)
if 'c' in q:      # sols et bas de mur
    w=Mo()
    for x in range(-1,18):
        for y,(p,m) in enumerate([('PLINTHE',RO),('INCRUSTE',RO),('CIMAISE',RO),('INCRUSTE',OC),('INCRUSTE',OC),('INCRUSTE',OC),('CORNICHE',RO)]):
            if x%6==0: p,m='PILASTRE',RO
            w.p(p,x,y,-1,m)
    for x in range(1,17):
        for z in range(0,14):
            if z==0: w.p('FRISE_FILETS',x,-1,z,FR)
            b=lambda a,c,d,e:a<=x<c and d<=z<e
            if b(1,7,3,12): w.p('FRISE_ENTRELACS' if x in(1,6) or z in(3,11) else 'SOL_OPUS',x,-1,z,FR if x in(1,6) or z in(3,11) else SO)
            if b(9,16,4,9): w.p('MEDAILLON',x,-1,z,FR)
            if z==12 and x>8: w.p('FRISE_GRECQUE' if x<13 else 'FRISE_LOSANGES',x,-1,z,FR)
    sols(w,-1,18,0,15);w.rendu('/tmp/e/f/d3.png',(7.5,6.2,16.5),(8.2,.6,4.5),62,2000,1000,sun=(-.45,.75,.6),sI=.5,amb=.85)
if 'd' in q:
    w=Mo();L=[('PANNEAU',BO),('INCRUSTE',OC),('GOTHIQUE',BO),('PLINTHE',RO),('CIMAISE',CB),('CORNICHE',BO),('PILASTRE',RO),('DEMI_LUNE',OC),('LAMBRIS',AN),('ENCADRE',BR)]
    for i,(p,m) in enumerate(L):
        for y in range(2 if p in('GOTHIQUE','PILASTRE') else 1): w.p(p,i*2,y,0,m,0,15)
    sols(w,-2,22,-3,4);w.rendu('/tmp/e/f/d4.png',(9.5,4,14),(9.5,.6,0),48,2000,560,sun=(-.45,.75,.6),sI=.5,amb=.85,ss=3)
