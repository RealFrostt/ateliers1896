cd /home/claude/accordage
python3 -c "
import sys;sys.path.insert(0,'outils')
import peintre;open('/tmp/e/k/n/ateliers1896/peintures.txt','w').write(peintre.fichier())"
javac -d /tmp/e/k/n src/main/java/fr/ateliers1896/forme/*.java src/main/java/fr/ateliers1896/compas/{Sculpture,Dessin,Voutes}.java outils/rendu/Monde.java 2>&1 | grep -v Picked
cp outils/rendu/nv.py /tmp/e/f/
