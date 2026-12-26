"""Les formes : une seule description sert aux modeles, aux collisions et aux etats.
Boites en seizemes de bloc : (x0,y0,z0,x1,y1,z1,texture,faces,cache). Le dos est au nord (z=0), la face au sud."""
P=lambda a,b,t='p',faces=None,cache=None:(*a,*b,t,faces,cache)   # faces : seulement celles-ci ; cache : cote dont le voisin plein les masque
CORN=((0,3,3),(3,6,5),(6,8,6),(8,12,10),(12,16,12))
PLIN=((0,6,4),(6,8,3),(8,9,2))
def moulure(prof):
    droit=[P((0,a,0),(16,b,d),'mh') for a,b,d in prof]
    ouest=[P((0,a,d),(d,b,16),'mh') for a,b,d in prof]
    return {'droit':droit,'int':droit+ouest,'ext':[P((0,a,0),(d,b,d),'mh') for a,b,d in prof]}
def rond(y0,y1,r,t='m'):
    q=round(r*.42*2)/2;c=8;h=round(r*.8*2)/2
    return [P((c-a,y0,c-b),(c+a,y1,c+b),t) for a,b in((r,q),(h,h),(q,r))]
BASE=[P((1,0,1),(15,4,15),'m')]+rond(4,7,7)+rond(7,9,6)
CHAP=rond(4,6,6)+rond(6,11,5.5)+rond(11,13,7)+[P((0,13,0),(16,16,16),'m')]
def balustre(cx,cz):
    o=[]
    for y0,y1,r in((2,3,1.75),(3,4.5,1),(4.5,8,1.75),(8,10,1.25),(10,12,.75),(12,13,1.5)): o.append(P((cx-r,y0,cz-r),(cx+r,y1,cz+r),'m'))
    return o
COTES=('south','west','north','east')
def tour(b,q):
    x0,y0,z0,x1,y1,z1,t,f,c=b
    k=lambda n:COTES[(COTES.index(n)+q)%4] if n in COTES else n
    for _ in range(q): x0,z0,x1,z1=16-z1,x0,16-z0,x1
    return (x0,y0,z0,x1,y1,z1,t,tuple(k(n) for n in f) if f else None,k(c) if c else None)
def lambris(v):
    """bloc plein, un panneau en creux sur chacun des quatre cotes. v : seul, bas, milieu, haut"""
    b=v in('seul','bas');t=v in('seul','haut');y0,y1=(3 if b else 0),(13 if t else 16)
    q0,q1=(y0+1 if b else 0),(y1-1 if t else 16);D=('south','west','east');D+=(('up',) if b else ())+(('down',) if t else ())
    F=[P((2,0,14),(14,16,14.01),'creux',('south',),'south')]
    if b:F+=[P((2,0,14),(14,3,16),'ch',('south','up','down')),P((2.5,3,14),(13.5,3.5,15.4),'arete_h',('south','up'),'south')]
    if t:F+=[P((2,13,14),(14,16,16),'ch',('south','up','down')),P((2.5,12.5,14),(13.5,13,15.4),'arete_h',('south','down'),'south')]
    F+=[P((2,y0,14),(2.5,y1,15.4),'arete',('south','east'),'south'),P((13.5,y0,14),(14,y1,15.4),'arete',('south','west'),'south')]
    B=('south','west','east','up','down')
    F+=[P((3.5,q0+(.5 if b else 0),14),(12.5,q1-(.5 if t else 0),14.7),'c',B,'south'),P((4.5,q0+(1.5 if b else 0),14.7),(11.5,q1-(1.5 if t else 0),15.6),'champ',B,'south')]
    F+=[P((0,0,14),(2,16,16),'c',('south','west','north','east','up','down'))]
    o=[tour(x,q) for q in range(4) for x in F]
    if t:o.append(P((2,13,2),(14,16,14),'c',('up',)))
    if b:o.append(P((2,0,2),(14,3,14),'c',('down',)))
    return o
def fenetre(haut,bas,gauche,droite):
    """1 = une fenetre continue de ce cote (demi petit-bois), 0 = dormant. Aucune boite n'en recouvre une autre."""
    e=lambda lie:.5 if lie else 2
    x0,x1=0 if gauche else 2,16 if droite else 14;y0,y1=0 if bas else 2,16 if haut else 14;o=[]
    if not gauche:o.append(P((0,0,6),(2,16,10),'c'))
    if not droite:o.append(P((14,0,6),(16,16,10),'c'))
    if not bas:o.append(P((x0,0,6),(x1,2,10),'ch'))
    if not haut:o.append(P((x0,14,6),(x1,16,10),'ch'))
    if gauche:o.append(P((0,y0,7),(.5,y1,9),'c'))
    if droite:o.append(P((15.5,y0,7),(16,y1,9),'c'))
    o.append(P((7.5,y0,7),(8.5,y1,9),'c'));g=.5 if gauche else 2;d=15.5 if droite else 14
    for a,b in([(0,.5)] if bas else [])+[(7.5,8.5)]+([(15.5,16)] if haut else []): o+=[P((g,a,7),(7.5,b,9),'ch'),P((8.5,a,7),(d,b,9),'ch')]
    return [P((.25,.25,7.75),(15.75,15.75,8.25),'verre',('north','south'))]+o
