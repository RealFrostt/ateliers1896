from astres import *
def pet(P,t,**k): return bande_noire(cabochons(10,10,P=P,t=t,**k),10,10)
A=[('Petit : 4 carreaux par bloc',16,5.0),('Très petit : 16 carreaux par bloc',8,3.2)]
I=Image.new('RGB',(2230,930+1090),(204,201,192));d=ImageDraw.Draw(I)
pl=np.asarray(T_('b_champ'))
for i,(n,P,t) in enumerate(A):
    s=pet(P,t);g=G();o=f'zs{i}';salle_(s,np.tile(pl,(2,2,1))[:320,:320],o);x=10+i*1110
    d.rectangle((x,10,x+1100,58),fill=(29,28,27));d.text((x+14,19),n,font=ft(26),fill=(236,232,220));I.paste(Image.open(o+'.png'),(x,58));I.paste(Image.fromarray(cabochons(4,4,P=P,t=t).astype('uint8')).resize((1024,1024),0),(x+38,945))
I.save('sol-petit.png')
