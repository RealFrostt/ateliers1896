"""Controle d'un meuble : python3 controle.py dossier_du_meuble [autres dossiers...]
Lit <id>_seul/_gauche/_milieu/_droite (ou <id> seul), avec _bas/_haut en plus si le meuble depasse 2 blocs. Formats : Java Block/Item (.json) ou faces libres (.faces.json).
Ecrit controle_<id>.png dans le dossier et affiche, par variante : nombre de faces, envers visibles, fentes, faces superposees, couleurs hors palette, raccords.
Il faut python3, numpy, scipy, pillow et gcc."""
import sys,json,pathlib,re
import numpy as np
from math import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
ICI=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(ICI))
import oeil
TE=next((json.load(open(p)) for p in(ICI/'teintes.json',ICI.parent/'teintes.json',ICI.parent/'modeles_originaux/teintes.json') if p.exists()),{})
TONS={int(c.lstrip('#'),16) for v in TE.values() for c in v if isinstance(c,str)}
def tourner(v,r):
    o=np.array(r.get('origin',[8,8,8]),float);A=dict(x=r.get('x',0),y=r.get('y',0),z=r.get('z',0)) if 'angle' not in r else {r['axis']:r['angle']};p=v-o
    for k in 'xyz':
        a=radians(A.get(k,0));c,s=cos(a),sin(a)
        if a: p=p@{'x':np.array([[1,0,0],[0,c,s],[0,-s,c]]),'y':np.array([[c,0,-s],[0,1,0],[s,0,c]]),'z':np.array([[c,s,0],[-s,c,0],[0,0,1]])}[k]
    return p+o