def tenture(v):
    o=[P((0,0,0),(16,16,1))]
    if v in('seul','bas'): o+=[P((0,0,1),(16,1,1.5),'frise'),P((0,3,1),(16,3.5,1.5),'frise')]
    if v in('seul','haut'): o+=[P((0,15,1),(16,16,1.5),'frise'),P((0,12.5,1),(16,13,1.5),'frise')]
    return o
V=('seul','bas','milieu','haut')
M={}                    # sous-modeles faits de boites
H=('south','west','north','east')
M['plein']={'cube':[P((0,0,0),(16,16,16))]}
M['escalier']={'droit':[P((0,0,0),(16,8,16)),P((8,8,0),(16,16,16),'p',H+('up',))],'int':[P((0,0,0),(16,8,16)),P((8,8,0),(16,16,16),'p',H+('up',)),P((0,8,8),(8,16,16),'p',('south','west','north','up'))],'ext':[P((0,0,0),(16,8,16)),P((8,8,8),(16,16,16),'p',H+('up',))]}
M['dalle']={'bas':[P((0,0,0),(16,8,16))],'haut':[P((0,8,0),(16,16,16))]}
M['dalle_v']={'demi':[P((0,0,0),(16,16,8))]}
M['muret']={'poteau':[P((4,0,4),(12,16,12))],'cote':[P((5,0,0),(11,14,8))],'inventaire':[P((4,0,4),(12,16,12)),P((5,0,0),(11,14,4)),P((5,0,12),(11,14,16))]}
M['pilier']={'droit':[P((2,0,2),(14,16,14),'pi')]}
M['panneau']={'mur':[P((0,0,0),(16,16,2))],'sol':[P((0,0,0),(16,2,16))],'plafond':[P((0,14,0),(16,16,16))]}
M['couches']={str(i):[P((0,0,0),(16,2*i,16))] for i in range(1,8)}
M['quart']={'y':[P((0,0,0),(8,16,8))],'bas':[P((0,0,0),(16,8,8),'ph')],'haut':[P((0,8,0),(16,16,8),'ph')]}
M['corniche']=moulure(CORN);M['plinthe']=moulure(PLIN)
M['colonne']={'seul':BASE[:1]+rond(4,6,6)+rond(6,11,5,'f')+rond(11,13,6)+CHAP[-1:],'bas':BASE+rond(9,16,5,'f'),'milieu':rond(0,16,5,'f'),'haut':rond(0,4,5,'f')+CHAP}
M['balustrade']={'de':[P((4,0,4),(12,16,12),'m')],'bras':[P((4,0,0),(12,2,8),'m'),P((3,14,0),(13,16,8),'m'),P((4,13,0),(12,14,8),'m')]+balustre(8,4),
 'inventaire':[P((4,0,0),(12,2,16),'m'),P((3,14,0),(13,16,16),'m'),P((4,13,0),(12,14,16),'m')]+balustre(8,4)+balustre(8,12)}
