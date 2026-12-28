"""Image des meubles compiles, lus comme le jeu les lit : voir.py sortie.png nom:lacet:tangage:zoom ..."""
import sys,json,struct,gzip,pathlib
import numpy as np
from PIL import Image
import mb
from mb import M
import os;S=pathlib.Path(os.environ.get('RES') or pathlib.Path(__file__).resolve().parents[2]/'src/main/resources')
J={m['id']:m for m in json.load(open(S/'ateliers1896/meubles.json'))['meubles']};b=gzip.decompress((S/'ateliers1896/meubles.bin').read_bytes());o=4;F={}
for _ in range(struct.unpack_from('>i',b,0)[0]):
    n,=struct.unpack_from('>H',b,o);nom=b[o+2:o+2+n].decode();o+=2+n;k,=struct.unpack_from('>i',b,o);o+=4;L=[]
    for i in range(k): L.append(struct.unpack_from('>BBB12f8f',b,o));o+=83
    F[nom]=L
PL=[np.array(Image.open(p).convert('RGBA')) for p in sorted((S/'assets/ateliers1896/textures/block/meubles').glob('*.png'),key=lambda p:int(p.stem[8:]))]
def meuble(i,teintes={}):
    i,_,pl=i.partition('+');m=J[i];t=M();c=[(q['nom'],q['case']) for q in m['modeles']]
    if m['sorte']=='bout': c=[(i+'_droite',(0,0,0)),(i+'_gauche',(1,0,0))]
    if pl: c=[(n+'+'+pl,k) for n,k in c]
    for n,k in c:
        for f in F[n]:
            mt,p,fl=f[:3];v=np.array(f[3:15]).reshape(4,3)+k;uv=np.array(f[15:]).reshape(4,2)*1024;lo,hi=np.floor(uv.min(0)+1e-3).astype(int),np.ceil(uv.max(0)-1e-3).astype(int);hi=np.maximum(hi,lo+1);px=PL[p][lo[1]:hi[1],lo[0]:hi[0]].astype(float);px[...,:3]*=np.array([int(m['hauts'][mt][z:z+2],16) for z in(0,2,4)])/255*(.5 if fl&4 else 1)
            t.f.append(((v-[.5,0,.5])*[-16,16,-16],px.astype('uint8'),(uv-lo)/(hi-lo),(1 if fl&1 else 0) if fl&2 else 5 if fl&1 else 3))
    return t
if __name__=='__main__':
    q=[x.split(':') for x in sys.argv[2:]];W=480;I=Image.new('RGB',(W*5,W*((len(q)+4)//5)))
    for n,(i,l,a,z) in enumerate(q): I.paste(mb.rendu(meuble(i),W,W,lac=float(l),tan_=float(a),zoom=float(z)),(n%5*W,n//5*W))
    I.save(sys.argv[1])

