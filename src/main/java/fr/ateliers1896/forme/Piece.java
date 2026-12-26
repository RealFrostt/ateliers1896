package fr.ateliers1896.forme;

/** Les pieces posables. Une piece publiee ne change plus d'identifiant. */
public enum Piece {
	PANNEAU("panneau", "Panneau de mur", Genre.MUR), GOTHIQUE("mur_gothique", "Mur à ogives", Genre.MUR), PLINTHE("mur_plinthe", "Mur à plinthe", Genre.MUR), CIMAISE("mur_cimaise", "Mur à cimaise", Genre.MUR), CORNICHE("mur_corniche", "Mur à corniche", Genre.MUR), PILASTRE("mur_pilastre", "Mur à pilastre", Genre.MUR), DEMI_LUNE("mur_demi_lune", "Mur à demi-lune", Genre.MUR),
	ARC_PIERRE("arc_de_pierre", "Arc brisé mouluré", Genre.ARC), PIEDROIT("piedroit", "Piédroit mouluré", Genre.LIBRE), ARC_VITRE("arc_vitre", "Fenêtre cintrée", Genre.ARC), VITRAGE("vitrage", "Vitrage à petits plombs", Genre.LIBRE),
	COLONNE("colonne_en_faisceau", "Colonne en faisceau", Genre.LIBRE), CHAPITEAU_SUSPENDU("chapiteau_suspendu", "Chapiteau suspendu", Genre.LIBRE),
	DENTELLE("dentelle", "Dentelle gothique", Genre.ARC), CLAUSTRA("claustra", "Claustra à colonnettes", Genre.LIBRE), ACCOLADE("accolade", "Accolade à fleuron", Genre.ARC), FRISE_CERCLES("frise_a_cercles", "Frise ajourée à cercles", Genre.LIBRE), CRETE("crete", "Crête gothique", Genre.LIBRE), EPIS("epis", "Lisse à épis", Genre.LIBRE),
	POUTRE("poutre", "Poutre", Genre.LIBRE), POTEAU("poteau", "Poteau de bois", Genre.LIBRE), COLLIER("collier", "Collier de poteau", Genre.LIBRE), CULOT("culot", "Culot sculpté", Genre.LIBRE), ECHARPE("echarpe", "Écharpe en biais", Genre.LIBRE), ARC_CHARPENTE("arc_de_charpente", "Arc de charpente", Genre.ARC), PLANCHER("lattis", "Lattis de plafond", Genre.LIBRE),
	RAMPE("rampe", "Rampe à balustres", Genre.RAMPE), BALUSTRADE("balustrade_a_arcades", "Balustrade à arcades", Genre.RAMPE),
	CADRE("cadre_mural", "Cadre mural", Genre.MURAL), MIROIR("miroir_ovale", "Miroir ovale", Genre.MURAL),
	SOL_HEXAGONES("sol_hexagones", "Sol à hexagones", Genre.SOL), SOL_LOSANGES("sol_losanges", "Sol à losanges", Genre.SOL), SOL_OPUS("sol_opus", "Sol à grandes dalles", Genre.SOL), SOL_ECAILLES("sol_ecailles", "Sol à écailles", Genre.SOL), SOL_CHEVRONS("sol_chevrons", "Sol à chevrons", Genre.SOL), SOL_VERSAILLES("sol_versailles", "Parquet à caissons", Genre.SOL),
	FRISE_ENTRELACS("frise_entrelacs", "Frise de sol, entrelacs", Genre.FRISE), FRISE_LOSANGES("frise_losanges", "Frise de sol, losanges", Genre.FRISE), FRISE_TRESSE("frise_tresse", "Frise de sol, tresse", Genre.FRISE), FRISE_GRECQUE("frise_grecque", "Frise de sol, grecque", Genre.FRISE), FRISE_FILETS("frise_filets", "Frise de sol, filets", Genre.FRISE), MEDAILLON("medaillon", "Médaillon de sol", Genre.FRISE);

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
		FRISE;

		public boolean plein() {
			return this == MUR || this == SOL || this == FRISE;
		}
	}

	public final String id;
	public final String nom;
	public final Genre genre;

	Piece(String id, String nom, Genre genre) {
		this.id = id;
		this.nom = nom;
		this.genre = genre;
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