def lire(f):
    j=json.load(open(f));o=[];im={}
    def tex(n):
        n=n.split('/')[-1].split(':')[-1]
        if n not in im: im[n]=np.asarray(Image.open(f.parent/(n if n.endswith('.png') else n+'.png')).convert('RGBA'))
        return im[n]
    if 'elements' not in j:                                     # faces libres
        for q in j['faces']: o.append((np.array(q['p'],float)/16,tex(j['texture']),np.array(q['uv'],float),1 if q.get('double') else 0,False))
        return o
    for e in j['elements']:
        (x0,y0,z0),(x1,y1,z1)=e['from'],e['to'];F=dict(north=[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],south=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],west=[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],east=[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],up=[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],down=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])
        for k,q in e['faces'].items():
            u0,v0,u1,v1=[a/16 for a in q['uv']];uv=np.roll(np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),-(q.get('rotation',0)//90),0);v=np.array(F[k],float)
            if 'rotation' in e: v=tourner(v,e['rotation'])
            o.append((v/16,tex(j['textures'][q['texture'].lstrip('#')]),uv,0,False))
    return o
def dec(Q,x=0,y=0,z=0): return [(q[0]+np.array([x,y,z],float),*q[1:]) for q in Q]
def region(q):
    im,uv=np.asarray(q[1]),q[2];h,w=im.shape[:2];a,b=uv.min(0),uv.max(0);x0,y0=int(a[0]*w+1e-4),int(a[1]*h+1e-4);x1,y1=max(x0+1,ceil(b[0]*w-1e-4)),max(y0+1,ceil(b[1]*h-1e-4));return im[y0:y1,x0:x1]
def yeux(o,mur=False,n=12):
    for d in(.55,1.1,2.4):
        for y in(-.9,-.3,.2,.6,1.1,1.62,2.5,3.6):
            for k in range(n):
                t=2*pi*(k+.31)/n;R=o.R*.72+d*.5;E=np.array([o.c[0]+sin(t)*R,y,o.c[2]+cos(t)*R])
                if mur and E[2]>.85 or ((E>o.lo-.08)&(E<o.hi+.08)).all(): continue
                yield E,np.array([o.c[0],min(max(o.lo[1],y*.6),o.hi[1]),o.c[2]])
def examiner(Q,mur=False,W=280):
    o=oeil.Oeil(Q);env=(0,None);fen=(0,None)
    for E,c in yeux(o,mur):
        i,z,_=o.voir(E,c,62,W);j,w,_=o.voir(E,c,62,W,traverse=1);n=int(((i<0)&~(w<z*1.002)).sum())
        if n>env[0]: env=(n,(E,c))
        s=i!=0;f=nd.binary_closing(np.pad(s,4),np.ones((5,5)))[4:-4,4:-4]&~s;l,k=nd.label(f,np.ones((3,3)));t=nd.sum(f,l,range(1,k+1)) if k else [0];m=int(max(t))
        if m>fen[0]: fen=(m,(E,c))
    return o,env,fen
def doubles(Q):
    """faces dans le meme plan, tournees pareil, qui se recouvrent : elles scintillent en jeu"""
    P=[]
    for q in Q:
        v=q[0]*16;n=np.cross(v[2]-v[0],v[3]-v[1]);l=np.linalg.norm(n)
        if l>1e-6 and (region(q)[...,3]>127).all(): n=n/l;P.append((n,n@v[0],v))
    k=0
    for a in range(len(P)):
        for b in range(a):
            if P[a][0]@P[b][0]>.9999 and abs(P[a][1]-P[b][1])<.02:
                n=P[a][0];u=np.eye(3)[np.abs(n).argmin()];u=np.cross(n,u);u/=np.linalg.norm(u);w=np.cross(n,u);A,B=[np.c_[p[2]@u,p[2]@w] for p in(P[a],P[b])];d=np.minimum(A.max(0),B.max(0))-np.maximum(A.min(0),B.min(0));k+=bool((d>.3).all())
    return k
def section(Q,x):
    """bords qui touchent le plan de raccord x (en pixels) : ils doivent etre les memes chez le voisin"""
    S=set()
    for q in Q:
        v=q[0]*16
        if np.ptp(v[:,0])<.02: continue
        for a in range(4):
            p,r=v[a],v[(a+1)%4]
            if abs(p[0]-x)<.02 and abs(r[0]-x)<.02 and np.linalg.norm(r-p)>.05: S.add(tuple(sorted([tuple((p[1:]*10).round().astype(int).tolist()),tuple((r[1:]*10).round().astype(int).tolist())])))
    return S
def assis():
    b=lambda a,c,col:[(np.array(f,float)/16,np.full((1,1,4),(*col,255),'uint8'),np.array([(0,1),(1,1),(1,0),(0,0)],float),0,True) for f in(lambda x0,y0,z0,x1,y1,z1:[[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]])(*a,*c)]
    return lambda h:b((.5,h,6.1),(15.5,h+11.25,9.9),(60,110,66))+b((4.2,h+11.25,4.2),(11.8,h+18.75,11.8),(190,150,125))+b((4.2,h,-5.1),(11.8,h+3.75,6.1),(34,34,40))
def meuble(d):
    d=pathlib.Path(d);i=d.resolve().name;F={}
    for f in sorted(d.glob('*.json')):
        n=re.sub(r'\.faces$','',f.stem)
        if not n.startswith(i): continue
        r=[x for x in n[len(i):].split('_') if x];v=next((x for x in r if x in('seul','gauche','milieu','droite')),'seul');h=1 if any(x in('haut','rideaux','ciel') for x in r) else 0;F.setdefault(v,[]).extend(dec(lire(f),y=h))
    if not F: print(i,': aucun modele');return
    mur=min(q[0][:,2].min() for q in F[next(iter(F))])>.5;L=[];print(f'== {i}')
    for v,Q in F.items():
        hors=0
        if TONS:
            vus={}
            for q in Q:
                a=np.asarray(q[1]);k=id(a)
                if k not in vus: vus[k]=1;p=a[a[...,3]>0][:,:3].astype(int);c=np.unique(p[:,0]<<16|p[:,1]<<8|p[:,2]);hors+=len([x for x in c.tolist() if x not in TONS])
        o,env,fen=examiner(Q,mur);s=(o.hi-o.lo)*16;print(f'  {v:7} {len(Q):4} faces | {s[0]:.1f} x {s[1]:.1f} x {s[2]:.1f} px | envers visibles {env[0]} | fentes {fen[0]} | superposees {doubles(Q)} | couleurs hors palette {hors}')
        k=max(o.R,.3)
        for E in((.95,.7,-1.8),(-1.3,.9,1.4),(.6,-1.5,-1.2)): L.append((f'{v} {len(Q)} f.',o,o.c+np.array(E)*k,o.c,58))
        for t,x in(('pire envers',env),('pire fente',fen)):
            if x[0]>25: L.append((f'{v} : {t}',o,*x[1],62))
    if {'gauche','milieu','droite'}<=set(F):                    # gauche = est, x+
        a={'droite x=16':section(F['droite'],16),'milieu x=0':section(F['milieu'],0),'milieu x=16':section(F['milieu'],16),'gauche x=0':section(F['gauche'],0)};ref=a['milieu x=0'];ok=all(s==ref for s in a.values()) and ref
        print('  raccords :','identiques' if ok else 'DIFFERENTS '+', '.join(f'{k} {len(s^ref)} bords' for k,s in a.items() if s!=ref) if ref else 'milieu ne touche pas x=0')
        for n in(2,5): Q=dec(F['droite'])+[q for k in range(1,n-1) for q in dec(F['milieu'],x=k)]+dec(F['gauche'],x=n-1);o,env,fen=examiner(Q,mur,340);print(f'  rangee de {n} : envers visibles {env[0]} | fentes {fen[0]}');k=o.R;L+=[(f'rangee de {n}',o,o.c+np.array([.5,.5,-1.7])*k,o.c,58)]+([(f'rangee de {n} : pire fente',o,*fen[1],62)] if fen[0]>25 else [])
    if re.match('fauteuil|chaise|canape|ban|pouf|tabouret',i) and 'haut' not in i.split('_')[1:2]:
        Q=F.get('seul') or F['milieu'];z=[q[0][:,1].mean()*16 for q in Q if np.ptp(q[0][:,1])<.01 and np.ptp(q[0][:,0])*np.ptp(q[0][:,2])>.08 and abs(q[0][:,0].mean()-.5)<.35 and q[0][:,1].mean()<.8 and np.cross(q[0][2]-q[0][0],q[0][3]-q[0][1])[1]>0];h=(max(z) if z else 9)-1;o=oeil.Oeil(Q+assis()(h));L.append((f'joueur assis, hanche a {h:.1f}',o,o.c+np.array([.9,.5,-1.6])*o.R*1.05,o.c,58))
    W=360;c=5;I=Image.new('RGB',(W*c,W*((len(L)+c-1)//c)))
    for k,(t,o,E,p,fov) in enumerate(L):
        q=Image.fromarray(o.voir(E,p,fov,W*2,coul=True,traverse=1)[2]).resize((W,W),Image.BOX);ImageDraw.Draw(q).text((6,4),t,fill=(255,255,200));I.paste(q,(k%c*W,k//c*W))
    I.save(d/f'controle_{i}.png')
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit(__doc__)
    for d in sys.argv[1:]: meuble(d)
