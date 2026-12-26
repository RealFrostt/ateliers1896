import sys;sys.path.insert(0,'/tmp/e')
from cob import *;import p32
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22);bg=(28,28,30)
r=np.array(Image.open('/mnt/user-data/uploads/3f231606-image.png').convert('RGB'));m=p32.motif()
W=Image.new('RGB',(1560,1000),bg);D=ImageDraw.Draw(W);T=lambda x,y,t:D.text((x,y),t,(240,235,220),F)
P=lambda a,w,h,z:Image.fromarray(np.tile(a,(8,8,1))[:h,:w].astype('uint8')).resize((w*z,h*z),0)
T(12,8,'Ta référence, 4 x 3 blocs');W.paste(P(r,128,96,6),(12,42));T(792,8,'Le nôtre, 4 x 3 blocs');W.paste(P(p32.tissu(m,'#372230','#55344d'),128,96,6),(792,42))
for k,(n,a,b) in enumerate((('Prune','#372230','#55344d'),('Bleu nuit','#1c3240','#335464'),('Vert','#22352b','#3d5a48'),('Rouge','#451a1d','#6b3032'),('Brun','#33241c','#574030'))): T(12+k*310,640,n);W.paste(P(p32.tissu(m,a,b),149,160,2),(12+k*310,674))
W.save('papier.png')
c=cobble();W=Image.new('RGB',(1560,840),bg);D=ImageDraw.Draw(W)
T(12,8,'Mur de 3 x 3 blocs, teinte 5');W.paste(Image.fromarray(teint(c,4)[:96,:96].astype('uint8')).resize((768,768),0),(12,42))
T(800,8,'Les neuf teintes, mur de 12 x 12 blocs')
o=np.concatenate([teint(c,8-int(k))[ (k*1)*1:(k*1)*1+0] if 0 else teint(c,i)[:128,:42] if 0 else np.tile(teint(c,i),(2,2,1))[:384,i*43:i*43+43] for i in range(9)],1);W.paste(Image.fromarray(o.astype('uint8')).resize((387*2-26,768),0),(800,42));W.save('cobble.png')
