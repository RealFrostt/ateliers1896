# Passation (27 décembre 2026) : à lire en premier

Ce fichier suffit pour démarrer. `decisions.md` donne le détail : n'y chercher que ce qui manque (`grep`), ne pas le relire en entier.

## L'auteur et le mod
- RealFrostt n'est pas développeur. Lui parler en français, en « tu », court, franc, avec des questions numérotées. Il juge en jeu.
- Ateliers 1896 : mod de décoration Fabric 1.21.11, serveur RP Harry Potter à Beauxbâtons, de 1896 à la Première Guerre.
- Style de base, à ne pas quitter : bois brun ciré, pierre et marbre usés, vieil or, couleurs éteintes, pixels nets. Il a reproché deux fois de s'en éloigner.

## Règles
1. **Économiser les tokens** : ne rien lancer sans son accord ; une planche par sujet ; regarder peu d'images ; pas de compte rendu long.
2. Rien n'entre dans le mod sans son oui. Pas de push sans accord. `[skip ci]` dans le message de commit si rien n'est à compiler ; sinon le push compile et remplace le fichier du mod.
3. Tout doit : se peindre à l'équerre avec n'importe quel bloc, partie par partie ; s'étendre à toute taille comme les tapis ; rester sous 30 faces par bloc (40 au plus).
4. Ne rien copier : Conquest Reforged, LBDS, LPC, John Smith Legacy, projets sans licence. Ses images de référence servent d'inspiration ; redessiner, ne pas les mettre dans le dépôt.
5. Pas de luminaires, portes, steampunk, plugins Paper, statues (il les fait), inscriptions gravées, feuille ovale fendue, formes en escalier de voxels.
6. Ne jamais dire « testé » pour du code seulement lu ou compilé.
7. Il ne peut pas télécharger un fichier joint au chat : lien `https://github.com/RealFrostt/ateliers1896/raw/resultats/<fichier>.jar`.

## État
- Branche `prototype`, version 0.13.0-essai4. **Validée en jeu, shaders compris (« ça rend, c'est bon »).**
- Dans le mod en méthode légère : parquet point de Hongrie, fenêtre gothique (12 de large d'un seul dessin, 60 x 60 rempli accroupi), corniche à denticules, cadre à perles, arche plein cintre.
- Méthode : une image par face, composée par le jeu au premier usage. `forme/Toiles.java` (formes, voisinage), `client/Composeur.java` (images, 2646 places, partage des doublons, ménage quand c'est plein), `outils/toiles/faire.py` (dessins vers `src/main/resources`, à lancer à la main, 8 min pour les fenêtres : les séparer du reste avant d'ajouter des pièces).
- Ne jamais repasser à une image par taille sans partage : c'est ce qui avait vidé les pièces de leur dessin dans l'essai3.
- Le mod ne compile que sur GitHub Actions (5 min). Le paquet `forme/` compile seul avec javac : y vérifier les formes avant de pousser. Résultat et captures sur la branche `resultats`.
- Aperçus : `outils/toiles/*.py` marche depuis une copie neuve (`pip install scipy`, gcc). `outils/rendu/*.py` est plus ancien et garde des chemins fixes ; seuls `tb.py` et `tc.py` (tapis) tournent seuls.

## À décider d'abord : une seule planche
Dessiner, montrer, attendre son avis. Il joint ses images.
- **Astres** (les ciels de `planches/ciels-REFUSES.jpg` ne plaisent pas). Fond bleu nuit et or, esprit Sainte-Chapelle, trois ciels séparés et variés :
  - étoile : huit longues branches fines, chacune moitié claire, moitié hachurée ; petites pointes terminées par un point entre les branches ;
  - soleil : disque lisse cerclé, sans visage, rayons ondulés, huit longs et huit courts ;
  - lune : croissant épais, presque fermé, ombré en traits de gravure sur le bord intérieur.
- **Carrelage à cabochons** : octogones crème, cabochons noirs et gris-bleu, **4 par bloc** (validé). Texture à refaire : la crème tachée et floue sort du style ; reprendre le grain net des pierres du mod.
- **Vitres** : il veut de vraies vitres, que la lumière traverse. Aujourd'hui le verre est une image opaque (`CUTOUT`) : on ne voit pas au travers et, avec ses shaders, le soleil est arrêté. Le bloc lui-même ne bloque pas la lumière du jeu. Piste : verre teinté translucide (`ChunkSectionLayer.TRANSLUCENT`, alpha dans l'image composée), plomb et bois opaques, une seule face de verre si possible. Il craint les bugs : vérifier l'ordre d'affichage, l'eau et les nuages derrière. À prouver sur la fenêtre gothique avant les autres.

## Le grand lot : tout coder, compiler une seule fois à la fin
Images dans `outils/planches/`. Tout ceci est validé en dessin :
1. Fenêtres : 6 motifs de verre (dont « Vagues »), 6 couleurs, 10 autres styles, éventail. `v2.py`, `v3.py`
2. Bibliothèque (avec casier à parchemins) et échelle. `bi.py`
3. Cheminée. `ch.py`
4. Rideaux. `ri.py`
5. Cadres vides de toutes formes, et miroirs. Le milieu reste libre : il y accroche des tableaux avec Immersive Paintings. `ca.py`
6. Plafonds : les dix en bois. `pf.py`
7. Corniches : les huit, avec leurs angles. `co2.py`
8. Arches : les douze modèles. `ar.py`
9. Sols : seulement les cinq bois (numéros 1 à 5 de la planche). `so.py`
10. Tapis persans qui s'adaptent à la taille et à la forme (version B), pleins et minces. Ceux de la 0.12.0 sont refusés. `../rendu/tb.py`, `../rendu/tc.py`
11. Balustrades (nouveaux modèles, poteau libre), colonnes et chapiteaux (godrons, palmes, entrelacs, menuiserie), têtes de poteau en images croisées. `../rendu/co.py`, `eq.py`
12. Claires-voies, pics et crêtes en panneaux plats. `../rendu/pl.py`
13. Astres et carrelage, une fois validés.

Images des points 11 et 12 : dans l'ancien document de passation, https://claude.ai/artifact/VDCp2q267o8eB4FTmeVNiZ (n'ouvrir que ces parties).

Il veut une seule compilation pour tout. Avancer famille par famille, vérifier chacune hors du jeu (javac, aperçu), enregistrer avec `[skip ci]`, compiler à la fin. Prévoir une correction après.

## Plus tard, pas encore dessiné
Façades, finition des toits, fer forgé, faïence, serre (fer et verre), murs vieillis, habillage d'escalier, petits décors en images croisées (globe, sphère armillaire, longue-vue d'abord).

## Pas vérifié
Voxy, Axiom, WorldEdit, serveur dédié, Immersive Paintings en jeu, images par seconde.
