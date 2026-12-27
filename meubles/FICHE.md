# Fiche : meubles 3D pour mon mod Minecraft « Ateliers 1896 »

Je ne suis pas développeur. Parle-moi en français, tutoie-moi, sois direct et bref. Tu fais tout : modèles et textures. Moi je juge sur image, puis en jeu.

## Le projet
Mod de décoration Fabric 1.21.11 pour un serveur RP Harry Potter à Beauxbâtons, en France, en 1896. Un autre chat gère le mod et intégrera tes fichiers. Tu ne codes pas le mod.

## Style
- Bois brun, vieil or, couleurs sourdes, matières un peu usées. Élégant, fin XIXe, jamais neuf ni brillant.
- **La texture passe avant tout** : capitons, clous, moulures, veines du bois et ombres sont peints. Lumière en haut à gauche, bords hauts clairs, bas sombres.
- Finesse : **64 pixels par bloc**, pixels nets, pas de flou.
- Couleurs, de l'ombre à la lumière :
  - bois : 1f1412 33201a 4a2f22 63412c 7d5638 99704a b58d62
  - vieil or : 2c1c10 4e3318 755023 9a7031 bd9345 dcb869 f6e2a6
  - cuir : 1d0e0a 351a11 54291a 743b25 935234 b37350 d9a987
  - vert : 10181a 1b2a26 294036 3a5745 527058 728d6d 9fb08c
  - rouge : 200c10 381318 521d20 6e2b28 8a3e34 a65a48 c58468
  - bleu : 10131f 1b2135 2a344f 3c4b69 556786 7888a2 a7b2c0
  - fer : 121214 1e1f22 2d2f32 414345 5a5b5a 7c7b75 aba89d

## Forme
- Pas de limite de faces, mais le moins possible pour le meilleur résultat. Supprime les faces qu'on ne voit jamais.
- **Pas d'escaliers de petits cubes** pour faire une courbe. Utilise des pièces inclinées ou peins la courbe.
- Objets ronds : 8 pans, avec l'ombre peinte.
- Détails fins (frises, crêtes, franges) : images découpées plutôt que volumes.
- Taille réelle : 1 bloc = 1 mètre. Assise à environ 0,55 bloc, table à 1 bloc.

## Interdits
- Ne copie aucun modèle ni texture de Conquest Reforged, LBDS, LPC, John Smith Legacy ou d'un projet sans licence.
- Mes captures de Hogwarts Legacy servent d'ambiance seulement : pas de copie, pas de blasons ni d'inscriptions.
- Pas de steampunk.

## Fichiers à me rendre, un dossier par meuble
- Le modèle au format **Java Block/Item** de Blockbench (`.json`), et le `.bbmodel` si possible.
- Une texture `.png` carrée par modèle (128 ou 256), sans couleurs mélangées entre bois et tissu : l'autre chat doit pouvoir changer les teintes du bois et du tissu séparément.
- Chaque élément entre -16 et 32 sur chaque axe, rotation sur un seul axe, par pas de 22,5°.
- Avant du meuble vers le **nord**, posé au sol à y = 0, centré sur le bloc.
- Meubles extensibles (canapé, banc, table) : 3 modèles d'un bloc, `gauche`, `milieu`, `droite`, qui se raccordent sans trou.
- Meubles de plus d'un bloc (lit, armoire) : découpés par bloc.
- Noms en minuscules, sans accent ni espace : `fauteuil_club`, `table_ecole`.

## Méthode
1. Commence par **3 meubles seulement** : un fauteuil club en cuir, une table d'école avec son banc, un chaudron.
2. Montre-moi une image de chacun vu de trois quarts, avec le nombre de faces.
3. Attends mon accord avant de faire la suite.
4. Économise les tokens : pas de longues explications, pas de rendus inutiles.

Ensuite, si ça me plaît : canapé, chaise, lit à baldaquin, armoire gothique, malle, caisse, globe sur pied. Puis fauteuil à oreilles, table ronde, table basse, bureau, vitrine, commode, tabouret, pouf, tonneau, horloge comtoise, poêle, tableau noir, télescope, sphère armillaire, armure.
