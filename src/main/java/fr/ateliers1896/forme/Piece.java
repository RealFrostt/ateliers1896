package fr.ateliers1896.forme;

/** Les pieces posables. Une piece publiee ne change plus d'identifiant. */
public enum Piece {
	PANNEAU("panneau_mural", "Panneau à moulure", Genre.MUR), INCRUSTE("mur_incruste", "Panneau incrusté", Genre.MUR), GOTHIQUE("mur_gothique", "Mur gothique", Genre.MUR), PLINTHE("mur_plinthe", "Bas de mur", Genre.MUR), CIMAISE("mur_cimaise", "Bandeau", Genre.MUR), CORNICHE("mur_corniche", "Corniche à denticules", Genre.MUR), PILASTRE("mur_pilastre", "Pilastre cannelé", Genre.MUR), DEMI_LUNE("mur_demi_lune", "Demi-lune incrustée", Genre.MUR),
	/** Les anciens blocs, en version a peindre ou inclinee. */
	LAMBRIS("mur_moulure", "Panneau mouluré", Genre.MUR), ENCADRE("mur_encadre", "Panneau encadré", Genre.MUR),
	COLONNE("colonne_en_faisceau", "Colonne en faisceau", Genre.LIBRE), CHAPITEAU("chapiteau_seul", "Chapiteau", Genre.LIBRE), CHAPITEAU_SUSPENDU("chapiteau_suspendu", "Chapiteau suspendu", Genre.LIBRE), CULOT("culot", "Culot sculpté", Genre.LIBRE),
	DENTELLE("dentelle", "Arche à dentelle", Genre.ARC), ACCOLADE("accolade", "Arche en accolade", Genre.ARC), CLAUSTRA("claustra", "Claire-voie gothique", Genre.LIBRE), FRISE_CERCLES("frise_a_cercles", "Frise ajourée à cercles", Genre.LIBRE), CRETE("crete", "Crête gothique", Genre.LIBRE), EPIS("epis", "Pics sur lisse", Genre.LIBRE),
	ARC_PIERRE("arc_de_pierre", "Arc brisé mouluré", Genre.ARC), PIEDROIT("piedroit", "Piédroit mouluré", Genre.LIBRE), ARC_VITRE("arc_vitre", "Fenêtre cintrée", Genre.ARC), VITRAGE("vitrage", "Vitrage à petits plombs", Genre.LIBRE),
	RAMPE("rampe", "Rampe à balustres", Genre.RAMPE), BALUSTRADE("balustrade_a_arcades", "Balustrade à arcades", Genre.RAMPE),
	POUTRE("poutre", "Poutre", Genre.LIBRE), POTEAU("poteau", "Poteau de bois", Genre.LIBRE), COLLIER("collier", "Collier de poteau", Genre.LIBRE), ECHARPE("echarpe", "Écharpe en biais", Genre.LIBRE), ARC_CHARPENTE("arc_de_charpente", "Arc de charpente", Genre.ARC), PLANCHER("lattis", "Lattis de plafond", Genre.SOL),
	CADRE("cadre_mural", "Cadre mural", Genre.MURAL), MIROIR("miroir_ovale", "Miroir ovale", Genre.MURAL),
	SOL_LOSANGES("sol_losanges", "Dallage à pans coupés", Genre.SOL), SOL_CABOCHONS("sol_cabochons", "Dallage à cabochons", Genre.SOL), PLAFOND_CAISSONS("plafond_caissons", "Plafond à caissons", Genre.SOL), SOL_OPUS("sol_opus", "Grandes dalles", Genre.SOL), SOL_HEXAGONES("sol_hexagones", "Dallage à hexagones", Genre.SOL), SOL_CHEVRONS("sol_chevrons", "Parquet à chevrons", Genre.SOL), SOL_VERSAILLES("sol_versailles", "Parquet à caissons", Genre.SOL),
	FRISE_ENTRELACS("frise_entrelacs", "Frise de sol, entrelacs", Genre.FRISE), FRISE_LOSANGES("frise_losanges", "Frise de sol, losanges", Genre.FRISE), FRISE_GRECQUE("frise_grecque", "Frise de sol, grecque", Genre.FRISE), FRISE_FILETS("frise_filets", "Bordure de sol à filets", Genre.FRISE), MEDAILLON("medaillon", "Médaillon de sol", Genre.FRISE),
	/** Plafonds. */
	PLAFOND_GRANDS("plafond_grands_caissons", "Plafond à grands caissons", Genre.SOL), PLAFOND_PETITS("plafond_petits_caissons", "Plafond à petits caissons", Genre.SOL), PLAFOND_SOLIVES("plafond_solives", "Plafond à poutres et solives", Genre.SOL), PLAFOND_VOLIGES("plafond_voliges", "Plafond de planches à couvre-joints", Genre.SOL), PLAFOND_LOSANGES("plafond_losanges", "Plafond à losanges", Genre.SOL), PLAFOND_PLATRE("plafond_platre", "Plafond de plâtre mouluré", Genre.SOL),
	/** Colonnes logees dans un bloc du mur : le sol reste libre. */
	COLONNE_MURALE("colonne_murale", "Colonne dans le mur", Genre.MUR), COLONNE_MURALE_CARREE("colonne_murale_carree", "Colonne cannelée dans le mur", Genre.MUR), COLONNE_CARREE("colonne_cannelee", "Colonne cannelée", Genre.LIBRE),
	/** Encadrement de fenetre ou de porte. */
	ENCADREMENT_PIED("encadrement_pied", "Encadrement, pied", Genre.MUR), ENCADREMENT_MONTANT("encadrement_montant", "Encadrement, montant", Genre.MUR), ENCADREMENT_ANGLE("encadrement_angle", "Encadrement, angle", Genre.MUR), ENCADREMENT_LINTEAU("encadrement_linteau", "Encadrement, linteau", Genre.MUR), ENCADREMENT_CLE("encadrement_cle", "Encadrement, clé", Genre.MUR), ENCADREMENT_APPUI("encadrement_appui", "Encadrement, appui", Genre.MUR),
	VITRAIL_CHAMP("vitrail_champ", "Vitrail, champ de losanges", Genre.LIBRE), VITRAIL_LANCETTE("vitrail_lancette", "Vitrail, lancette", Genre.LIBRE), VITRAIL_ROSACE("vitrail_rosace", "Vitrail, rosace", Genre.LIBRE),
	RIDEAU("rideau", "Rideau", Genre.MURAL), RIDEAU_RETENU("rideau_retenu", "Rideau retenu", Genre.MURAL), LAMBREQUIN("lambrequin", "Lambrequin", Genre.MURAL),
	TAPIS("tapis", "Tapis", Genre.LIBRE), TAPIS_MOTIF("tapis_motif", "Motif de tapis", Genre.LIBRE),
	BIBLIOTHEQUE("bibliotheque", "Bibliothèque, livres", Genre.MUR), BIBLIOTHEQUE_OBJET("bibliotheque_objet", "Bibliothèque, objet", Genre.MUR), PLACARD("placard", "Placard bas", Genre.MUR),
	CHEMINEE_PIED("cheminee_pied", "Cheminée, pied", Genre.MUR), CHEMINEE_JAMBAGE("cheminee_jambage", "Cheminée, jambage", Genre.MUR), CHEMINEE_TETE("cheminee_tete", "Cheminée, tête de jambage", Genre.MUR), CHEMINEE_LINTEAU("cheminee_linteau", "Cheminée, linteau", Genre.MUR), CHEMINEE_CLE("cheminee_cle", "Cheminée, clé", Genre.MUR), CHEMINEE_TABLETTE("cheminee_tablette", "Cheminée, tablette", Genre.LIBRE), FOYER("foyer", "Cheminée, fond de foyer", Genre.MUR), TRUMEAU("trumeau", "Trumeau à miroir", Genre.MUR),
	NICHE("niche", "Niche", Genre.MUR), SOCLE("socle", "Socle", Genre.MUR),
	RIVE_GALERIE("rive_galerie", "Bord de galerie", Genre.MUR), CONSOLE_GALERIE("console_galerie", "Console de galerie", Genre.MURAL),
	/** Kit d'arches : chaque piece se pose seule, largeur et hauteur libres. */
	ARCHE_MONTANT("arche_montant", "Arche, montant", Genre.KIT, 1, 1), ARCHE_ANGLE("arche_angle", "Arche, angle 1×1", Genre.KIT, 1, 1), ARCHE_ANGLE_HAUT("arche_angle_haut", "Arche, angle 1×2", Genre.KIT, 1, 2), ARCHE_ANGLE_LARGE("arche_angle_large", "Arche, angle 2×1", Genre.KIT, 2, 1), ARCHE_ANGLE_GRAND("arche_angle_grand", "Arche, angle 2×2", Genre.KIT, 2, 2), ARCHE_ANGLE_TRES_LARGE("arche_angle_tres_large", "Arche, angle 3×2", Genre.KIT, 3, 2),
	ARCHE_OGIVE("arche_ogive", "Arche, ogive 2×2", Genre.KIT, 2, 2), ARCHE_LOBES("arche_lobes", "Arche, lobes 2×2", Genre.KIT, 2, 2), ARCHE_CONTRE_COURBE("arche_contre_courbe", "Arche, contre-courbe", Genre.KIT, 1, 1), ARCHE_LINTEAU("arche_linteau", "Arche, linteau", Genre.KIT, 1, 1), ARCHE_CLE("arche_cle", "Arche, linteau à clé", Genre.KIT, 1, 1), ARCHE_POINTE("arche_pointe", "Arche, pointe 2×2", Genre.KIT, 2, 2), ARCHE_PLEIN("arche_plein", "Arche, plein", Genre.KIT, 1, 1),
	ARCHE_RETOMBEE("arche_retombee", "Arche, retombée double", Genre.KIT, 2, 1), ARCHE_OEIL("arche_oeil", "Arche, œil rond 2×2", Genre.KIT, 2, 2), ARCHE_AJOURE("arche_ajoure", "Arche, frise ajourée", Genre.KIT, 1, 1), ARCHE_RAMPANT("arche_rampant", "Arche, rampant", Genre.KIT, 1, 2), ARCHE_PENDENTIF("arche_pendentif", "Arche, pendentif", Genre.KIT, 1, 1), ARCHE_CONSOLE("arche_console", "Arche, console", Genre.KIT, 1, 1), ARCHE_TABLETTE("arche_tablette", "Arche, tablette", Genre.KIT, 1, 1),
	/** Troncons des grandes arches : chacun continue la ou le precedent s'arrete. */
	TRONCON_MONTANT("troncon_montant", "Grande arche, montant", Genre.KIT, 1, 1), TRONCON_DEPART("troncon_depart", "Grande arche, départ", Genre.KIT, 1, 2), TRONCON_RAIDE("troncon_raide", "Grande arche, raide", Genre.KIT, 1, 2), TRONCON_COUDE_HAUT("troncon_coude_haut", "Grande arche, coude haut", Genre.KIT, 2, 3), TRONCON_DIAGONALE("troncon_diagonale", "Grande arche, diagonale", Genre.KIT, 1, 1), TRONCON_COUDE_BAS("troncon_coude_bas", "Grande arche, coude bas", Genre.KIT, 3, 2), TRONCON_DOUCE("troncon_douce", "Grande arche, pente douce", Genre.KIT, 2, 1), TRONCON_ARRIVEE("troncon_arrivee", "Grande arche, arrivée", Genre.KIT, 2, 1), TRONCON_LINTEAU("troncon_linteau", "Grande arche, linteau", Genre.KIT, 1, 1),
	/** Toiles : une image par face, composee par le jeu avec les blocs choisis. Toujours en dernier dans cette liste, voir Toiles. */
	SOL_HONGRIE("sol_hongrie", "Point de Hongrie à bordure", Genre.SOL), FENETRE_GOTHIQUE("fenetre_gothique", "Fenêtre gothique", Genre.LIBRE), CORNICHE_LEGERE("corniche_legere", "Corniche légère à denticules", Genre.LIBRE), CADRE_PERLES("cadre_perles", "Cadre vide à perles", Genre.MURAL), ARCHE_CINTRE("arche_cintre", "Arche en plein cintre", Genre.ARC);

