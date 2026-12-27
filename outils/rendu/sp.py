from sk import *
def dess(g,x,y,z): # repere d'un plafond : u vers x, v vers z, relief vers le bas
    g.M.append(lambda p:(x+p[0],y-p[2],z+p[1]))
def fin(g): g.M.pop()
TT=('t_p','v_champ','v_creux')
def poutre_(g,a,b,l,h,m='t_p',rain=True):
    """poutre moulee entre deux points (u,v)"""
    pr=[(-l,0),(-l,h-1.2),(-l+1,h),(-.9,h),(-.9,h-.7),(.9,h-.7),(.9,h),(l-1,h),(l,h-1.2),(l,0)] if rain else [(-l,0),(-l,h-.8),(-l+.8,h),(l-.8,h),(l,h-.8),(l,0)]
    n=max(1,int(round(hypot(b[0]-a[0],b[1]-a[1]))));pts=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    mm=[m]*(len(pr)-1)+[None]
    if rain: mm[3]=mm[4]=mm[5]='v_creux'
    g.sweep(pts,[(p/16,q/16) for p,q in pr],mm,bouts=True,plan=lambda u,v,w:(u,v,w))
def bouton(g,u,v,h,r=4,m='t_p',f='ore'):
    k=r/16;g.box(u-k,v-k,0,u+k,v+k,h/16,m)
    for (r0,z0),(r1,z1),t in(((.8*k,h),(.8*k,h+.8),f),((.8*k,h+.8),(.5*k,h+2),m),((.5*k,h+2),(0,h+3),m)):
        for i in range(8):
            a,b=i*pi/4+pi/8,(i+1)*pi/4+pi/8;g.quad((u+r0*cos(a),v+r0*sin(a),z0/16),(u+r0*cos(b),v+r0*sin(b),z0/16),(u+r1*cos(b),v+r1*sin(b),z1/16),(u+r1*cos(a),v+r1*sin(a),z1/16),t)
def fond(g,L,Z,m,long=True):
    for i in range(L):
        for j in range(Z): g.quad((i,j,0),(i+1,j,0),(i+1,j+1,0),(i,j+1,0),m,[(i,j),(i+1,j),(i+1,j+1),(i,j+1)])
def cad(g,x0,y0,x1,y1,pr,centre): g.cadre(x0,y0,x1,y1,[(a/16,b/16,*m) for a,b,*m in pr],0,centre)
def p_grands(g,L,Z):
    fond(g,L,Z,'v_champ')
    for i in range(0,L+1,3): poutre_(g,(i,0),(i,Z),3,4.4)
    for j in range(0,Z+1,3): poutre_(g,(0,j),(L,j),3,4.3)
    for i in range(0,L+1,3):
        for j in range(0,Z+1,3): bouton(g,i,j,5.2)
def p_solives(g,L,Z):
    fond(g,L,Z,'v_champ')
    for k in range(L*2): poutre_(g,(k/2+.25,0),(k/2+.25,Z),1.5,3,rain=False)
    for j in(0,3,6,9): poutre_(g,(0,j),(L,j),4.5,8)
    for j in(3,6):
        for i in range(0,L+1,3): g.box(i-.2,j-.36,0,i+.2,j+.36,8.8/16,'t_p')
def p_petits(g,L,Z):
    for i in range(L):
        for j in range(Z): cad(g,i,j,i+1,j+1,[(0,3),(1.6,3,'t_p'),(1.6,2.4,'v_creux'),(2.6,2.4,'t_p'),(3.6,1,'t_p'),(4,1,'t_p'),(4,.2,'v_creux'),(5,.2,'v_creux')],'v_champ');bouton(g,i+.5,j+.5,.4,1.9)
