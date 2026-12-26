package fr.ateliers1896.compas;

/**
 * Une voute decrite par une fonction : pour chaque pixel du plan, la hauteur du dessous et la matiere.
 * Aucune dependance au jeu. Une forme publiee ne change plus de nom.
 */
public final class Dessin {
	public static final int CHAMP = 0, NERVURE = 1, ACCENT = 2, FILET = 3, VERRE = 4, PLOMB = 5, FLAMME = 6;

	/** Ou l'on clique pour construire. */
	public enum Famille {
		PLAFOND("le dessous d'un plafond ou d'un linteau"), OUVERTURE("le dessous du linteau d'une ouverture"), MUR("la face d'un mur"), ESCALIER("un escalier"), LUMIERE("le dessous d'un plafond");

		public final String cible;

		Famille(String cible) {
			this.cible = cible;
		}
	}

	public enum Forme {
		CINTRE("cintre", "Arc en plein cintre", Famille.PLAFOND, 0), BRISE("brise", "Arc brisé", Famille.PLAFOND, 0), SURBAISSE("surbaisse", "Arc surbaissé", Famille.PLAFOND, 0), FESTONS("festons", "Arc brisé à festons", Famille.PLAFOND, 0),
		CAISSONS("caissons", "Berceau à caissons", Famille.PLAFOND, 0), ARETES("aretes", "Voûte d'arêtes", Famille.PLAFOND, 1), EVENTAIL("eventail", "Voûte en éventail", Famille.PLAFOND, 1), COUPOLE("coupole", "Coupole", Famille.PLAFOND, 1),
		PLATS("plats", "Plafond à caissons rectangulaires", Famille.PLAFOND, 0), OCTOGONES("octogones", "Plafond à octogones", Famille.PLAFOND, 0), PENDENTIFS("pendentifs", "Arc de charpente à pendentifs", Famille.PLAFOND, 2), CHARPENTE("charpente", "Charpente à arcs", Famille.PLAFOND, 2),
		VERRIERE_PORTE("verriere_porte", "Grande verrière avec porte", Famille.OUVERTURE, 2), VERRIERE("verriere", "Grande verrière", Famille.OUVERTURE, 2), LANCETTES("lancettes", "Vitrail à lancettes", Famille.OUVERTURE, 2), CLOISON("cloison", "Cloison vitrée avec porte", Famille.OUVERTURE, 2), PORTAIL("portail", "Porte encadrée", Famille.OUVERTURE, 2),
		PANNEAUX("panneaux", "Mur à grands panneaux", Famille.MUR, 2), ARCATURE("arcature", "Mur à arcades", Famille.MUR, 2), BOISERIE("boiserie", "Haute boiserie", Famille.MUR, 2), APPLIQUE("applique", "Lanterne murale", Famille.MUR, 2),
		RAMPE("rampe", "Rampe à balustres", Famille.ESCALIER, 2), RAMPE_PLEINE("rampe_pleine", "Rampe à panneaux", Famille.ESCALIER, 2), RAMPE_LAMBRIS("rampe_lambris", "Lambris d'escalier", Famille.ESCALIER, 2),
		LANTERNE("lanterne", "Lanterne suspendue", Famille.LUMIERE, 2), LUSTRE_ROUE("lustre_roue", "Lustre en couronne", Famille.LUMIERE, 2), LUSTRE_BRAS("lustre_bras", "Grand lustre à bras", Famille.LUMIERE, 2);

		public final String id;
		public final String nom;
		public final Famille famille;
		/** Vrai si la voute se courbe dans les deux sens. */
		public final boolean surface;
		/** Vrai si la forme est ajouree : decrite point par point dans {@link Sculpture}. */
		public final boolean volume;

		Forme(String id, String nom, Famille famille, int genre) {
			this.id = id;
			this.nom = nom;
			this.famille = famille;
			surface = genre == 1;
			volume = genre == 2;
		}

		public static Forme lire(String id) {
			for (Forme f : values()) if (f.id.equals(id)) return f;
			return CINTRE;
		}
	}

	public final Forme forme;
	/** Emprise en blocs. */
	public final int lx, lz;
	/** Part de la hauteur naturelle, en pour cent. */
	public final int hauteur;
	/** Seconde version d'une meme forme : rampe sur les marches (0) ou contre leur cote (1). */
	public final int variante;
	final boolean surX;
	final double sx, sz, montee;
	private final int total;
	/** Hauteur en blocs. */
	public final int rangs;
	final int bas;

	public Dessin(Forme forme, int lx, int lz, int hauteur) {
		this(forme, lx, 0, lz, hauteur, 0);
	}

