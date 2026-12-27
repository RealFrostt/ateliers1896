from jv import *
import formes as F
def bloc(g,forme,sous,x,y,z,tex,q=0):
    """dessine un sous-modele JSON du mod, tel quel"""
    for b in F.M[forme][sous]:
        c=b
        for _ in range(q): c=F.tour(c,1)
        k=c[6];g.box(x+c[0]/16,y+c[1]/16,z+c[2]/16,x+c[3]/16,y+c[4]/16,z+c[5]/16,tex.get(k,tex['p']))
if __name__=='__main__':
    print(F.M['cadre'].keys())
    g=G();g.box(-1,-1,0,14,0,9,'parquet')
    T={'p':'royal','moulure':'or','filet':'or'};T2={'p':'champ','moulure':'bois','filet':'or'}
    for i in range(4):
        for j in range(3):
            k=(int(j<2),int(j>0),int(i>0),int(i<3));bloc(g,'cadre','coeur',i,j,-1,T);bloc(g,'cadre',''.join(map(str,k)),i,j,-1,T)
    w=Mo();w.g=g
    for i in range(4):
        for j in range(3): w.p('PANNEAU',5+i,j,-1,('or','royal','or','nuit'));w.p('PANNEAU',10+i,j,-1,('bois','champ','or','nuit'))
    w.rendu('/tmp/e/f/cmp.png',(7,1.8,8.4),(7,1.5,0),58,1800,620)
