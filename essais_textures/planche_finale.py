import sys;sys.path.insert(0,'/tmp/e')
import damas2 as DA
from cob import *
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22);bg=(28,28,30)
d=DA.damas();C={'Prune':('#38222f','#5d3d53'),'Bleu':('#1b3643','#40626d'),'Rouge':('#44161a','#732f32'),'Vert':('#20332a','#4a6350'),'Brun et or':('#2b1d17','#73573a')}
W=Image.new('RGB',(1560,1070),bg);D=ImageDraw.Draw(W);T=lambda x,y,t:D.text((x,y),t,(240,235,220),F)
def pa(k,w,h,z): return Image.fromarray(np.tile(DA.rendu(d,*C[k]),(4,4,1))[:h,:w].astype('uint8')).resize((w*z,h*z),0)
T(12,8,'Le nouveau dessin, 4 x 5 blocs');W.paste(pa('Prune',256,320,3),(12,42))
r=Image.open('/mnt/user-data/uploads/3f231606-image.png').convert('RGB');R=Image.new('RGB',(184,150));[R.paste(r,(x*32,y*32)) for x in range(6) for y in range(5)]
T(800,8,'Ta référence');W.paste(R.resize((368,300),0),(800,42));T(1180,8,'Bleu');W.paste(pa('Bleu',184,230,2),(1180,42))
T(800,352,'Rouge');W.paste(pa('Rouge',184,130,2),(800,386));T(800,656,'Brun et or');W.paste(pa('Brun et or',184,186,2),(800,690));T(1180,514,'Vert');W.paste(pa('Vert',184,257,2),(1180,548));W.save('papier.png')
c,k=cobble(),roche();W=Image.new('RGB',(1560,830),bg);D=ImageDraw.Draw(W)
for y,(n,v) in enumerate((('Cobble',c),('Pierre',k))):
    T(12,8+y*410,f'{n}, mur de 4 x 4 blocs');W.paste(Image.fromarray(teint(v,4)[:128,:128].astype('uint8')).resize((360,360),0),(12,42+y*410))
    for i in range(9):
        X=390+i*129;T(X+4,8+y*410,str(i+1)) if i or 1 else 0;W.paste(Image.fromarray(np.tile(teint(v,i),(1,2,1))[:120,i*43:i*43+43].astype('uint8')).resize((129,360),0),(X,42+y*410))
D.rectangle((388,4,1558,36),fill=bg);[D.text((394+i*129,8),f'teinte {i+1}',(240,235,220),F) for i in range(9)];D.rectangle((388,414,1558,446),fill=bg)
W.save('cobble.png')
base=['#7d473a','#854f41','#744035','#8c5748','#6b3a31','#7a4b40'];W=Image.new('RGB',(1560,410),bg);D=ImageDraw.Draw(W)
def br(i):
    q=(i-4)/4;f=1+q*(.42 if q>0 else .38);g=max(0,q)*.16   # plus clair : un peu delave, comme une brique ancienne
    cs=['#%02x%02x%02x'%tuple(int(min(255,v)) for v in (hx(c)*(1-g)+hx(c).mean()*g*1.05)*f) for c in base];jt='#%02x%02x%02x'%tuple(int(min(255,v)) for v in hx('#a19380')*(1+q*.24));return brique(8,16,cs,jt,7)
for i in range(9): T2=D.text((14+i*171,8),f'{i+1}'+(' = G1' if i==4 else ''),(240,235,220),F);W.paste(Image.fromarray(np.tile(br(i),(1,2,1))[:90,i*43:i*43+43].astype('uint8')).resize((171,358),0),(12+i*171,42))
W.save('brique.png')