def p_voliges(g,L,Z):
    for i in range(L*2):
        for j in range(Z): g.quad((i/2,j,0),(i/2+.5,j,0),(i/2+.5,j+1,0),(i/2,j+1,0),('v_champ','v_cadre')[i%2],[(i/2,j),(i/2+.5,j),(i/2+.5,j+1),(i/2,j+1)])
        poutre_(g,(i/2,0),(i/2,Z),.9,1.1,rain=False)
    for j in(0,Z): poutre_(g,(0,j),(L,j),4,3)
def p_losanges(g,L,Z):
    fond(g,L,Z,'v_champ')
    for k in range(-Z,L+1,2):
        a=[(max(0,k),max(0,-k)),(min(L,k+Z),min(Z,L-k))]
        if a[1][0]>a[0][0]: poutre_(g,*a,1.9,2.4,rain=False)
        b=[(max(0,k),min(Z,Z+k)),(min(L,k+Z),max(0,Z-(L-k)))]
        if b[1][0]>b[0][0]: poutre_(g,*b,1.9,2.3,rain=False)
    for i in range(L+1):
        for j in range(Z+1):
            if (i-j)%2==0 and (i+j-Z)%2==0: bouton(g,i,j,2.6,2.6)
def p_platre(g,L,Z):
    c='creme';o=foncer('creme',.62);c2=foncer('creme',1.0)
    fond(g,L,Z,c)
    for i in range(0,L,3):
        for j in range(0,Z,3): 
            cad(g,i,j,i+3,j+3,[(0,.8),(3,.8,c),(3.4,1.8,c),(4.6,1.8,c),(5.2,.6,c),(5.2,.0,o),(6,.02,o),(6,.02,c),(9,.02,c),(9,.6,o),(9.8,.6,'ore'),(9.8,.02,o)],c)
            u,v=i+1.5,j+1.5
            for R,r,h,m in((.62,.50,1.2,c),(.40,.12,1.0,c)):
                for q in range(16):
                    a,b=q*pi/8,(q+1)*pi/8;k=1 if R>.5 else (1 if q%2 else .8);kk=1 if R>.5 else (.8 if q%2 else 1)
                    g.quad((u+R*k*cos(a),v+R*k*sin(a),.002),(u+R*kk*cos(b),v+R*kk*sin(b),.002),(u+(R+r)/2*cos(b),v+(R+r)/2*sin(b),h/16),(u+(R+r)/2*cos(a),v+(R+r)/2*sin(a),h/16),o if R>.5 else c)
                    g.quad((u+(R+r)/2*cos(a),v+(R+r)/2*sin(a),h/16),(u+(R+r)/2*cos(b),v+(R+r)/2*sin(b),h/16),(u+r*cos(b),v+r*sin(b),.002),(u+r*cos(a),v+r*sin(a),.002),c)
            bouton(g,u,v,.8,1.6,c)
def plafonds(out):
    st(2);ims=[]
    for f,t in((p_grands,'1. Grands caissons'),(p_petits,'2. Petits caissons'),(p_solives,'3. Poutres et solives'),(p_voliges,'4. Planches à couvre-joints'),(p_losanges,'5. Losanges'),(p_platre,'6. Plâtre mouluré')):
        w=Mo();g=w.g;L,Z,H=9,9,4;m='papier_ovale_vert' if f is not p_platre else 'enduit' if 0 else 'papier_ovale_vert'
        g.quad((0,0,0),(L,0,0),(L,0,Z),(0,0,Z),'parquet',[(0,0),(L,0),(L,Z),(0,Z)])
        B=('v_cadre','v_champ','v_champ','x') if f is not p_platre else ('creme','creme','ore','x')
        for i in range(L):
            for y in range(H): 
                if y<H-1: g.box(i,y,-1,i+1,y+1,0,m)
                else: w.p('CORNICHE',i,y,-1,B,0,15)
        for j in range(Z):
            for y in range(H):
                if y<H-1: g.box(-1,y,j,0,y+1,j+1,m);g.box(L,y,j,L+1,y+1,j+1,m)
                else: w.p('CORNICHE',-1,y,j,B,3,15);w.p('CORNICHE',L,y,j,B,1,15)
        dess(g,0,H,0);f(g,L,Z);fin(g)
        w.rendu('pl.png',(4.5,1.0,9.6),(4.5,3.15,3.2),68,900,600,sun=(0,1,0),sI=0,amb=1.15,aod=.9,ss=3);ims.append((Image.open('pl.png').copy(),t))
    W=Image.new('RGB',(2740,1310),(30,28,26));d=ImageDraw.Draw(W)
    for k,(a,t) in enumerate(ims): x,y=k%3*920,k//3*655;W.paste(a,(x,y+50));d.text((x+14,y+9),t,font=P_(27),fill=(235,228,214))
    W.save(out)
