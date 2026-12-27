import sys,importlib.util
from jv import *
import jv
sys.path.insert(0,'/home/claude/ateliers1896/outils')
def charge(chemin):
    s=importlib.util.spec_from_file_location('m',chemin);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m.tous()
AV=charge('/home/claude/ateliers1896/outils/marbres.py');AP=charge('/home/claude/accordage/outils/marbres.py')
N=['use_clair','use_brun','use_fonce','miel','bordeaux','rose_brun'];ANC=['campan_rose','sarrancolin','blanc_veine','noir_veine','bleu_turquin','jaune_dore','rouge_royal','breche_doree','breche_violette']
def con(a): 
    l=a@np.array([.299,.587,.114]);return l.std(),np.abs(np.diff(l,axis=1)).mean()
if __name__=='__main__':
    for n in N: print(n,[round(x,1) for x in con(AV[n])],[round(x,1) for x in con(AP[n])])
    from PIL import Image,ImageDraw,ImageFont
    p=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',k)
    W=Image.new('RGB',(1622,980),(30,28,26));d=ImageDraw.Draw(W)
    def im(a,x,y,n): W.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')).crop((0,0,128,128)).resize((256,256),0),(x,y));d.text((x+2,y+260),n,font=p(17),fill=(200,192,176))
    for y,t in((8,'ANCIENS MARBRES : inchangés, ils servent de modèle'),(332,'NOUVEAUX, AVANT (0.11.0)'),(656,'NOUVEAUX, APRÈS (proposition)')): d.text((14,y),t,font=p(24),fill=(238,230,214))
    for i,(n,t) in enumerate((('rouge_royal','Rouge royal'),('jaune_dore','Jaune doré'),('blanc_veine','Blanc veiné'),('noir_veine','Noir veiné'),('sarrancolin','Sarrancolin'),('campan_rose','Campan rose'))): im(AP[n],14+i*268,42,t)
    for i,(n,t) in enumerate(zip(N,('Usé clair','Usé brun','Usé foncé','Miel','Bordeaux','Rose brun'))): im(AV[n],14+i*268,366,t);im(AP[n],14+i*268,690,t)
    W.save('/tmp/e/f/m.png')