	/** ly : hauteur imposee en blocs, ou 0 pour la hauteur naturelle. */
	public Dessin(Forme forme, int lx, int ly, int lz, int hauteur, int variante) {
		this.variante = variante;
		this.forme = forme;
		this.lx = lx;
		this.lz = lz;
		this.hauteur = hauteur;
		surX = lz == 1 || lx != 1 && lx <= lz;
		double k = hauteur / 100.0;
		if (!forme.surface) {
			sx = (surX ? lx : lz) * 16;
			sz = (surX ? lz : lx) * 16;
		} else {
			double cible = forme == Forme.EVENTAIL ? 6.5 : Math.max(Math.min(lx, lz), 3);
			int nx = forme == Forme.COUPOLE ? 1 : Math.max(1, (int) Math.round(lx / cible)), nz = forme == Forme.COUPOLE ? 1 : Math.max(1, (int) Math.round(lz / cible));
			sx = lx * 16.0 / nx;
			sz = lz * 16.0 / nz;
		}
		double petit = Math.min(sx, sz);
		montee = switch (forme) {
			case CINTRE, CAISSONS -> sx / 2 * k;
			case BRISE, FESTONS -> sx * 0.866 * k;
			case SURBAISSE -> Math.max(4, sx * 0.2 * k);
			case ARETES -> petit / 2 * k;
			case EVENTAIL -> petit / 2 * 0.92 * k;
			case COUPOLE -> petit / 2 * k;
			case PENDENTIFS -> Math.max(8, sx * 0.2 * k);
			case CHARPENTE -> sx / 2 * k;
			default -> 0;
		};
		double plus = switch (forme) {
			case CAISSONS -> 3;
			case EVENTAIL -> 6;
			case COUPOLE -> petit / 2 * 0.2 * k;
			case PLATS, OCTOGONES -> 14;
			case PENDENTIFS -> 16;
			case CHARPENTE -> 12;
			default -> 0;
		};
		total = (int) Math.ceil(montee + plus);
		rangs = ly > 0 ? ly : Math.max(1, (total + 15) / 16);
		bas = rangs * 16 - total;
	}

	private volatile java.util.List<fr.ateliers1896.forme.Geo.Face>[] faces;

	/** Vrai pour les arcs, voutes et plafonds, dessines en vraies courbes. Les anciennes formes ajourees restent au pixel. */
	public boolean courbe() {
		return forme.famille == Famille.PLAFOND && !forme.volume;
	}

	/** Faces du bloc (i, j, k), calculees une fois pour tout l'ouvrage. */
	java.util.List<fr.ateliers1896.forme.Geo.Face> faces(int i, int j, int k) {
		if (faces == null) faces = CACHE.computeIfAbsent(forme.id + lx + "x" + lz + "x" + rangs + "h" + hauteur, q -> Voutes.faire(this));
		return i < 0 || j < 0 || k < 0 || i >= lx || j >= rangs || k >= lz ? java.util.List.of() : faces[i + lx * (j + rangs * k)];
	}

	private static final java.util.Map<String, java.util.List<fr.ateliers1896.forme.Geo.Face>[]> CACHE = new java.util.concurrent.ConcurrentHashMap<>();

	/** Hauteur du dessous en pixels depuis le bas du premier rang, fois quatre, plus la matiere. */
	public int lire(int x, int z) {
		double[] r = new double[2];
		double a = (surX || forme.surface ? x : z) + 0.5, b = (surX || forme.surface ? z : x) + 0.5;
		switch (forme) {
			case CINTRE -> bande(r, montee * demiCercle(a / sx), b);
			case SURBAISSE -> bande(r, segment(a), b);
			case BRISE -> bande(r, brise(a), b);
			case FESTONS -> festons(r, a, b);
			case CAISSONS -> caissons(r, a, b);
			case ARETES -> aretes(r, a % sx, b % sz);
			case EVENTAIL -> eventail(r, a % sx, b % sz);
			case COUPOLE -> coupole(r, a, b);
			case PLATS -> plats(r, a, b);
			case OCTOGONES -> octogones(r, a, b);
			default -> r[0] = 0;
		}
		int h = Math.min(rangs * 16, bas + (int) Math.round(Math.max(0, r[0])));
		return h * 4 + (int) r[1];
	}

	/** Matiere d'un pixel d'une forme ajouree, -1 pour le vide. y part du bas du premier rang. */
	public int lire(int x, int y, int z) {
		boolean tourne = forme.famille == Famille.PLAFOND && !surX;
		return Sculpture.lire(this, (tourne ? z : x) + 0.5, y + 0.5, (tourne ? x : z) + 0.5);
	}

	private static double demiCercle(double t) {
		double u = 2 * t - 1;
		return Math.sqrt(Math.max(0, 1 - u * u));
	}

