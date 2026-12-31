# Ateliers 1896 : décisions

Mis à jour le 26 décembre 2026. À relire avant chaque étape.

## Validé
- Loader : Fabric.
- Version : 1.21.11 (la 26.3 est écartée, tu ne la connais pas assez).
- Textures en 32 pixels.
- Nom : Ateliers 1896. Identifiant : `ateliers1896`. Définitif dès la première publication.
- Boiserie principale : brune.
- Motifs étendus et papiers peints : Continuity, livré dans le modpack.
- Compilation : GitHub Actions.
- Colonne, balustrade et fenêtre avancées dans le prototype.
- L'épreuve se fait dans une autre salle que la salle basse.
- Le château n'est converti que bâtiment par bâtiment, une fois son volume figé.
- Marbre pourpre veiné d'ocre : ajouté à la palette, en plus du Campan.
- Photos réelles pour les matières, Hogwarts Legacy pour l'ambiance.
- Les fiches de matériaux sont remplies par Claude.

- Marbre de Campan vert, version 1 : validé, ne plus y toucher sans le dire.
- Pierre blonde lisse, version 1 : gardée. Il faut des teintes pour faire des dégradés, et d'autres appareils.
- Salon d'essai de 15 × 13 × 9 : validé comme salle d'épreuve.
- Brique rouge et marbre rouge du Languedoc : dans la palette.
- Papier peint du prototype : bleu à motif doré, motif redessiné.
- Pack utilisé pour les blocs vanilla : John Smith Legacy (32 pixels), peut changer.

- Boiserie : B (brun ciré) et C (noyer doré), à confirmer en jeu.
- Principe des dégradés de pierre, avec des étapes intermédiaires pour un fondu doux.
- Toutes les formes de la pierre pour toutes les teintes.

- Muret allégé à 64 états : choisi par Claude, tu ne voyais pas la différence. Peut être rediscuté avant la première publication.

- Dégradé des teintes de pierre : validé en jeu.
- Marbre de Campan : la texture la plus réussie, vue en jeu. Ne pas y toucher.
- Parquet brun : validé en jeu.
- Banc capitonné : validé. Pas de position assise dans le mod, Emotecraft s'en charge.
- Un panneau de boiserie fait un bloc de large.

- Balustrade : retour au dessin de la 0.1.0, demandé.
- Réglage des blocs à main vide : retiré, demandé.
- Boiserie : bloc plein, un panneau en creux par bloc et par côté. On peut poser des blocs devant.
- Papier peint : la taille du motif de la 0.2.0 convient, pas son dessin.
- Marbres : Campan vert, rouge du Languedoc, pourpre veiné d'ocre. Validés en jeu, ne plus y toucher.
- Grand appareil : validé. Boiserie en bloc plein : validée. Fenêtres reliées : validées. Menuiserie bleue : acceptée.
- Pierre courante : A2, soit la moyenne exacte des textures de la 0.1.0 (commit 69cb1ab) et de la 0.2.0 (commit d840af6). Choisie sur planche (« je crois bien »), pas encore dans le mod.
- Balustrade : F1, deux balustres fins par bloc (centres à 4 et 12, profil fin de la 0.2.0). Choisie, pas encore dans le mod.
- Colonnes, corniches, plinthes et balustrades de pierre : pas lisses. Remettre l'attribution des textures de la 0.2.0. Pas encore fait.

## À revoir
- Brique : les briques deux fois plus grosses de la planche D sont « mieux mais pas parfait ». Celle de la 0.3.0 est refusée.
- Papier peint : petits motifs réguliers (damas ton sur ton, rayures, semis, treillis), « une bonne piste mais pas parfait ».
- Ardoise : trois teintes, pas assez. Neuf teintes sur planche : pas convaincu.
- Sols (damier, cabochons) : pas convaincu.