	public enum Genre {
		/** Bloc plein dont une face ou plus porte le relief. */
		MUR,
		/** Occupe la moitie d'une ouverture ; la geometrie depend de la largeur. */
		ARC,
		/** Bloc isole, oriente. */
		LIBRE, RAMPE,
		/** Mince, contre un mur. */
		MURAL,
		/** Bloc plein, motif cale sur le monde. */
		SOL,
		/** Bloc plein, motif qui suit les voisins. */
		FRISE,
		/** Piece d'un kit : occupe large x haut blocs, tournee d'un cote ou de l'autre. */
		KIT;

		public boolean plein() {
			return this == MUR || this == SOL || this == FRISE;
		}
	}

	public final String id;
	public final String nom;
	public final Genre genre;
	/** Blocs occupes par une piece de kit. */
	public final int large, haut;

	Piece(String id, String nom, Genre genre) {
		this(id, nom, genre, 1, 1);
	}

	Piece(String id, String nom, Genre genre, int large, int haut) {
		this.id = id;
		this.nom = nom;
		this.genre = genre;
		this.large = large;
		this.haut = haut;
	}

	/** Cotes decores a la pose. Un meuble n'a qu'une face avant. */
	public int cotes() {
		return switch (this) {
			case BIBLIOTHEQUE, BIBLIOTHEQUE_OBJET, PLACARD, TRUMEAU, NICHE -> 1;
			default -> 15;
		};
	}