	/** Un arc simple : la nervure souligne les deux aretes. */
	private void bande(double[] r, double h, double b) {
		r[0] = h;
		r[1] = b < 2 || b > sz - 2 ? NERVURE : CHAMP;
	}

	double segment(double a) {
		double h = montee, rayon = (sx * sx / 4 + h * h) / (2 * h), u = a - sx / 2;
		return h - rayon + Math.sqrt(Math.max(0, rayon * rayon - u * u));
	}

	private double brise(double a) {
		double u = Math.min(a, sx - a), v = sx - u;
		return montee / 0.866 / sx * Math.sqrt(Math.max(0, sx * sx - v * v));
	}

	/** Remplage : une dentelle de lobes, plus mince que le mur, sous l'arc brise. */
	private void festons(double[] r, double a, double b) {
		double h = brise(a), mince = Math.min(sz, 16) * 0.2, c = Math.abs(b - sz / 2);
		bande(r, h, b);
		double pas = Math.min(sz, 16);
		if (sz > 16) c = Math.abs((b % 16) - 8) + (b < 16 || b > sz - 16 ? 0 : 99);
		if (c > mince || pas < 16) return;
		double q = Math.min(a, sx - a) / (sx / 2);
		int n = sx > 128 ? 4 : sx > 64 ? 3 : 2;
		double lobe = Math.abs(Math.sin(Math.PI * n * Math.pow(q, 0.8))), creux = sx * 0.10 + 5;
		r[0] = Math.max(0, h - 2 - creux * Math.pow(1 - lobe, 1.6));
		if (q > 0.97) r[0] = h - creux * 0.8;
		r[1] = NERVURE;
	}

	private void caissons(double[] r, double a, double b) {
		double rayon = sx / 2, x = a - rayon, k = montee / rayon;
		double angle = Math.atan2(Math.sqrt(Math.max(0, rayon * rayon - x * x)), -x) / Math.PI;
		int n = Math.max(3, (int) Math.round(Math.PI * rayon / 30)), m = Math.max(1, (int) Math.round(sz / 30));
		double e1 = bord(angle * n) * Math.PI * rayon / n, pas = sz / m, e2 = bord(b / pas) * pas, e = Math.min(e1, e2);
		double creux = e < 2.4 ? 0 : e < 3.4 ? 1 : e < 5 ? 2 : 3;
		r[0] = k * Math.sqrt(Math.max(0, (rayon + creux) * (rayon + creux) - x * x));
		r[1] = e < 2.4 ? NERVURE : e < 3.4 ? FILET : e < 5 ? NERVURE : CHAMP;
	}

	/** Distance au nombre entier le plus proche. */
	static double bord(double v) {
		return Math.abs(v - Math.rint(v));
	}

	private void aretes(double[] r, double u, double v) {
		double cu = demiCercle(u / sx), cv = demiCercle(v / sz), a = Math.min(u, sx - u), b = Math.min(v, sz - v);
		r[0] = montee * Math.max(cu, cv);
		double diagonale = Math.abs(a / sx - b / sz) * Math.min(sx, sz), centre = Math.hypot(a - sx / 2, b - sz / 2);
		if (a < 2.5 || b < 2.5) {
			r[0] -= 1;
			r[1] = NERVURE;
		} else if (diagonale < 2.4) {
			r[0] -= 2.5;
			r[1] = NERVURE;
		} else if (diagonale < 3.6) {
			r[0] -= 1;
			r[1] = FILET;
		}
		if (centre < 7) {
			r[0] = montee - (centre < 3 ? 6 : centre < 5 ? 4.5 : 3);
			r[1] = centre < 5 ? FILET : NERVURE;
		}
	}

	/** Cornets nervures nes de chaque angle ; ceux du milieu de la salle pendent dans le vide. */
	private void eventail(double[] r, double u, double v) {
		double a = Math.min(u, sx - u), b = Math.min(v, sz - v), ra = a / (sx / 2), rb = b / (sz / 2), d = Math.hypot(ra, rb), px = Math.min(sx, sz) / 2, pied = Math.hypot(a, b), centre = Math.hypot(a - sx / 2, b - sz / 2);
		if (d < 1) {
			r[0] = 6 + montee * Math.sqrt(1 - (1 - d) * (1 - d));
			double secteur = Math.atan2(rb, ra) / (Math.PI / 2) * 8;
			int numero = (int) secteur;
			double cote = bord(secteur) / 8 * Math.PI / 2 * d * px, anneau = Math.abs(d - 0.88) * px;
			if (d > 1 - 2.6 / px) {
				r[0] -= 2;
				r[1] = NERVURE;
			} else if (anneau < 1.1 || Math.abs(d - 0.45) * px < 0.8) {
				r[0] -= 1;
				r[1] = FILET;
			} else if (cote < 1.1) {
				r[0] -= 1;
				r[1] = NERVURE;
			} else if (numero % 2 == 1 && d > 0.45 && d < 0.88) r[1] = ACCENT;
		} else {
			r[0] = 6 + montee;
			double e = (d - 1) * px;
			if (e > 3 && e < 4.4) {
				r[0] -= 1;
				r[1] = NERVURE;
			}
			if (centre < 10) {
				r[0] = 6 + montee - (centre < 3 ? 7 : centre < 6 ? 5 : centre < 8 ? 3 : 1.5);
				r[1] = centre < 6 ? ACCENT : FILET;
			}
		}
		if (pied < 6.5) {
			r[0] = pied < 2.5 ? 0 : pied < 4.5 ? 2 : 5;
			r[1] = pied < 4.5 ? FILET : NERVURE;
		}
	}