# ---- nouvelles pieces du kit
def carre(g,x,y,w,h,m='t_d'):
    for z in(-E_,E_): g.quad((x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z),m,[(x,-y),(x+w,-y),(x+w,-y-h),(x,-y-h)])
def oeil(g,x,y,R=1.0,quart=None):
    """quatre quarts forment un oeil rond de 2x2"""
    for q in range(4):
        if quart is not None and q!=quart: continue
        sx,sy=((1,1),(-1,1),(-1,-1),(1,-1))[q];r=R-.2;c=[(sx*r*cos(i*pi/16),sy*r*sin(i*pi/16)) for i in range(9)]
        with g.at(x,y,0):
            for a,b in zip(c,c[1:]):
                g.quad((a[0],a[1],-E_),(b[0],b[1],-E_),(b[0],b[1],E_),(a[0],a[1],E_),'t_p')
                for z in(-E_,E_):
                    f=lambda p:(sx*R,p[1]) if abs(p[1])<abs(p[0]) else (p[0]*R/abs(p[1]) if 0 else p[0],sy*R)
                    pa=[(a[0]*R/max(abs(a[0]),abs(a[1])),a[1]*R/max(abs(a[0]),abs(a[1])))][0];pb=(b[0]*R/max(abs(b[0]),abs(b[1])),b[1]*R/max(abs(b[0]),abs(b[1])))
                    uv=lambda p:(p[0]+4,4-p[1]);g.quad((*a,z),(*b,z),(*pb,z),(*pa,z),'t_d',[uv(a),uv(b),uv(pb),uv(pa)])
            cc=c if sx*sy<0 else c[::-1]
            bord(g,cc)
def console(g,x,y,mir=0):
    s=-1 if mir else 1;c=bez((0,0),(.22,.1),(.12,.55),(.62,.72),8)
    with g.at(x,y,0):
        pts=[(s*a,b) for a,b in c]
        for a,b in zip(pts,pts[1:]):
            g.quad((a[0],a[1],-.17),(b[0],b[1],-.17),(b[0],b[1],.17),(a[0],a[1],.17),'t_p')
            for z in(-.17,.17): g.quad((0,a[1],z),(a[0],a[1],z),(b[0],b[1],z),(0,b[1],z),'t_d')
        g.box(min(0,s*.7),.72,-.22,max(0,s*.7),.86,.22,'t_p');g.box(min(0,s*.76),.86,-.27,max(0,s*.76),1,.27,'t_p')
def cle(g,x,y):
    with g.at(x,y,0):
        for z in(-1,1):
            e=z*(E_+.13);g.quad((-.17,.42,e),(.17,.42,e),(.28,1,e),(-.28,1,e),'t_p');g.quad((-.08,.56,e+z*.004),(.08,.56,e+z*.004),(.13,.88,e+z*.004),(-.13,.88,e+z*.004),'ore')
        e=E_+.13
        for s in(-1,1): g.quad((s*.17,.42,-e),(s*.17,.42,e),(s*.28,1,e),(s*.28,1,-e),'t_p')
        g.quad((-.17,.42,-e),(.17,.42,-e),(.17,.42,e),(-.17,.42,e),'t_p')
