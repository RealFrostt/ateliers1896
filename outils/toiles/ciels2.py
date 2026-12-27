"""Ciels heraldiques : etoiles hachurees, soleils a flammes, croissants graves. 8 x 8 blocs, se repete. Lancer a la main ; images versionnees dans outils/ciels."""
import pathlib;from ciels import *
def ech(u,v,n,R,ri,rot=0):
    M,_=etoile(u,v,n,R,ri,rot);r=np.hypot(u,v);a=np.arctan2(-v,u)-pi/2-rot;t=(a/(2*pi)*n+.5)%1-.5;h=np.floor(r-np.abs(t)*2*pi/n*r*.9)%3==0;sm=R<9
    return M,np.where(t>0,1.26,.62 if sm else np.where(h,.92,.50))
def grande(u,v,R):
    """huit longues branches, moitie claire, moitie hachuree ; petites pointes et points entre elles"""
    A,ka=ech(u,v,8,R*.50,.62,pi/8);M,k=ech(u,v,8,R,.40);k=np.where(M,k,ka*.86);M=M|A;c=np.zeros_like(M)
    for i in range(8): a=2*pi*(i+.5)/8;c|=np.hypot(u-R*.62*cos(a),v-R*.62*sin(a))<(1.15 if R>16 else .75)
    d=np.hypot(u,v)<R*.07+.6;return M|c|d,np.where(d,.62,np.where(M,k,1.15))
def flammes(u,v,R,D,n,rot,l,am):
    r=np.hypot(u,v);a=np.arctan2(-v,u)-pi/2-rot;t=(a/(2*pi)*n+.5)%1-.5;q=np.clip((r-D)/(R-D),0,1);s=t*2*pi/n*r-am*np.sin(q*2*pi*1.15)*(.35+.65*q);w=l*(1-q)**.75+.35*(q<.97);M=(r>D-1)&(r<R)&(np.abs(s)<w);return M,np.where(np.abs(s)<.45,.78,np.where(s<0,1.24,np.where(np.abs(s)>w-1,.56,.92)))
def astre(u,v,R):
    D=R*.34;A,ka=flammes(u,v,R*.70,D,8,pi/8,R*.080,R*.05);B,kb=flammes(u,v,R,D,8,0,R*.125,R*.075);r=np.hypot(u,v);l=(-u*.6-v*.8)/D;M=A|B;k=np.where(B,kb,ka)
    d=r<D;kd=np.where(r>D-1.3,np.where(l>0,1.36,.70),np.where(r>D-2.5,.55,np.where(l>.35,1.24,np.where(l>-.3,1.10,.94))));g=d&(r<D-2.5)&(np.floor(r*1.1+np.arctan2(v,u)*1.3)%4==0);kd=np.where(g,kd*.86,kd);return M|d,np.where(d,kd,k)
def lune(u,v,R,rot=0):
    c,s=cos(rot),sin(rot);a,b=u*c+v*s,-u*s+v*c;r=np.hypot(a,b);q=np.hypot(a-R*.36,b);M=(r<R)&(q>R*.665);e=np.hypot(a-R*.17,b);l=(-u*.6-v*.8)/R;d=edt(M)
    k=np.where(e>R*.83,np.where(l>.1,1.26,1.04),.92);h=(e<=R*.83)&(np.abs(b)>R*.28)&(np.floor(a*1.0+np.abs(b)*.5)%3==0);k=np.where(h,.62,k);k=np.where(np.abs(e-R*.83)<.55,.52,k);bas=(e>R*.83)&(b>R*.35)&(np.floor(a-b*.6)%3==0);k=np.where(bas,k*.74,k);k=np.where(M&(d<=1),np.where(l>.1,1.36,.62),k);return M,k
def ciel2(st,fond='lapis'):
    or_=T_('orv');M=np.zeros((S,S),bool);k=np.ones((S,S))
    def met(x,y,F,*a):
        nonlocal M,k
        u,v=(xx-x+S//2)%S-S//2+0.,(yy-y+S//2)%S-S//2+0.;m,q=F(u,v,*a);M=M|m;k=np.where(m,q,k)
    def petites(P):
        for i,(x,y,r) in enumerate(P):
            if r>=8: met(x,y,ech,*[(8,r+1,.40),(6,r,.42),(5,r,.45)][i%3])
            elif r>=5: met(x,y,ech,*[(6,r,.42),(4,r+1,.30),(8,r,.42)][i%3])
            elif r>=3: met(x,y,etoile,4,r,.34);met(x,y,disque,1.2)
            else: met(x,y,disque,1.6)
    if st=='etoiles':
        P=place([(26,4),(18,6),(12,9),(8,14),(5,22),(3.4,26),(1.6,34)],5,3)
        for i,(x,y,r) in enumerate(P):
            if r>=18: met(x,y,grande,r+1)
            elif r==12: met(x,y,ech,*[(8,13,.40),(6,13,.40),(16,12,.62)][i%3])
            else: petites([(x,y,r)])
    elif st=='lunes':
        P=place([(23,4),(15,6),(9,9),(5,20),(3.4,24),(1.6,30)],11,4);A=[0,.5,pi,-.5,pi+.4,.25,pi-.5]
        for i,(x,y,r) in enumerate(P):
            if r==23: met(x,y,lune,22,A[i%7])
            elif r==15: met(x,y,lune,13.5,A[(i*3)%7])
            elif r==9: met(x,y,ech,*[(8,11,.40),(6,10,.42)][i%2])
            else: petites([(x,y,r)])
    else:
        P=place([(35,4),(22,4),(9,9),(5,18),(3.4,22),(1.6,28)],8,3)
        for i,(x,y,r) in enumerate(P):
            if r==35: met(x,y,astre,36)
            elif r==22: met(x,y,astre,22)
            elif r==9: met(x,y,ech,*[(8,11,.40),(6,10,.42)][i%2])
            else: petites([(x,y,r)])
    im=T_(fond)[yy%256,xx%256].copy();N=(np.roll(M,1,0)|np.roll(M,1,1)|np.roll(M,(1,1),(0,1)))&~M;o=or_[yy%or_.shape[0],xx%or_.shape[1]];o=o.mean((0,1))*.6+o*.4;im=np.where(M[...,None],o,im);return np.clip(im*np.where(M,k,np.where(N,.55,1))[...,None],0,255)
if __name__=='__main__':
    O=pathlib.Path(__file__).resolve().parent.parent/'ciels';O.mkdir(exist_ok=True);L=[ciel2(s) for s in('etoiles','lunes','soleils')];f=frise();L.append(np.concatenate([f]*16));I=Image.new('RGB',(1640,820))
    for i,(n,a) in enumerate(zip('etoiles lunes soleils frise'.split(),L)):
        Image.fromarray(a.astype('uint8')).save(O/f'ciel_{n}.png')
        if i<2 or i==2: I.paste(Image.fromarray(a.astype('uint8')[:256,:256]).resize((540,540),0),(i*548,0))
    I.crop((0,0,1640,540)).save('/tmp/ciels.png')
