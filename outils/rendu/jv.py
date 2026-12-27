from vc import *
KO='/tmp/e/k/o'
class Mo:
    """monde de blocs, pour verifier le code Java du mod tel quel"""
    def __init__(s): s.l=[];s.m={};s.g=G()
    def p(s,piece,x,y,z,m,tour=0,cotes=1,mir=0,large=0,i=0,j=0): s.m[f'{x} {y} {z}']=m;s.l.append(f'P {piece} {x} {y} {z} {tour} {mir} {cotes} {large} {i} {j}')
    def arc(s,piece,x,y,z,L,m,rangs,tour=0):
        for i in range(L):
            for j in range(rangs): 
                if f'{x+i} {y+j} {z}' not in s.m: s.p(piece,x+i,y+j,z,m,tour,1,0,L,i,j)
    def bloc(s,x0,y0,z0,x1,y1,z1,m):
        for x in range(x0,x1):
            for y in range(y0,y1):
                for z in range(z0,z1): s.l.append(f'B {x} {y} {z}')
        s.g.box(x0,y0,z0,x1,y1,z1,m)
    def marche(s,x,y,z,f,m):
        s.l.append(f'M {x} {y} {z} {f}');s.g.box(x,y,z,x+1,y+.5,z+1,m);a=[(.5,0,1,1),(0,.5,1,1),(0,0,.5,1),(0,0,1,.5)][f];s.g.box(x+a[0],y+.5,z+a[1],x+a[2],y+1,z+a[3],m)
    def emet(s,dx=0,dz=0):
        r=subprocess.run(['java','-cp',KO,'Monde'],input='\n'.join(s.l),capture_output=True,text=True);print('\n'.join(l for l in r.stderr.split('\n') if 'Picked' not in l and l))
        for l in r.stdout.split('\n'):
            if not l: continue
            v=l.split();m=s.m[' '.join(v[:3])];f=list(map(float,v[3:23]));k_=int(v[23]);p=[tuple(f[3*i:3*i+3]) for i in range(4)];u=[tuple(f[12+2*i:14+2*i]) for i in range(4)]
            n=np.cross(np.subtract(p[2],p[0]),np.subtract(p[3],p[1]));
            
            b_=[int(t_) for t_ in v[:3]];an=np.abs(n);d_=(b_[0]%8,b_[2]%8) if an[1]>=max(an[0],an[2]) else (b_[2]%8,-b_[1]%8) if an[0]>an[2] else (b_[0]%8,-b_[1]%8);u=[(a_[0]+d_[0],a_[1]+d_[1]) for a_ in u]
            if k_>15: m=(('mur' if k_==16 else m[0]),);k_=0
            elif k_>7: k_-=8;m=s.m[f'{v[0]} {int(v[1])-1} {v[2]}']
            t=m[k_] if k_<len(m) and k_<4 else 'plomb'
            q=round(float(v[24])*20)/20
            if q!=1:
                nm=f'{t}@{q}'
                if nm not in TX: TX[nm]=(TX[t]*q).astype('uint8')
                t=nm
            p=[(q_[0]+dx,q_[1],q_[2]+dz) for q_ in p]
            s.g.tri(p[0],p[1],p[2],u[0],u[1],u[2],t);s.g.tri(p[0],p[2],p[3],u[0],u[2],u[3],t)
    def rendu(s,out,*a,**k): s.emet();s.g.rendu(out,*a,**k)