def retombee(g,x,y,w=1,h=1): angle(g,x,y,w,h);angle(g,x,y,w,h,1)
def rampant(g,x,y,n):
    for i in range(n):
        with g.at(x+i,y+i,0):
            c=[(0,CR-.0),(1,1+CR)];pleine(g,[(0,CR),(1-CR,1)],1);bord(g,c)
            for z in(-E_,E_): g.quad((0,1,z),(1-CR,1,z),(1,1+CR,z),(1,2,z),'t_d',[(0,-1),(1-CR,-1),(1,-1-CR),(1,-2)]);g.quad((0,1,z),(1,2,z),(0,2,z),(0,2,z),'t_d',[(0,-1),(1,-2),(0,-2),(0,-2)])
            g.quad((0,CR,-E_),(1,1+CR,-E_),(1,1+CR,E_),(0,CR,E_),'t_p')
def ajoure(g,x,y,n=1):
    for i in range(n):
        oeil(g,x+i+.5,y+.5,.5)
        with g.at(x+i+.5,y+.5,0):
            for q in range(4):
                a=q*pi/2+pi/4;p=(.33*cos(a),.33*sin(a));g.sweep([p,(p[0]*.42,p[1]*.42)],[(-.03,-.07),(-.03,.07),(.03,.07),(.03,-.07)],['t_p']*4,plan=lambda u,v,w:(u,v,w))
def tablette(g,x,y,n):
    for i in range(n): g.sweep([(x+i,y),(x+i+1,y)],[(a/16,b/16) for a,b in((0,-2.5),(0,2.5),(1,3),(2,4.6),(3.6,4.9),(4.4,4.4),(4.4,-4.4),(3.6,-4.9),(2,-4.6),(1,-3))],['t_p']*10,plan=lambda u,v,w:(u,v,w))
def contre(g,x,y,mir=0):
    s=-1 if mir else 1;c=bez((J,0),(J+.05,.38),(.55,.32),(1,CR),9)
    with g.at(x,y,0):
        c=[(s*a,b) for a,b in c][::s];pleine(g,c,1);bord(g,c)
        for z in(-E_,E_): g.quad((0,0,z),(s*J,0,z),(s*J,1,z),(0,1,z),'t_d')
def kit2(out):
    st(2);g=G();y=.7;lab=[];L=lambda x,t:lab.append((x,t))
    angle(g,.3,y,1,2);L(.8,'Angle 1×2');angle(g,2.1,y,3,2);L(3.6,'Angle 3×2');contre(g,6,y);L(6.5,'Contre-courbe');retombee(g,9.1,y);L(9.1,'Retombée double');oeil(g,12,y+1,1,1);L(11.5,'Quart d\'œil');ajoure(g,13,y);L(13.5,'Frise ajourée');rampant(g,15.1,y-.3,1);L(15.6,'Rampant');cle(g,17.4,y);L(17.4,'Clé');console(g,18.8,y);L(19.2,'Console');tablette(g,20.6,y+.4,1);L(21.1,'Tablette')
    W,H=2000,300;g.rendu(out,(11.1,2.0,30),(11.1,1.5,0),6.8,W,H,sun=(-.5,.45,.7),sI=.5,amb=.88,aod=.8,ss=3)
    im=Image.open(out);d=ImageDraw.Draw(im);k=H/2/(30.0*tan(radians(3.4)))
    for x,t in lab: d.text((W/2+(x-11.1)*k,H-28),t,font=P_(16),fill=(40,34,30),anchor='mm')
    im.save(out)