## Refusé
- Cobble : pavés ronds de la 0.3.0, puis les trois essais B1, B2, B3.
- Pierre brute : celle de la 0.3.0, puis les trois essais C1, C2, C3.
- Pierre de la 0.2.0 (trop contrastée) et de la 0.3.0 (trop proche de l'ancienne).
- Papiers à grands feuillages, damas aux roses, tiges et palmettes.
- Réglage des blocs à main vide.
- Moulures et colonnes de pierre lisses.
- Lions, lunes, soleils, étoiles.
- Style « château de Poudlard », steampunk, médiéval sombre générique.
- Retour à des plugins Paper.

## Validé en jeu sur la 0.4.0
- Cobble, pierre brute, brique G1 en treize teintes, balustrade F1, toits en six couleurs, moellons (« tout est bon »).

## Validé en jeu sur la 0.5.0
- Dégradé des pierres. Damas ovale. Tous les marbres sauf la griotte, refusée et retirée. Fluidité parfaite chez lui.

## Validé en jeu sur la 0.6.0
- « Vraiment impressionné » : panneaux encadrés, colonnes à l'équerre, matières d'intérieur, papier à feuillage. Seuls les caissons étaient à refaire.

## Dans la 0.7.0, à juger en jeu
- Compas : arc en plein cintre de 2 à 8 blocs, voûte en berceau, voûte d'arêtes de 3 à 8 blocs, annulation d'un clic.
- Arcs en pierre unie, pierre lisse, grand appareil, grès rouge, marbres, briques, enduits, bois, métaux. Voûtes d'arêtes en enduits (nervures de grès) et en pierre unie.
- Caissons refaits : deux blocs de côté, gradins, filet doré, rosace. L'équerre décale tout le plafond.
- Cuivre poli, bruni, rose ; laiton, laiton vieilli.
- Ensuite : coupoles, arcs brisés, puis luminaires, cadres et meubles.
- Préférence : pas de rendus pour montrer ce qu'on peut voir en jeu, ne pas gaspiller de jetons.

## Méthode à respecter
- Un seul matériau à la fois, montré en image à côté de sa référence. Rien n'entre dans le mod sans un oui.
- Les textures dessinées par calcul réussissent les marbres, les bois et les pierres taillées. Elles échouent sur la cobble, la pierre brute et les papiers peints : changer de méthode pour ceux-là.

## Choix techniques de Claude
- La teinte des pierres, briques et ardoises est posée par le jeu sur un seul dessin. Une teinte de plus ne coûte presque rien.
- La planche de textures du jeu passe de 8192 x 4096 à 4096 x 4096 pixels.

## État réel
- Compilé par GitHub, version 0.7.0. Pas encore essayée en jeu.
- Vérifié par un test automatique : chaque état se pose, a un volume, tourne et survit à une relecture.
- Photographié dans le vrai jeu avec Continuity, sans shaders ni John Smith Legacy.
- Installé et essayé par toi avec John Smith Legacy et tes shaders : versions 0.1.0 à 0.6.0.
- Pas encore vérifié : Axiom, WorldEdit, Voxy au loin, serveur dédié.
- Aucun identifiant publié : tout peut encore changer. Ne pas utiliser dans le vrai monde.
- Problème ouvert : sur GitHub, le monde se bloque souvent à 16 % du chargement pendant les captures. Cause inconnue.
- Problème ouvert : compiler.yml contient un essai de diagnostic de ce blocage, à terminer ou à retirer.

## 0.8.0 : compas, nouveau moteur

- Un seul bloc, `voute`, avec une entité de bloc (forme, emprise, case, quatre matières). La géométrie est calculée au pixel au moment du dessin, au lieu de milliers de morceaux tout faits.
- Retirés (jamais publiés) : formes `arc`, `voute`, `voute_gres`. Les arcs et voûtes posés en 0.7.0 disparaissent au chargement.
- Huit formes : cintre, brise, surbaisse, festons, caissons, aretes, eventail, coupole. Quatre hauteurs. 48 blocs de côté au plus.
- Matières : champ = bloc visé (tout bloc plein, même vanilla) ; nervure = bloc de l'autre main, sinon choix automatique ; accent = enduit canard ; filet = dorure.
- Vérifié par test automatique : construction, relecture après sauvegarde et enlèvement des huit formes. Vu en capture automatique du jeu : éventail, coupole, caissons, arêtes.
- Pas vérifié : shaders, Voxy, Axiom, WorldEdit, serveur dédié, rotation et miroir. Avis de l'auteur du serveur : en attente.
- Ambiances Hogwarts Legacy : dessins originaux dans le même esprit, rien n'est copié.

## 0.9.0 : tout ce qui est sur les captures d'ambiance

- Avis sur la 0.8.0 : « Juste incroyable. Vraiment exceptionnel. » Demande : plafonds rectangulaires, verrière avec porte, rampes d'escalier, murs, plafonds, verre.
- Le compas sculpte maintenant dans les trois dimensions (`Sculpture.java`) : 27 formes, choisies dans un menu en images (clic droit dans le vide). Plus de défilement forme par forme.
- Nouvelles formes : plats, octogones, pendentifs, charpente ; verriere_porte, verriere, lancettes, cloison, portail ; panneaux, arcature, boiserie, applique ; rampe, rampe_pleine, rampe_lambris ; lanterne, lustre_roue, lustre_bras.
- Le plafond étoilé des captures est devenu un plafond à octogones et losanges : règle « pas d'étoiles ».
- Les portes ne sont pas fournies : le vide laissé fait 1 ou 2 blocs de large sur 2 de haut, pour une porte de Minecraft.
- Lampes : lumière 15. Bloc de l'autre main : nervures, ou vitres si c'est du verre.
- Nouveaux blocs : 18 verres (uni, losanges, petits carreaux × 6 couleurs).
- Avis de l'auteur du serveur : en attente. Pas vérifié : shaders, Voxy, Axiom, WorldEdit, serveur dédié.
- Pas encore fait : cadres et tableaux, tapisseries, vraies portes assorties, canapés.

## 0.10.0 : pièces à poser et courbes affinées

- Avis sur la 0.9.0 : trop « modèle 3D », trop écrasant. Refusés : le niveau de détail réduit, et le voxel (marches de 2 pixels) : « Pas de voxel ». Validé sur rendu : vraies courbes, moulures biseautées, balustres tournés.
- **Le partage** : le compas ne garde que les arcs, les voûtes et les plafonds (10 formes). Tout le reste est en pièces posées à la main (42). Les lumières sont retirées, jamais demandées. Pas de porte.
- **Tout ce qui est au mur est un vrai bloc plein**, relief par-dessus. Même règle pour les sols et le plafond à lattes.
- Matière : bloc de l'autre main, sinon pièce voisine, sinon mur touché, sinon dernière employée. Tout se change ensuite à l'équerre : bloc dans l'autre main, clic sur la partie visée ; accroupi pour toutes les pièces identiques qui se touchent. Vaut aussi pour les voûtes.
- Équerre sans bloc : coupe ou réunit deux panneaux, ajoute le relief sur un autre côté, tourne une pièce.
- Arcs, dentelle, accolade, fenêtre cintrée : une pièce = un demi-arc, largeur prise sur l'ouverture (24 blocs au plus).
- Code : `forme/` (dessin, sans dépendance au jeu), `pieces/` (blocs), `compas/Voutes.java`. `Sculpture.java` ne sert plus qu'à afficher les anciens ouvrages déjà posés.
- Le chapiteau suspendu a la taille de la colonne.
- Pas repris des captures : inscriptions (sorts de Hogwarts Legacy), statues, meubles, tapisseries.
- Pas vérifié : shaders, Voxy, Axiom, WorldEdit, serveur dédié.

## Après la 0.10.0
- **0.10.0 refusée** : l'onglet « Pièces à poser », la matière prise en main gauche, les murs trop en relief et les sols.
- Nouvelle direction, en attente de validation sur rendu : vrais blocs pleins, un objet par matière, relief d'environ 2 pixels, décor sur 4 côtés, plus de variantes ; gothique, pics, arches et dentelle conservés ; peinture à l'équerre sur les blocs normaux ; sols redessinés d'après ses références.

## 0.11.0 : vrais blocs, pièces au mur, panneaux inclinés
- Rendu des vrais blocs validé (« Oui. Voilà, merci. »). Ajouts demandés : pièces posées contre le mur « comme un tableau », rampes, piliers, chapiteaux, bas de mur, panneaux inclinés pour les escaliers, anciens compris.
- 472 objets : une pièce dans une matière. Tout vient de `finitions.json` ; une matière de plus = une ligne.
- Clic sur un mur : pics, arches, colonnes, chapiteaux ont leur axe dans le plan du mur, l'arrière n'est pas dessiné. Clic au sol : pièce entière.
- Mur incliné : prend le sens d'un voisin incliné, sinon de l'escalier, sinon monte à droite (accroupi : à gauche). Le dernier rang passe devant le mur ordinaire.
- Équerre avec un bloc dans l'autre main : repeint aussi les blocs ordinaires du mod (même forme, autre matière) et les anciens panneaux (cadre, fond, filet séparés).
- Retirés, jamais publiés : sol à écailles, frise tressée. Renommé, jamais publié : `panneau` devient `panneau_mural`.
- Vérifié par test automatique : pose, matières, sauvegarde, pose au mur, sens de la pente, équerre. Vu en captures automatiques : murs, pièces au mur, sols, escaliers, charpente, objets.
- Pas vérifié : shaders, Voxy, Axiom, WorldEdit, serveur dédié, nombre d'images par seconde. Avis de l'auteur : en attente.

### Avis de l'auteur sur la 0.11.0
- « Franchement c'est pas mal. »
- Murs gothiques : retirer la 3D, « elle rend bizarre ». Compris comme : dessin à plat, sans nervures en relief.
- Sols : « toujours pas de bon sol ».
- Anciens et nouveaux blocs « se fusionnent assez mal » : corriger des éléments ou ajouter des raccords.
- Demande : plafonds simples, autres que les voûtes.
- Problème de fond : pas de pâte graphique unie et cohérente.
- Mesuré : contraste des anciens marbres 20 à 81, des marbres usés 6,5 à 9 ; filet doré sur 14 finitions sur 26.
- Rien n'est encore modifié. Retoucher les anciens blocs demande son accord.

### Avis sur les rendus 16 et 17, et nouveaux kits (rendus 18 à 21, rien de codé dans le mod)
- Gothique peint : validé (« on tiens un truc vraiment bien la »). Refaire tous les blocs dans cet esprit : à discuter, rien n'est décidé.
- Règle : « tout doit absolument être en kit ».
- Oui : tapis, encadrements et habillage des fenêtres, bord de galerie, cheminée, niches et socles, bibliothèque, rideaux, vitraux d'après ses images.
- Non retenu : escalier complet. Laissé de côté : extérieur (risque de « spam » de modèles 3D).
- Rendus faits par `outils/rendu/su.py`. Avis de l'auteur : en attente.
- Constaté : un marbre très veiné (rouge royal) noie les ombres peintes ; un marbre calme les laisse lire.
- Push : toujours pas autorisé.

## 0.12.0 : kits, ombres peintes, accord des anciens et des nouveaux blocs
- Autorisation de coder et de pousser : « Oui, push, on vas voir ce que ça rend, du coup. » Il juge les kits, le gothique et les plombs en jeu.
- Les panneaux, pilastres, cimaises et corniches ne sont **pas** repeints : il veut d'abord voir le gothique en jeu.
- `outils/peintre.py` peint à 32 pixels par bloc. Les ombres sur bois ou marbre deviennent des rectangles plats (matière, clarté) dans `peintures.txt` : l'équerre peut toujours changer la matière. Livres, verre, tissu et tapis sont de petites images.
- Une arête claire ne peut pas venir d'une couleur : on retire l'ombre d'orientation du jeu sur ces pixels. Non vérifié avec des shaders.
- Nouveau genre `KIT` : pièce de plusieurs blocs, posée d'un clic depuis son appui. Un tronçon part du bout du précédent. Accroupi : contre un mur.
- Les voûtes du compas gardent leur dessin (style 0). Colonnes et chapiteaux sculptés : style 1. Le reste : style 2, pans plats.
- Matières ajoutées : bois tourné (fil plus calme) et dorure patinée. La dorure d'origine n'est pas modifiée ; les finitions des pièces utilisent la patinée.
- Compilé, 13 essais automatiques réussis, captures dans le vrai jeu regardées (salon, gothique, arches, plafonds, vitrail, galerie, objets ; anciennes scènes inchangées sauf arches à dentelle et en accolade, désormais pleines). Avis de l'auteur en jeu : en attente.
- Pas vérifié : shaders, Voxy, Axiom, WorldEdit, serveur dédié, images par seconde.

### Avis de l'auteur sur la 0.12.0 en jeu
- « Dans l'ensemble, c'est pas très bien réussi », et « réelle baisse de performance ». Les meilleurs blocs sont ceux qui ont peu de 3D, sauf colonnes et balustrades.
- Réussis : mur de marbre rouge (panneaux, demi-lunes, colonnes), mur gothique (sauf des points blancs qui clignotent).
- Colonnes dans les angles : à revoir, pas comme il l'entendait.
- Demande : trouver l'entre-deux. Claires-voies et pics en panneaux 2D, comme des vitres ou des barreaux ; équerre pour centrer ou coller au mur ; image prolongée de 1 à 3 blocs vers le bas sans collision, pour les meubles.
- Mesuré (`outils/rendu/m1.py`), faces par bloc : rosace 475, encadrement d'angle 266, rampe 250, crête 238, frise 228, gothique 220, corniche 127, lambris 67, tapis 3, rideau 2. Un bloc ordinaire a 1 à 6 faces.
- Causes : ombres peintes posées en rectangles au lieu d'une vraie texture ; points blancs = joints entre ces rectangles ; colonne murale qui remplace un bloc du mur.
- Proposition (rendu 22, rien de codé) : texture unique sur les murs, panneaux plats à deux faces pour l'ajouré, vraie 3D réservée aux colonnes, balustrades, chapiteaux et poutres.

### Réponses sur la légèreté (rendu 23, rien de codé)
- Panneaux plats : validés (« je préfère que sur le côté ça paraisse plat que ça lag »).
- Il veut garder la peinture à l'équerre avec n'importe quel bloc, même sur les murs 2D. Bandeau et bas de mur : la 3D actuelle ne le dérange pas.
- Colonne : posée normalement dans son bloc ; états centre, mur, et coin. Image prolongeable au maximum, partout où c'est possible.
- Référence : tout ce qui précède la catégorie « Murs » est bon. Les catégories ajoutées ensuite sont à reprendre.
- Règle proposée : 30 faces visibles au plus par bloc, comme les corniches de base (30) et le fût des colonnes de base (18).
- Peinture libre sur une seule face : au premier usage d'un mélange, le client compose l'image (dessin, ombres, blocs choisis) dans une place réservée de l'atlas. Repli : le découpage en rectangles actuel. À prouver dans le jeu avant de convertir le reste.
- Prolongement : l'image appartient au bloc du haut ; trop longue, elle peut disparaître quand ce bloc sort de l'écran.

### Tapis persans, colonnes détaillées, balustrades (rendus 24 à 27, rien de codé)
- « Non d'abord on voit comment on fait tout bien » : ni code ni push pour la 0.13.0.
- Plafond : 30 faces par bloc, 40 pour ceux qui en ont besoin.
- Peinture sur une face : accord réservé, la limite l'embête. Les places libérées se réutilisent ; au-delà, retour aux rectangles, jamais de blocage.
- Colonnes : la version simple l'est trop, il aimait le détail. Nouveaux rendus : feuillage et volutes peints, 34 faces au plus.
- Balustrades : « parfait ». Demande plus de modèles, des boules aux bouts et un poteau posable librement à l'équerre.
- Image prolongée (0 à 8 blocs) : « bien ».
- Tapis de la 0.12.0 refusés. À refaire en persan, en blocs pleins et en tapis minces, avec beaucoup de variations.

### Tapis d'apparat, chapiteaux, têtes de poteau (rendus 28 à 31, rien de codé)
- Rendus 24 et 25 : seuls les deux médaillons passent « encore » ; le reste refusé, trop simple, pas assez « waw », pas accordé au château. Deux photos de référence : champ bordeaux, bordure noire, crème et vieil or, dessin très dense. Inspiration seulement, rien n'est copié.
- Nouveaux tapis (`outils/rendu/tb.py`) : dessin vectoriel d'un quart, réduit à 32 pixels par bloc. Trois dessins, six couleurs.
- Colonnes : acceptées, sauf le chapiteau à feuille centrale fendue (forme malheureuse, traits penchés). Ne plus jamais dessiner de feuille ovale fendue au milieu.
- Balustrades : « good ». Têtes boule, pomme de pin, urne, pyramide : refusées. Nouvelles : tablette, gradins, coussin, boule cannelée.

### Équilibre des tapis, décors en images croisées (rendus 32 et 33, rien de codé)
- Tapis 28 et 29 : trop détaillés cette fois. Il demande un équilibre. `tb.py` a maintenant trois niveaux (`NIV` 0 dense, 1, 2 simple) ; proposés : A = niveau 2, B = niveau 1.
- Chapiteaux : tous gardés (godrons, palmes, entrelacs, menuiserie).
- Têtes de poteau : il adore les versions en images croisées (boule ciselée, fleuron, vase couvert). Remises, et à faire aussi en blocs de décoration posables seuls. Huit faces chacune.
- Remplissage du tapis par rectangle : pas de réponse, à redemander.

## Tapis adaptables et petits décors (dessinés, pas codés)
- Tapis : il préfère la version B. Rendu laine ajouté (pixels francs, couleur qui varie d'un nœud à l'autre), sans reprendre aucun dessin de Conquest.
- Le tapis doit s'adapter à la taille et à la forme posées : `outils/rendu/tc.py`. Bordure, champ répété, médaillon et coins choisis selon la place ; plusieurs médaillons si couloir ; champ seul si forme en L ou trouée ; suit les marches.
- En jeu, le médaillon aura quelques tailles fixes (pas une taille continue comme sur l'aperçu). À prouver en jeu.
- Petits décors : `outils/rendu/dk.py`. Globe, sphère armillaire, lunette, plante en images croisées ; livres et parchemins en petites boîtes peintes (les images croisées y passaient mal). Il compte en faire davantage dans une autre conversation : ne pas étendre ici.

## Dernier avis avant changement de conversation (27 décembre, rien de codé)
- « On va dans le mur » : trop de pièces refaites d'un coup, sans validation une par une.
- Tapis adaptables : validés (« Tapis bien »).
- Petits décors en volume (`dv.py`) : livres 3D oui, parchemin oui, sablier d'accord, longue-vue il hésite, plume et encrier non. Objets ronds en polygones : non (« polygone étrange, plus moche »). Pour eux, deux images plates croisées. « Des détails, pas de la 3D » : le travail attendu est dans la texture.
- Pas d'avis précis sur la cloche à papillon ni sur la plante.
- Relief sculpté puis peint (`rel.py`, `me.py`, `sc2.py`) : vitraux, cheminée, bibliothèque, rideaux « et tout le reste » refusés, « vraiment bizarres à l'œil ». À refaire. Raison exacte pas encore dite.

## 0.13.0-essai1 : la methode legere, a prouver en jeu (27 decembre)
- Autorisation de l'auteur : coder cinq pieces et les pousser sur prototype. Rien d'autre.
- Methode : une image par face, composee par le jeu au premier usage (dessin et ombres + textures des blocs choisis), dans 800 places reservees de la planche. Voir `Toiles.java`, `Composeur.java`, `outils/toiles/faire.py`.
- Cinq pieces : point de Hongrie a bordure, fenetre gothique a taille libre, corniche a denticules avec angles, cadre vide a perles, arche en plein cintre de 2 a 16 blocs. 26 faces au plus par bloc.
- `faire.py` se lance a la main (demande scipy) ; ses images sont versionnees dans `src/main/resources`.
- Le verre se peint par sa bordure seulement ; les carreaux gardent leurs couleurs.
- Immersive Paintings (lu dans son code) : il demande un mur plein derriere et rien de solide devant. Le cadre n'a pas de collision et son milieu ne se vise pas.

### Dessins valides dans cette conversation (outils/toiles)
- Vitraux : 6 motifs, 6 couleurs, toutes tailles. Dix autres styles de fenetres. Cheminee. Bibliotheque et echelle. Rideaux. Cadres vides et miroirs. Arches : douze modeles.
- Plafonds : les dix en bois. Refuses : platres, ciel etoile « enfantin », voutains. Carte du ciel : pourquoi pas. Il veut des astres heraldiques, medievaux : soleils, lunes, etoiles.
- Corniches : les huit avec bloc d'angle.
- Sols : tous les bois. Refuses : ardoise a joints clairs, et le reste ne plait pas. Reference : dallage creme a pans coupes et cabochons noirs.
- L'interdit « lunes, soleils, etoiles » est leve par l'auteur : il venait d'une autre conversation.
- Rappel de l'auteur : « tu t'eloignes un peu du style de base ». Se recentrer sur le bois brun, le marbre use, les couleurs eteintes.
- A faire ensuite, dans l'ordre accepte : sols, facades, finition des toits, fer forge, faience, serre, murs vieillis, habillage d'escalier.
- Dessines depuis, en attente d'avis : plafond a astres heraldiques et dallage a cabochons d'apres sa capture (`outils/toiles/astres.py`).
- Une fenetre garde sa taille dans chaque bloc : au moment de dessiner, le jeu ne montre que les voisins immediats. Apres une copie d'Axiom ou de WorldEdit, un clic d'equerre la remesure.
- Pas verifie : shaders, Voxy, Axiom, WorldEdit, serveur dedie, Immersive Paintings, images par seconde.

## 0.13.0-essai4 (retour du 27 decembre 2026)
- Essai3 juge mauvais en jeu : cadre, sol, corniche et arche sortaient sans dessin. Cause : reserve de 800 images, remplie par les tailles intermediaires d'une fenetre montee bloc par bloc, jamais rendue. Corrige : 2646 places, images identiques partagees, une seule image pour les faces sombres, menage automatique quand la reserve est pleine.
- Fenetres jugees trop petites : un seul dessin jusqu'a 12 de large (arcs dans l'arc a partir de 6), ouverture remplie d'un coup jusqu'a 60 x 60.
- Plafond a caissons d'astres : refuse. Il veut la Sainte-Chapelle : fond bleu, etoiles heraldiques diverses qui font un vrai ciel, un autre avec des lunes, un autre avec des soleils. Dallage a cabochons : a faire plus petit, c'est un carrelage.

## Avis sur la 0.13.0-essai4 (27 decembre 2026)
- Les cinq pieces : « oui, ca rend, c'est bon ». Fenetre vue avec ses shaders, dedans et dehors.
- Vitres : il veut de vraies vitres, la lumiere ne les traverse pas. Il craint les bugs.
- Ciels : dessin refuse, trois images de reference donnees (etoile gravee a huit branches, soleil a rayons ondules sans visage, croissant heraldique ombre).
- Carrelage : quatre par bloc, texture a refaire, trop loin de la direction artistique.
- Il veut tout coder et compiler en une fois, et economiser les tokens. Suite dans une nouvelle conversation : voir PASSATION.md.

## 0.13.0 : le grand lot (27 decembre 2026, accord de l'auteur pour pousser sur prototype)
- Essai4 : « ça rend, c'est bon ». Vitres exterieures : pas convaincu, il verra a l'usage. Plus de fenetres dans cette version.
- Codes : tapis persans (6 couleurs, minces et en blocs), 8 balustrades, poteau et 7 tetes, 3 colonnes x 5 chapiteaux, bibliotheque, casier a parchemins, echelle, cheminee, 3 rideaux, cadres et miroirs, 4 parquets, carrelage, 10 plafonds, 7 corniches, 11 arches, 3 ciels et une frise. Code dans `Lot2.java`, dessins dans `outils/toiles/lot2.py` et `ciels2.py`.
- Ciels refaits d'apres ses trois images : etoile a huit branches hachuree, soleil a flammes sans visage, croissant epais. Lys retires. Carrelage : 4 par bloc.
- Methode demandee : plus de rendu 3D, travail groupe, demander avant de lancer.

## 0.14.0 : tri, reparations et placement (27 decembre 2026)
- 0.13.0 validee : tapis, colonnes (bague ouverte a fermer), balustrades (raccord d'escalier a refaire), bibliotheques, cadres, sols, plafonds, corniches, rideaux, arches. Fenetres : rework plus tard.
- 83 anciennes pieces retirees du jeu avec son accord (il accepte qu'elles disparaissent de ses mondes). Leur dessin reste dans le code (`Piece.retiree`), et la branche `anciennes-pieces` garde la 0.13.0 complete.
- Section Murs intacte. Gardes : charpente, niches, socles, galeries, encadrements et vitraux.
- Cheminee en kit de sept pieces. Rideaux : clic droit pour ouvrir ou fermer. Boiseries d'escalier dans le nouveau style (six dessins). Claire-voie, pics, crete et frise en panneaux plats, prolongeables de 0 a 8 blocs a l'equerre.
- Placement : les toiles se posent maintenant comme un bloc ordinaire (`getStateForPlacement`), la finition est ecrite dans l'etat du bloc, et `Mesures` reprend les pieces posees ou retirees par un outil.
- Ajoute avant livraison (capture du plafond) : la matiere file d'un bloc a l'autre sur toutes les toiles, la corniche a un dessus, et corniche, boiserie, balustrade et panneaux plats entrent dans la colonne voisine.

## 0.14.1 et 0.14.2 (27 decembre 2026, retours sur la 0.14.0)
- Colonnes de matiere : se posent dans les coins, fut cannele comme les colonnes a chapiteau. Colonnes a chapiteau : quatre en carre fusionnent (equerre, accroupi). Les deux montent au clic. Cannelures adoucies.
- Boiserie d'escalier : descend dans le creux des marches, dos ferme. Cheminee : montants raccordes au linteau et au foyer, cannelures continues.
- Tapis en bloc : dessin sur les quatre cotes ; equerre : avec ou sans bordure. Panneaux plats : bras vers les voisins comme une vitre, claire-voie et pics raccordes.
- Petits decors : gros lot demande, planche de style a valider d'abord. Pas forcement en images croisees, 3D legere possible, la texture avant tout.

## Meubles : essai a comparer (27 decembre 2026, rien dans le mod)
- Dix meubles d essai dessines par `outils/rendu/mb.py` (64 px par bloc, geometrie libre). Fiche pour un autre chat : `meubles/FICHE.md`. Il comparera les deux.
- Decors : tri 3D / 3D legere / 2D accepte, petits decors a 64 px, statues et armure a faire par Claude, lampes voulues mais pas en full 3D. Pas de limite de faces pour les meubles, mais le moins possible. Il veut une vraie diversite.

## Meubles recus de l'autre chat (28 decembre 2026, pas encore dans le mod)
- `meubles/recus` : modeles et textures (version 15, voir LISEZMOI.txt). Chaque pixel est exactement un des 13 tons d'une matiere de `teintes.json` : repeinture possible par couleur ou par bloc, sans retoucher les modeles (essai : `outils/rendu/mj.py`).
- Demande : l'equerre doit peindre avec une texture de bloc, mais aussi changer seulement la couleur (velours bleu sans bloc de velours). Propose : teinture vanilla dans l'autre main.
- References de qualite : lit a baldaquin et canape sculpte. 16 petits decors d'essai a valider.

### Avis sur les petits decors (28 decembre) et memoire
- Retires : assiettes, peau de bete, planche botanique, carte, fioles en 3D. Moyens mais gardes : pendule, buches, sablier, herbes sechees, feuilles eparses. Fioles, plantes, pots et lampes : images croisees. Grimoire : pages plates. Papiers au mur : sobres. Tapis rond : motifs des autres tapis.
- Teinture dans l'autre main : d'accord, a etendre aux autres blocs. Il craint la memoire et le lag sur un serveur entier.
- Mesures : planche d'images 8192x8192, dont 6141 images de textures continues (25 Mpx avec marges). Images des meubles : 41 % remplies.

## 0.15.0 (28 decembre 2026)
- Textures de murs : une grande image par matiere (`block/grand`), etalee par `Etalage.java`. Continuity ne sert plus. Planche du jeu : 8192x8192 -> 8192x4096.
- 73 meubles recus et 22 petits decors, compiles par `outils/rendu/compiler_meubles.py` (a relancer a la main apres un changement). Images neutres, couleur portee par les sommets : aucune image par couleur. Un meuble non teint n'a aucune donnee.
- Equerre : teinture dans l'autre main ; bloc dans l'autre main = sa couleur ; mains vides = couleur suivante ; accroupi = origine. Murs : meme materiau dans la couleur s'il existe. Blocs neufs : velours et bois peints, 16 couleurs.
- Bouquet et vase separes : un bouquet pose sur un vase descend dedans.
- Essai de charge : 4096 meubles teints, 652 000 faces, 1,2 ms par tick, 95 ms de pose.
- Planche 3 (`outils/rendu/dd.py`) : plantes, pots, lampes, papiers refaits d'apres ses captures. A valider, hors du mod.

## 0.15.1 (28 decembre 2026)
- Meubles : faces manquantes remises (outils/rendu/boucher.py), dos des faces assombris, verifie en rendu sous tous les angles.
- Hitbox : une boite par case. Demi-dalle pour assises, lits, table basse ; bloc plein pour tables, bureaux, armoires.
- Equerre : seule = decalage d'un demi-bloc ; accroupi = couleurs d'origine ; teinture = couleur ; bloc = sa couleur. Le defilement des couleurs est retire.
- Tapis ronds : ce sont des blocs du sol, extensibles jusqu'a 11 blocs. Les 12 anciens meubles tapis_rond_* sont retires (ceux deja poses disparaissent).
- Petits objets : descendent sur les meubles bas (forme dynamique).
- Planche 4 (outils/rendu/de.py) : papiers valides, plantes abandonnees pour l'instant, lampes refusees.

## 0.15.2 (28 decembre 2026)
- Meubles : les contours en escalier suivent le bord exact des planches (outils/rendu/raccords.py) : plus de trous, et les faces ajoutees en 0.15.1 disparaissent. Les faces que personne ne voit sont retirees.
- Chaises, fauteuils et lits agrandis ; lit a baldaquin de deux blocs sur deux.
- Meubles qui se rattachent (etat place) : tables, bureaux, commodes, armoires, buffets, vitrines, consoles, etageres. Les bureaux n'occupent plus que le sol.
- Sols et plafonds : plus de donnees par bloc tant qu'ils ne sont pas repeints (miroir de l'etat = repeint). Finitions gardees en memoire. Quatre fois moins d'images composees.
- Tapis ronds : prennent le motif et les matieres du sol voisin ; grandissent d'un clic, accroupi pour prendre la place du sol.
- Corniches affinees (16 pixels de haut, 9 de saillie) ; elles passent derriere une colonne d'angle.
- Papiers de la planche 4 dans le mod.
- Planche 5 (outils/rendu/df.py) : lampes d'apres ses references. En attente de validation.

## 0.15.3 (28 decembre 2026)
- Cause des trous de 0.15.2 : le lissage effacait des pixels peints la ou une planche croise une autre face. Il est maintenant controle a l'oeil (outils/rendu/oeil.py, vraie perspective) et annule si quelque chose s'ouvre. Faces manquantes remises seulement la ou l'on voit au travers.
- Sieges et lits a l'echelle d'un joueur assis (15 px de large), proportions gardees : largeur, hauteur et profondeur ensemble. Lit a baldaquin : deux blocs sur trois. Hauteur d'assise propre a chaque siege.
- Meubles rattaches : vrai prolongement (JOINT dans compiler_meubles.py), sans pieds ni joues au milieu ; un seul montant entre deux armoires.
- Poele : le feu s'arrete au montant et ne se teint plus.
- Point de Hongrie : un chevron = un bloc, joints plus doux ; periode de 2 x 4 blocs. Un sol en main, clique sur un tapis rond, passe dessous (accroupi : il se pose dessus).
- Luminaires (outils/rendu/lf.py, planche 5) : douze lampes en silhouettes croisees, 10 a 76 faces. Reverbere et candelabre s'empilent ; lustre et lanterne suspendue s'allongent par le bas ; equerre : lustre centre sur un bloc ou sur quatre.
- outils/toiles/faire.py efface tout le dossier des toiles : le relancer demande de restaurer les autres images (git checkout).

## 0.15.5 (28 decembre 2026)
- Il demande de corriger aussi ses modeles d'origine, sous tous les angles. `outils/rendu/solide.py` : decoupes en escalier -> polygones droits accroches aux planches voisines ; volumes ouverts -> coeur plein et fond ; les faces debordent d'un rien. Defauts repris un par un dans `reparer` (compiler_meubles.py) : poignee du poele, matelas du lit, piliers des arcades. meubles/recus n'est pas modifie.
- Raccords refaits (`outils/rendu/jonction.py`) : plus de panneau invente. Le dessin s'elargit jusqu'au voisin, colonnes jumelles, tiroirs repetes, console et vitrine redressees. Lit simple : deux cote a cote font un lit double.
- Luminaires redessines en petits volumes fermes (les plans croises etaient laids de pres).
- Sols : cinq contours seulement, assembles par quarts, images preparees a l'entree dans le monde ; envoi a la carte graphique groupe en rectangles, une ecriture par niveau pour tout le lot (cause probable du gel a chaque pose). copyTextureToTexture abime la planche : ne pas s'en servir. Le journal signale un envoi de plus de 12 ms.
- Points de vue du controle : par-dessous et tout pres aussi. Resultats gardes dans /tmp/finir.

## 0.16.0 (28 decembre 2026)
- Modeles refaits par l'autre chat (`meubles/modeles`, zip ateliers1896_reprise) : pris tels quels, sans retouche. solide.py, jonction.py, forme.py et les corrections par meuble sont retires.
- 39 meubles en modules d'un bloc (`_seul _gauche _milieu _droite`, `joint` = 1), y compris fauteuils, chaises, bureaux, armoires, vitrine et les deux lits. Plus aucun meuble de deux blocs de large, sauf le tableau triple (trois). Un module pose a cote prend les couleurs du voisin ; l'equerre agit sur toute la rangee.
- Echiquier : objet a part, a poser sur une table. Feu du poele : texture a part, jamais teintee.
- Les meubles larges poses avec une version precedente gardent une case de trop : les casser et les reposer.
- Controle d'un modele recu : `python3 meubles/outil/controle.py dossier`.

## 0.17.0 (28 decembre 2026)
- Carres sombres au bord des plafonds et des sols : le jeu donne les ombres d'angle coin par coin dans un ordre fixe ; nos faces commencaient a un autre coin. `Rendu.depart` les remet dans l'ordre.
- Bibliotheque (`outils/rendu/bl.py`) : lampe a petrole, lampe a bras, applique tulipe, lampadaire, lanterne hexagonale, grand lustre ; pupitre a livres, table a consoles et grille en modules ; piedestal, vase, fleche. Maquette dans `CapturesClient.bibliotheque`.

## 0.18.0 (29 decembre 2026)
- 57 modeles recus en 24 lots, pris tels quels. 18 en modules. Leurs couleurs ne sont pas celles de `teintes.json` : l'equerre ne les peint pas.
- `lampe_opaline` recue remplace celle de `bl.py`. Les versions eteintes sont des objets a part. Lits d'infirmerie et a lancettes reculent d'un demi-bloc : deux blocs justes.

## 0.19.0 (30 decembre 2026)
- Petits objets a combiner (`outils/rendu/po.py`, onglet a part) : 33 objets, surtout deux plans croises. `Composition` : jusqu'a 8 par bloc, poses au point vise, l'un sur l'autre pour livres et coffrets ; clic gauche en retire un. L'equerre ne les teint pas encore.
- Meubles garnis : a main nue, un meuble ouvert change de contenu (6 assortiments, `Garni`). Les etageres sont mesurees par `rayons()` dans le compilateur.
- Corniches : les joints des planches ne passent plus dans les moulures (`Composeur.milieu`). « Boiserie d'escalier » renommee « Boiserie de mur » : elle marche aussi sur un mur droit.
- Piece de reference : bureau de professeur (`CapturesClient.bureau`).
- Miniaturia et Cocricot : seulement des references d'ambiance, rien n'est copie.

## 0.20.0 (30 decembre 2026)
- Petits objets de la 0.19 juges trop simplistes : refaits par cuisson (`cuire.py`, `lu.py`, `ob.py`). Une forme detaillee est eclairee (reflets du metal, creux), puis ramenee a 64 pixels par bloc sur une forme legere. Les tons des matieres du mod restent exacts.
- Les 58 modeles recus de l'autre IA repartent a refaire : archive et consignes donnees a l'auteur.
- Un petit objet pose presente maintenant sa face au joueur (il etait tourne de dos).

## 0.21.0 (30 decembre 2026)
- Les 58 modeles refaits par l'autre chat remplacent ceux de la 0.18 (memes identifiants). Le mod passe de 66 700 a 43 200 faces. Lits livres de z = 0 a 32 : plus de decalage dans le compilateur.
- Les petits objets cuits de la 0.20 ne plaisent toujours pas a l'auteur : ils partent chez l'autre chat avec une consigne, il les rendra refaits.

## 0.22.0 (31 decembre 2026)
- Demande de l'auteur : ranger soi-meme les petits objets dans les meubles. L'objet en main se pose sur l'etagere visee ; clic gauche dessus pour le reprendre. Les objets sont gardes par le meuble (`MeubleEntite.objets`, repere du meuble), 24 au plus. Un meuble ou l'on range a la main perd son assortiment tout pret. L'etagere murale s'ouvre aussi au rangement.
- Une lampe rangee dans un meuble est dessinee mais n'eclaire pas.

## 0.23.0 (31 decembre 2026)
- Les petits objets et contenus d'etagere refaits par l'autre chat remplacent les miens (meubles/objets/). Le nautile (`coquille`) est retire a la demande de l'auteur ; `cadre_photo` garde son identifiant et montre une fleur sechee. L'outil de cuisson (cuire.py, lu.py, ob.py) est supprime : l'auteur prefere les modeles de l'autre chat.

## 0.24.0 (31 decembre 2026)
- L'auteur trouve l'ensemble artificiel. Causes retenues avec lui : meubles et objets sans les ombres du jeu, trois styles, tailles de pixels. Accord pour : ombres du jeu, panneaux vraiment plats, textures des boiseries. Calmer la piece : pas decide.
- `shade: false` des modeles recus n'est plus suivi : ombre d'orientation, ombre des angles (AO) et une ombre douce au sol (`Traceur.ombre`). Une face claire d'une lampe brille (drapeau 8 dans meubles.bin, liste ECLAIRE).
- Panneaux de mur (moulure, incruste, gothique, lambris, encadre, plinthe, cimaise) : une image plate par face, `outils/toiles/boiseries.py`. Les blocs `*_lambris` et `*_cadre` passent par `MurModele`. Les versions inclinees, plus proposees, gardent leur ancien relief. Corniche, pilastre et demi-lune aussi.
- Bois des boiseries (`fil_calme`) : fil long et peu contraste, dans la gamme des meubles.

## 0.25.0 (31 decembre 2026)
- Unification validee sur images d'essai. Regle : murs, colonnes et sol ont le grain du parquet brun ; meubles et objets restent en aplats calmes. Meme echelle, 32 pixels par bloc.
- Bois des boiseries (`fil_parquet`) : le grain vient des lames du parquet, cinq tons. Le bois tourne des colonnes et des arches est exactement le meme : adouci, il ressortait.
- `panneau` et `lambris` redessines en tons entiers (`Tons`) : moulure creusee, table en relief, sans dorure ni motif. Un lambris de deux blocs a un petit panneau au-dessus du grand. Cimaise sans losanges. Marqueterie, gothique et marbre encadre inchanges.
- Cadres : memes dessins, moulure deux fois plus fine (`lot2.cadres`, trace au double puis reduit).
- Chandelle, chandelier a cinq branches, lampes de soie et a vitrail, bougies au mur : images croisees (`outils/rendu/lu.py`), dessinees ici dans l'esprit des references de l'auteur. `bougie_murale` est nouvelle.
- Cannelures arrondies (`adoucir`), tranche des cadres plus fine et moins noire. Le panneau moulure n a plus de filet a peindre ; la marqueterie garde le sien.
- Denticules plus fins. Colonnes legeres proposees aussi en brun cire sans dorure.

## 0.26.0 (31 decembre 2026)
- Retours de l'auteur sur la 0.25 : le bloc de planches n'avait pas la teinte du panneau, la corniche avait garde son ancienne forme, bibliotheque et colonnes ne montraient pas de difference.
- Bloc de planches (`lames_larges`) : le bois des panneaux, coupe en lames. Noyer dore moins jaune : le meme bois, plus clair.
- Corniches : 5 pixels de saillie au lieu de 9, moulures en tons entiers comme la cimaise des lambris.
- `outils/toiles/tons.py` : les neuf tons du parquet. `accorde` y ramene plafonds, chapiteaux, corniches, cheminees.
- Bibliotheque : portes comme les panneaux des lambris, montants simples, plus de losanges dores ni de decoupe.
- Image « moulures » : fronts des socles, tailloirs, bagues, corniche de bibliotheque et tablette de cheminee, fil couche. Colonnes de pierre comprises.
- Les blocs `*_colonne` en bois prennent la geometrie des colonnes a chapiteau (`MurModele.colonne`), sans marches. Les pierres gardent leur modele.
- Tous les luminaires passent en images croisees sauf la lampe de banquier, a la demande de l'auteur (et la lampe de notaire, de la meme famille, l'opaline et l'applique a crosse, de l'autre chat). Theiere et tasse : le volume d'ivoire valide a l'essai.

## 0.28.0 (31 decembre 2026)
Regroupe la 0.27 et la 0.28, a la demande de l'auteur. Ses objets refuses a l'essai (pendule, sablier, papiers...) n'ont pas change : il les fera redessiner plus tard.
- Tri : `cache` dans meubles.json retire un objet de l'inventaire sans toucher aux mondes. Theiere et tasse reviennent au modele de l'autre chat.
- Livres : une seule famille (`outils/rendu/lv.py`). La rangee remplit son bloc et se prolonge ; la pile grandit d'un quart de bloc par clic (`niveau` 1 a 4), puis continue dans le bloc du dessus. `variantes` : plusieurs dessins, le choix est garde dans `Objet.tour` au-dela de 16.
- Un seul systeme de pose : rangee, pile, vase, bouquet, casque et coupe couverte sont des petits objets comme les autres. Un bouquet va dans le vase vise.
- `Pincette` : fleches du clavier pour un pixel, accroupi pour la hauteur et la rotation, clic droit pour prendre puis poser. Le contour du jeu ne montre que l'objet vise (`Composition.getShape` avec un joueur) : pas de rendu a part.
- Equerre sur un petit objet : modele suivant de son groupe (`groupes`). Sur un tableau, un lutrin ou une vitrine : accroupi, si le meuble n'est pas teint.
- Vitrines : vraies vitres (drapeau 16 dans meubles.bin, faces transparentes que le regard traverse), et deux modeles sans tablette.
- Bibliotheque : dessus et cotes des livres (`Lot2.livres`), couleurs dans deux lignes de l'image cachees par la planche. La tablette deborde des joues d'un pixel : dans le meme plan, elle scintillait.
- Cheminee : table moulee des lambris, console courbe, doucine en biais, cadre de pierre autour du feu. `ch.premier` garde l'ancien dessin pour les ornements de corniche.
- Lampes : abat-jour a quatre plans, lueur chaude sur le meuble ou le mur (`Traceur.lueur`), sauf la lampe de banquier.