	/** Nombre de couleurs, ou de tons de plomb ; l'equerre passe de l'une a l'autre. */
	public int variantes() {
		return switch (this) {
			case TAPIS, TAPIS_MOTIF, RIDEAU, RIDEAU_RETENU, LAMBREQUIN -> 4;
			case BIBLIOTHEQUE_OBJET -> 3;
			case VITRAIL_CHAMP, VITRAIL_LANCETTE, VITRAIL_ROSACE -> 2;
			default -> 1;
		};
	}

	/** Grande arche : le troncon suivant part de la fin de celui-ci. */
	public boolean troncon() {
		return id.startsWith("troncon_");
	}

	/** Existe en version inclinee, pour suivre un escalier. */
	public boolean inclinable() {
		return switch (this) {
			case PANNEAU, INCRUSTE, GOTHIQUE, PLINTHE, CIMAISE, CORNICHE, LAMBRIS, ENCADRE -> true;
			default -> false;
		};
	}

	/** Posee contre un mur, son axe est dans le plan du mur : on n'en voit que la moitie avant. */
	public boolean applique() {
		return switch (this) {
			case COLONNE, COLONNE_CARREE, CHAPITEAU, CHAPITEAU_SUSPENDU, CULOT, DENTELLE, ACCOLADE, CLAUSTRA, FRISE_CERCLES, CRETE, EPIS, POTEAU, COLLIER, ECHARPE, ARC_CHARPENTE -> true;
			default -> genre == Genre.KIT;
		};
	}

	/** Rangs occupes par un arc de largeur l. */
	public int rangs(int l) {
		return Math.max(1, (int) Math.ceil(switch (this) {
			case ARC_CHARPENTE -> 0.34 * l + 0.35;
			case DENTELLE -> 0.43 * l + 0.1;
			case ACCOLADE -> 0.53 * l + 0.45;
			case ARC_PIERRE -> 0.742 * l + 0.25;
			case ARC_VITRE -> 0.5 * l + 0.25;
			default -> 1;
		} - 1e-6));
	}
}