def ex2(out):
    st(2);g=G();g.quad((-3,0,-5),(37,0,-5),(37,0,5),(-3,0,5),'parquet',[(0,0),(40,0),(40,10),(0,10)]);g.box(-6,0,-5.2,40,9,-5,'creme')
    def pot(x,h,l=.42):
        for j in range(h): g.box(x-l,j,-l,x+l,j+1,l,'t_p')
    # galerie : retombees doubles, cles, frise, tablette
    for x in(0,4,8,12): pot(x,3,.3);console(g,x+.3,2) if x<12 else None;console(g,x-.3,2,1) if x>0 else None
    for x in(0,4,8,12):
        if x<12: angle(g,x,3,2,1)
        if x>0: angle(g,x,3,2,1,1)
    for x in(2,6,10): cle(g,x,3)
    ajoure(g,0,4,12);tablette(g,0,5,12)
    # oeil rond
    x=15;pot(x,5);pot(x+5,5);angle(g,x+.42,1,1,2);angle(g,x+4.58,1,1,2,1);linteau(g,x+1.42,2,2);g.box(x+3.42,2+CR,-E_,x+3.58,3,E_,'t_d')
    plein(g,x+.42,3,1,2);plein(g,x+3.58,3,1,2);oeil(g,x+2.5,4);g.box(x+1.42,3,-E_,x+1.5,5,E_,'t_d');g.box(x+3.5,3,-E_,x+3.58,5,E_,'t_d');tablette(g,x-.4,5,6)
    # sous un escalier
    x=23.5;pot(x,1);pot(x+5.2,5)
    rampant(g,x+.4,.6,4);angle(g,x+4.8,3.0,1,1,1) if 0 else None
    # contre-courbes et pointe
    x=30.5;pot(x,5,.3);pot(x+5,5,.3);contre(g,x+.3,2);contre(g,x+4.7,2,1);plein(g,x+.3,3,1);plein(g,x+3.7,3,1);linteau(g,x+1.3,2,0)
    pointe(g,x+1.5,2);g.box(x+1.3,2+CR,-E_,x+1.5,4,E_,'t_d');g.box(x+3.5,2+CR,-E_,x+3.7,4,E_,'t_d');tablette(g,x,4,5)
    g.rendu(out,(17.7,3.0,23.5),(17.7,2.6,0),25.5,2000,560,sun=(-.45,.5,.75),sI=.35,amb=.95,aod=.8,ss=3)
if __name__=='__main__':
    q=sys.argv[1:] or list('gpk')
    if 'g' in q:
        goth3('k0.png',0,'/tmp/e/k/o');goth3('k1.png');i=[Image.open(f'k{k}.png').crop((250,90,1050,540)).resize((1400,788),Image.LANCZOS) for k in(0,1)]
        W=Image.new('RGB',(2820,840),(30,28,26));d=ImageDraw.Draw(W)
        for k in(0,1): W.paste(i[k],(k*1420,52));d.text((k*1420+16,10),('AVANT (0.11.0) : le bois dépasse du mur','APRÈS : creusé dans le bois, ombres et arêtes')[k],font=P_(26),fill=(235,228,214))
        W.save('Q1.png')
    if 'p' in q: plafonds('Q2.png')
    if 'k' in q:
        kit2('n2.png');ex2('n3.png');a,b=Image.open('n2.png'),Image.open('n3.png');W=Image.new('RGB',(2000,56+a.height+56+b.height),(30,28,26));d=ImageDraw.Draw(W)
        d.text((18,10),'NOUVELLES PIÈCES DU KIT',font=P_(28),fill=(235,228,214));W.paste(a,(0,56));d.text((18,66+a.height),'EXEMPLES : galerie, œil rond, sous un escalier, contre-courbes',font=P_(28),fill=(235,228,214));W.paste(b,(0,112+a.height));W.save('Q3.png')
    W=Image.new('RGB',(2000,2600));y=0
    for f in('Q1','Q2','Q3'): a=Image.open(f+'.png');a=a.resize((2000,int(a.height*2000/a.width)));W.paste(a,(0,y));y+=a.height+6
    W.crop((0,0,2000,y)).save('fin6.png')