M['lambris']={v:lambris(v) for v in V}
M['tenture']={v:tenture(v) for v in V}
BITS=[(h,b,g,d) for h in(0,1) for b in(0,1) for g in(0,1) for d in(0,1)]
M['fenetre']={''.join(map(str,k)):fenetre(*k) for k in BITS}
# meubles : le modele vient de meubles/, seule la collision est decrite ici
SOLIDES={'banc':{'gauche':[(0,0,2,16,8,14),(0,8,2,3,12,14)],'milieu':[(0,0,2,16,8,14)],'droite':[(0,0,2,16,8,14),(13,8,2,16,12,14)]}}
ROT={'south':0,'west':90,'north':180,'east':270}
CARD={'north':0,'east':90,'south':180,'west':270}
def etats(f,m):
    """m(nom) donne le chemin d'un modele. Renvoie (blockstate, modele d'inventaire)."""
    a=lambda n,y=0,x=0:{'model':m(n),**({'y':y%360} if y%360 else {}),**({'x':x%360} if x%360 else {}),**({'uvlock':True} if y%360 or x%360 else {})}
    v={}
    if f=='plein': return {'variants':{'':a('plein_cube')}},m('plein_cube')
    if f=='escalier':
        for fa,y in(('east',0),('south',90),('west',180),('north',270)):
            for h in('bottom','top'):
                for s in('straight','inner_right','inner_left','outer_right','outer_left'):
                    n={'s':'escalier_droit','i':'escalier_int','o':'escalier_ext'}[s[0]];r=y+(-90 if s.endswith('left') else 0)
                    if h=='top': r=y+(90 if s.endswith('right') else 0)
                    v[f'facing={fa},half={h},shape={s}']=a(n,r,180 if h=='top' else 0)
        return {'variants':v},m('escalier_droit')
    if f=='dalle': return {'variants':{'type=bottom':a('dalle_bas'),'type=top':a('dalle_haut'),'type=double':a('plein_cube')}},m('dalle_bas')
    if f=='dalle_v': return {'variants':{**{f'cote={c}':a('dalle_v_demi',CARD[c]) for c in CARD},'cote=double':a('plein_cube')}},m('dalle_v_demi')
    if f=='muret': return {'multipart':[{'when':{'up':'true'},'apply':a('muret_poteau')}]+[{'when':{c:'true'},'apply':a('muret_cote',CARD[c])} for c in CARD]},m('muret_inventaire')
    if f=='barriere': return {'multipart':[{'apply':a('barriere_poteau')}]+[{'when':{c:'true'},'apply':a('barriere_cote',CARD[c])} for c in CARD]},m('barriere_inventaire')
    if f=='pilier': return {'variants':{'axis=y':a('pilier_droit'),'axis=z':a('pilier_droit',0,90),'axis=x':a('pilier_droit',90,90)}},m('pilier_droit')
    if f=='panneau': return {'variants':{**{f'facing={c}':a('panneau_mur',ROT[c]) for c in ROT},'facing=up':a('panneau_sol'),'facing=down':a('panneau_plafond')}},m('panneau_mur')
    if f=='couches': return {'variants':{**{f'layers={i}':a(f'couches_{i}') for i in range(1,8)},'layers=8':a('plein_cube')}},m('couches_1')
    if f=='quart':
        for i,(p,q) in enumerate((('nord','ouest'),('nord','est'),('sud','est'),('sud','ouest'))): v[f'arete={p}_{q}']=a('quart_y',90*i)
        for h in('bas','haut'):
            for c,y in(('nord',0),('est',90),('sud',180),('ouest',270)): v[f'arete={h}_{c}']=a(f'quart_{h}',y)
        return {'variants':v},m('quart_y')
    if f in('corniche','plinthe'):
        for c in ROT:
            for k,n,p in(('droit','droit',0),('int_ouest','int',0),('int_est','int',90),('ext_ouest','ext',0),('ext_est','ext',90)): v[f'coin={k},facing={c}']=a(f'{f}_{n}',ROT[c]+p)
        return {'variants':v},m(f'{f}_droit')
    if f=='colonne': return {'variants':{f'partie={p}':a(f'colonne_{p}') for p in V}},m('colonne_seul')
    if f=='balustrade': return {'multipart':[{'when':{'up':'true'},'apply':a('balustrade_de')}]+[{'when':{c:'true'},'apply':a('balustrade_bras',CARD[c])} for c in CARD]},m('balustrade_inventaire')
    if f=='lambris': return {'variants':{f'partie={p}':a(f'lambris_{p}') for p in V}},m('lambris_seul')
    if f=='tenture': return {'variants':{f'facing={c},partie={p}':a(f'tenture_{p}',ROT[c]) for c in ROT for p in V}},m('tenture_seul')
    if f=='fenetre': return {'variants':{f'axis={x},bas={B[b]},droite={B[d]},gauche={B[g]},haut={B[h]}':a(f'fenetre_{h}{b}{g}{d}',q) for x,q in(('x',0),('z',90)) for h,b,g,d in BITS for B in(('false','true'),)}},m('fenetre_0000')
    if f=='banc': return {'variants':{f'facing={c},place={p}':{k:v for k,v in a({'seul':'milieu'}.get(p,p),ROT[c]).items() if k!='uvlock'} for c in ROT for p in('seul','gauche','milieu','droite')}},m('milieu')
    raise KeyError(f)
NOMBRE={'plein':1,'escalier':80,'dalle':6,'dalle_v':10,'muret':64,'barriere':32,'pilier':6,'panneau':12,'couches':16,'quart':24,'corniche':40,'plinthe':40,'colonne':8,'balustrade':64,'lambris':4,'tenture':32,'fenetre':64,'banc':32}
NOMS={'plein':'','escalier':'Escalier','dalle':'Dalle','dalle_v':'Dalle verticale','muret':'Muret','barriere':'Barrière','pilier':'Pilier','panneau':'Panneau mince','couches':'Couches','quart':'Quart de bloc','corniche':'Corniche','plinthe':'Plinthe','colonne':'Colonne','balustrade':'Balustrade','lambris':'Panneau mouluré','tenture':'Tenture','fenetre':'Fenêtre à croisillons','banc':''}
# parents vanilla : seule leur structure est utilisee
VANILLA={'barriere_poteau':('fence_post',('texture',)),'barriere_cote':('fence_side',('texture',)),'barriere_inventaire':('fence_inventory',('texture',))}