	private void coupole(double[] r, double u, double v) {
		double p = 2 * u / sx - 1, q = 2 * v / sz - 1, d = Math.hypot(p, q), px = Math.min(sx, sz) / 2, angle = Math.atan2(q, p) / (2 * Math.PI) + 0.5;
		double pendentif = montee * 0.45, calotte = montee * 0.75;
		if (d > 1) {
			r[0] = pendentif * Math.sqrt(Math.max(0, 2 - d * d));
			double bordure = Math.min(Math.min(u, sx - u), Math.min(v, sz - v));
			r[1] = bordure < 2.5 || (d - 1) * px < 1.5 ? NERVURE : CHAMP;
			return;
		}
		double c = 0.92;
		if (d > c) {
			double e = (d - c) / (1 - c);
			r[0] = pendentif - (e > 0.6 ? 3 : e > 0.3 ? 2 : 1);
			r[1] = e > 0.6 ? NERVURE : e > 0.3 ? FILET : NERVURE;
			return;
		}
		double t = d / c;
		int n = 24;
		double secteur = angle * n, cote = bord(secteur) / n * 2 * Math.PI * d * px;
		r[0] = pendentif + calotte * Math.sqrt(1 - t * t);
		if (t > 0.965) {
			r[1] = NERVURE;
		} else if (t < 0.10) {
			r[0] -= t < 0.05 ? 7 : 4;
			r[1] = t < 0.05 ? FILET : NERVURE;
		} else if (Math.abs(t - 0.13) * px < 1.2 || Math.abs(t - 0.62) * px < 1.3) {
			r[0] -= 1.5;
			r[1] = FILET;
		} else if (cote < 1.2) {
			r[0] -= 1;
			r[1] = NERVURE;
		} else if ((int) secteur % 2 == 1 && t > 0.13 && t < 0.62) r[1] = ACCENT;
	}

	/** Gradins d'un caisson plat : e est la distance a la poutre. */
	private static void gradins(double[] r, double e, double fond, int matiere) {
		r[0] = e < 3 ? 0 : e < 4 ? 2 : e < 6.5 ? 4 : e < 7.5 ? 6 : e < 9 ? 8 : fond;
		r[1] = e < 3 ? NERVURE : e < 4 ? FILET : e < 6.5 ? NERVURE : e < 7.5 ? FILET : e < 9 ? NERVURE : matiere;
	}

	private void plats(double[] r, double a, double b) {
		double pa = sx / Math.max(1, Math.round(sx / 32)), pb = sz / Math.max(1, Math.round(sz / 48));
		double ea = bord(a / pa) * pa, eb = bord(b / pb) * pb, e = Math.min(ea, eb);
		gradins(r, e, 13, CHAMP);
		if (e > 11 && e < 12) {
			r[0] = 12;
			r[1] = FILET;
		} else if (e >= 12) r[1] = ACCENT;
	}

	/** Octogones, et losanges dans les angles : l'entrelacs classique, sans motif d'etoile. */
	private void octogones(double[] r, double a, double b) {
		double pa = sx / Math.max(1, Math.round(sx / 44)), pb = sz / Math.max(1, Math.round(sz / 44)), p = Math.min(pa, pb);
		double u = (0.5 - bord(a / pa)) * p, v = (0.5 - bord(b / pb)) * p, q = Math.max(Math.max(u, v), (u + v) / 1.4142), e = p / 2 - q;
		if (e >= 0) {
			gradins(r, e * 1.15, 13, ACCENT);
			if (q < 7) {
				r[0] = q < 2.5 ? 7 : q < 4.5 ? 9 : 11;
				r[1] = q < 2.5 || q > 4.5 ? FILET : NERVURE;
			}
		} else {
			e = -e * 1.4;
			r[0] = e < 2 ? 0 : e < 3 ? 2 : e < 5 ? 4 : 8;
			r[1] = e < 2 ? NERVURE : e < 3 ? FILET : e < 5 ? NERVURE : CHAMP;
		}
	}
}
