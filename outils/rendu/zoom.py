import sys,voir,mb
from PIL import Image
# nom:lacet:tangage:zoom:x:y (fractions) -> carre 480 pris dans une image de 1600
q=[a.split(':') for a in sys.argv[2:]];I=Image.new('RGB',(480*min(4,len(q)),480*((len(q)+3)//4)))
for n,(i,l,a,z,x,y) in enumerate(q):
    r=mb.rendu(voir.meuble(i),1600,1600,lac=float(l),tan_=float(a),zoom=float(z));x,y=int(float(x)*1600),int(float(y)*1600);I.paste(r.crop((x-240,y-240,x+240,y+240)),(n%4*480,n//4*480))
I.save(sys.argv[1])
