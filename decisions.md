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

## À revoir
- Pierre, version 3 (0.2.0) : refusée, trop sombre et trop contrastée. La version 2 (0.1.0) était préférée, mais trop plate.
- Damas aux roses : refusé dans toutes ses tailles.
- Papier peint, version 1 (tiges et palmettes) : refusé, « laid ».
- Famille pierre, version 1 : les teintes et les appareils tranchaient trop entre eux.

## Refusé
- Lions, lunes, soleils, étoiles.
- Style « château de Poudlard », steampunk, médiéval sombre générique.
- Retour à des plugins Paper.

## À valider (0.3.0)
1. Pierre, version 4 : entre la 0.1.0 et la 0.2.0. Teintes inchangées.
2. Nouvelles pierres : unie, grand appareil, pavés ronds, roche brute, en neuf teintes.
3. Boiserie en bloc plein.
4. Papiers à feuillages : bleu à rinceaux, rouge fleuri, noir à arabesques.
5. Fenêtres reliées entre elles, avec un cadre seulement sur le pourtour.
6. Ardoise droite et en écaille, trois teintes. Brique rouge, simple et à losanges, trois teintes.
7. Marbre rouge du Languedoc, marbre pourpre veiné d'ocre, dallage en damier, dallage à cabochons, menuiserie bleue.

## Choix techniques de Claude
- La teinte des pierres, briques et ardoises est posée par le jeu sur un seul dessin. Une teinte de plus ne coûte presque rien.
- Les colonnes, corniches, plinthes et balustrades de pierre sont toujours en pierre unie, quel que soit l'appareil du mur.
- La planche de textures du jeu passe de 8192 x 4096 à 4096 x 4096 pixels.

## État réel
- Compilé par GitHub, version 0.3.0.
- Vérifié par un test automatique : chaque état se pose, a un volume, tourne et survit à une relecture.
- Photographié dans le vrai jeu avec Continuity, sans shaders ni John Smith Legacy.
- Installé et essayé par toi avec John Smith Legacy et tes shaders : versions 0.1.0 et 0.2.0.
- Pas encore vérifié : Axiom, WorldEdit, Voxy au loin, serveur dédié.
- Aucun identifiant publié : tout peut encore changer. Ne pas utiliser dans le vrai monde.
