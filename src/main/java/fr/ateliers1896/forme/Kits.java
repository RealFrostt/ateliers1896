package fr.ateliers1896.forme;

import static fr.ateliers1896.forme.Atelier.D;
import static fr.ateliers1896.forme.Atelier.F;
import static fr.ateliers1896.forme.Atelier.P;
import static fr.ateliers1896.forme.Atelier.S;
import static fr.ateliers1896.forme.Geo.arc;
import static fr.ateliers1896.forme.Geo.bezier;
import static fr.ateliers1896.forme.Geo.ligne;
import static fr.ateliers1896.forme.Geo.px;
import static fr.ateliers1896.forme.Geo.v;

import java.util.ArrayList;
import java.util.List;

/** Les kits : encadrements, vitraux, rideaux, tapis, meubles, plafonds et arches. Aucune dependance au jeu. */
final class Kits {
	/** Demi-epaisseur des arches, jeu contre l'appui, hauteur du dessous d'un linteau. */
	private static final double E = 5 / 32.0, J = 0.19, CR = 0.64;

	private Kits() {
	}

	// ---- blocs de mur peints

	/** g, d, h, b : la meme piece continue de ce cote. rang : place depuis la gauche ; n : numero tire de la position. */
	static void face(Geo g, Piece piece, boolean ga, boolean dr, boolean ha, boolean ba, int rang, int n, int variante) {
		switch (piece) {
			case BIBLIOTHEQUE, BIBLIOTHEQUE_OBJET -> {
				double e = -5 / 16.0, l = 1.3 / 16, y0 = 1.4 / 16, y1 = ha ? 1 : 1 - 1.4 / 16, x0 = ga ? 0 : l, x1 = dr ? 1 : 1 - l;
				g.nuance = 0.40f;
				g.plan(0, 0, 1, 1, e, P);
				g.nuance = 0.68f;
				g.quad(v(0, y0, e), v(1, y0, e), v(1, y0, 0), v(0, y0, 0), P, v(0, 1, 0));
				if (!ga) g.quad(v(l, y0, e), v(l, y0, 0), v(l, 1, 0), v(l, 1, e), P, v(1, 0, 0));
				if (!dr) g.quad(v(1 - l, y0, e), v(1 - l, y0, 0), v(1 - l, 1, 0), v(1 - l, 1, e), P, v(-1, 0, 0));
				g.nuance = 0.40f;
				if (!ha) g.quad(v(0, y1, e), v(1, y1, e), v(1, y1, 0), v(0, y1, 0), P, v(0, -1, 0));
				g.nuance = 1;
				g.plan(0, 0, 1, y0, 0, P);
				if (!ga) g.plan(0, y0, l, 1, 0, P);
				if (!dr) g.plan(1 - l, y0, 1, 1, 0, P);
				if (!ha) g.plan(x0, y1, x1, 1, 0, P);
				Peintre.image(g, piece == Piece.BIBLIOTHEQUE ? "livres_" + n : "objet_" + variante, -1.6 / 16);
			}
			case TRUMEAU -> Peintre.poser(g, "trumeau_" + ((ga ? 1 : 0) + (dr ? 2 : 0) + (ha ? 4 : 0) + (ba ? 8 : 0)));
			case NICHE -> {
				// deux blocs de large vont ensemble, un bloc seul fait une niche etroite
				boolean double_ = rang % 2 == 1 || dr;
				String suite = !ha && !ba ? "0" : "" + (!ha ? 2 : !ba ? 0 : 1), nom = "niche" + (double_ ? 2 : 1) + "_" + (!ha && !ba ? 1 : 3);
				Peintre.poser(g, !double_ && !ha && !ba ? nom : nom + "_" + rang % 2 * (double_ ? 1 : 0) + "_" + suite);
			}
			case ENCADREMENT_PIED, ENCADREMENT_MONTANT, ENCADREMENT_ANGLE, ENCADREMENT_LINTEAU, ENCADREMENT_CLE, ENCADREMENT_APPUI, PLACARD, CHEMINEE_PIED, CHEMINEE_JAMBAGE, CHEMINEE_TETE, CHEMINEE_LINTEAU, CHEMINEE_CLE, FOYER, SOCLE, RIVE_GALERIE -> {
				// derriere les rectangles, un fond sombre cache les joints entre pixels
				if (piece != Piece.FOYER) {
					g.nuance = 0.68f;
					g.plan(0, 0, 1, 1, -0.02, P);
					g.nuance = 1;
				}
				Peintre.poser(g, piece.id);
				if (piece == Piece.RIVE_GALERIE) g.boite(0, 13 / 16.0, 0, 1, 1, 2 / 16.0, P);
				if (piece == Piece.ENCADREMENT_APPUI) g.boite(0, 13 / 16.0, 0, 1, 1, 2 / 16.0, P);
			}
			default -> g.plan(0, 0, 1, 1, 0, P);
		}
	}

	// ---- pieces minces

	/** a : g, d, h, b, au-dessus, au-dessous, applique, variante, rang en largeur, rang en hauteur. Faux si la piece n'est pas ici. */
	static boolean libre(Geo g, Piece piece, int[] a) {
		boolean ga = a[0] == 1, dr = a[1] == 1, ha = a[2] == 1, ba = a[3] == 1;
		switch (piece) {
			case VITRAIL_CHAMP, VITRAIL_LANCETTE, VITRAIL_ROSACE -> {
				String nom = "vitrail" + a[7] + "_";
				if (piece == Piece.VITRAIL_CHAMP) nom += "champ";
				else if (piece == Piece.VITRAIL_LANCETTE) nom += !ha && !ba ? "lancette1" : "lancette3_0_" + (!ha ? 2 : !ba ? 0 : 1);
				else {
					int x = a[8] % 2 == 1 ? 1 : dr ? 0 : -1, y = a[9] % 2 == 1 ? 1 : ha ? 0 : -1;
					nom += x < 0 || y < 0 ? "rosace1" : "rosace2_" + x + "_" + y;
				}
				Peintre.poser(g, nom, 0.505);
				Peintre.poser(retourner(g), nom.contains("rosace2") ? nom.substring(0, nom.length() - 3) + (nom.charAt(nom.length() - 3) == '0' ? 1 : 0) + nom.substring(nom.length() - 2) : nom, 0.505);
				double e = 1.6 / 16, z = 2.4 / 16;
				if (!ga) g.boite(0, 0, 0.5 - z, e, 1, 0.5 + z, P);
				if (!dr) g.boite(1 - e, 0, 0.5 - z, 1, 1, 0.5 + z, P);
				if (!ba) g.boite(0, 0, 0.5 - z, 1, e, 0.5 + z, P);
				if (!ha) g.boite(0, 1 - e, 0.5 - z, 1, 1, 0.5 + z, P);
			}
			case RIDEAU -> tissu(g, "rideau" + a[7] + (ba ? "_droit" : "_ourlet"), 2.6 / 16);
			case RIDEAU_RETENU -> tissu(g, "rideau" + a[7] + (a[5] > 1 ? "_droit" : "_retenu_0_" + a[5]), 2.8 / 16);
			case LAMBREQUIN -> {
				tissu(g, "rideau" + a[7] + "_lambrequin", 4 / 16.0);
				g.boite(0, 13.6 / 16, 0, 1, 1, 5 / 16.0, P);
				g.boite(0, 13 / 16.0, 0, 1, 13.6 / 16, 4.5 / 16, F);
			}
			case TAPIS, TAPIS_MOTIF -> tapis(g, piece, a);
			case CHEMINEE_TABLETTE -> {
				double[][] r = {{0, 1.6, 1.2}, {1.6, 2.4, 2.2}, {2.4, 4.4, 3}};
				for (double[] q : r) g.boite(ga ? 0 : -q[2] / 16, q[0] / 16, 0, dr ? 1 : 1 + q[2] / 16, q[1] / 16, 1 + q[2] / 16, P);
			}
			case CONSOLE_GALERIE -> {
				g.boite(0.22, 13.6 / 16, 0, 0.78, 1, 1, P);
				List<double[]> c = new ArrayList<>(bezier(8, 0.94, 13.6 / 16, 0.92, 0.55, 0.40, 0.62, 0.30, 0.14));
				for (int i = 0; i + 1 < c.size(); i++) {
					double[] p = c.get(i), q = c.get(i + 1);
					g.quad(v(0.3, q[1], q[0]), v(0.7, q[1], q[0]), v(0.7, p[1], p[0]), v(0.3, p[1], p[0]), P, v(0, -1, 1));
					for (int s = 0; s < 2; s++) g.quad(v(0.3 + 0.4 * s, q[1], 0), v(0.3 + 0.4 * s, q[1], q[0]), v(0.3 + 0.4 * s, p[1], p[0]), v(0.3 + 0.4 * s, p[1], 0), D, v(s == 0 ? -1 : 1, 0, 0));
				}
				g.boite(0.36, 0, 0, 0.64, 0.14, 0.34, F);
			}
			default -> {
				return false;
			}
		}
		return true;
	}

	/** Le meme bloc vu de l'autre cote. */
	private static Geo retourner(Geo g) {
		return g.at(1, 0, 1, 2, false, 1);
	}

	private static void tissu(Geo g, String nom, double z) {
		Peintre.image(g, nom, z);
		int m = Peintre.image(nom);
		g.quad(v(0, 0, z - 0.004), v(0, 1, z - 0.004), v(1, 1, z - 0.004), v(1, 0, z - 0.004), m, new double[][] {{0, 1}, {0, 0}, {1, 0}, {1, 1}}, v(0, 0, -1));
	}

	/** a : est, sud, ouest, nord, puis coins sud-est, sud-ouest, nord-ouest, nord-est, variante, rang en x, rang en z, suite en x, suite en z. */
	private static void tapis(Geo g, Piece piece, int[] a) {
		String c = "tapis" + a[8] + "_", nom = "champ";
		// ordre des bords : nord, est, sud, ouest
		boolean[] m = {a[3] == 0, a[0] == 0, a[1] == 0, a[2] == 0};
		int n = 0, r = 0;
		for (boolean b : m) n += b ? 1 : 0;
		if (piece == Piece.TAPIS_MOTIF) {
			int x = a[9] % 2 == 1 ? 1 : a[11] == 1 ? 0 : -1, z = a[10] % 2 == 1 ? 0 : a[12] == 1 ? 1 : -1;
			nom = x < 0 || z < 0 ? "motif1" : "motif2_" + x + "_" + z;
		} else if (n == 0) {
			// coins manquants : nord-ouest, nord-est, sud-est, sud-ouest
			int[] q = {a[6], a[7], a[4], a[5]};
			for (int i = 0; i < 4; i++) if (q[i] == 0) {
				nom = "rentrant";
				r = i;
			}
		} else if (n == 1) {
			nom = "bord";
			while (!m[r]) r++;
		} else if (n == 2 && m[0] == m[2]) {
			nom = "bande";
			r = m[0] ? 0 : 1;
		} else if (n == 2) {
			nom = "angle";
			while (!m[r] || !m[(r + 3) % 4]) r++;
		} else if (n == 3) {
			nom = "bout";
			while (m[(r + 1) % 4]) r++;
		} else nom = "seul";
		int i = Peintre.image(c + nom);
		double[][] uv = {{0, 0}, {1, 0}, {1, 1}, {0, 1}}, w = new double[4][];
		for (int k = 0; k < 4; k++) w[k] = uv[Math.floorMod(k - r, 4)];
		double h = 1 / 16.0;
		g.quad(v(0, h, 0), v(1, h, 0), v(1, h, 1), v(0, h, 1), i, w, v(0, 1, 0));
		double[][] t = {{0, 0}, {1, 0}, {1, 0.05}, {0, 0.05}};
		if (m[0]) g.quad(v(0, h, 0), v(1, h, 0), v(1, 0, 0), v(0, 0, 0), i, t, v(0, 0, -1));
		if (m[2]) g.quad(v(0, h, 1), v(1, h, 1), v(1, 0, 1), v(0, 0, 1), i, t, v(0, 0, 1));
		if (m[3]) g.quad(v(0, h, 0), v(0, h, 1), v(0, 0, 1), v(0, 0, 0), i, t, v(-1, 0, 0));
		if (m[1]) g.quad(v(1, h, 0), v(1, h, 1), v(1, 0, 1), v(1, 0, 0), i, t, v(1, 0, 0));
	}

	// ---- plafonds : u vers l'est, v vers le sud, relief vers le bas

	static int periode(Piece p) {
		return p == Piece.PLAFOND_LOSANGES ? 2 : p == Piece.PLAFOND_PETITS || p == Piece.PLAFOND_VOLIGES ? 1 : 3;
	}

	private static void poutre(Geo g, double u0, double v0, double u1, double v1, double l, double h, boolean rainure) {
		double[][] p = rainure ? px(-l, 0, -l, h - 1.2, -l + 1, h, -0.9, h, -0.9, h - 0.7, 0.9, h - 0.7, 0.9, h, l - 1, h, l, h - 1.2, l, 0) : px(-l, 0, -l, h - 0.8, -l + 0.8, h, l - 0.8, h, l, h - 0.8, l, 0);
		int[] m = Geo.uni(P, p.length);
		m[p.length - 1] = -1;
		if (rainure) m[3] = m[4] = m[5] = S;
		int n = Math.max(1, (int) Math.round(Math.hypot(u1 - u0, v1 - v0)));
		List<double[]> c = new ArrayList<>();
		for (int i = 0; i <= n; i++) c.add(new double[] {u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n});
		g.balayer(c, p, m, false, false, Geo.DROIT);
	}

	private static void bouton(Geo g, double u, double w, double h, double r) {
		double k = r / 16;
		if (h > 0) g.boite(u - k, w - k, 0, u + k, w + k, h / 16, P);
		double[][] q = {{0.8 * k, h}, {0.8 * k, h + 0.8}, {0.5 * k, h + 2}, {0, h + 3}};
		for (int e = 0; e < 3; e++) for (int i = 0; i < 8; i++) {
			double a = i * Math.PI / 4 + Math.PI / 8, b = a + Math.PI / 4;
			g.quad(v(u + q[e][0] * Math.cos(a), w + q[e][0] * Math.sin(a), q[e][1] / 16), v(u + q[e][0] * Math.cos(b), w + q[e][0] * Math.sin(b), q[e][1] / 16), v(u + q[e + 1][0] * Math.cos(b), w + q[e + 1][0] * Math.sin(b), q[e + 1][1] / 16), v(u + q[e + 1][0] * Math.cos(a), w + q[e + 1][0] * Math.sin(a), q[e + 1][1] / 16), e == 0 ? F : P, v(Math.cos(a + Math.PI / 8), Math.sin(a + Math.PI / 8), 0.6));
		}
	}

	static void plafond(Geo g, Piece piece, int n) {
		if (piece != Piece.PLAFOND_PETITS && piece != Piece.PLAFOND_VOLIGES && piece != Piece.PLAFOND_PLATRE) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) g.plan(i, j, i + 1, j + 1, 0, D);
		switch (piece) {
			case PLAFOND_GRANDS -> {
				for (int i = 0; i < 4; i += 3) {
					poutre(g, i, 0, i, 3, 3, 4.4, true);
					poutre(g, 0, i, 3, i, 3, 4.3, true);
					for (int j = 0; j < 4; j += 3) bouton(g, i, j, 5.2, 4);
				}
			}
			case PLAFOND_SOLIVES -> {
				for (int k = 0; k < 6; k++) poutre(g, k / 2.0 + 0.25, 0, k / 2.0 + 0.25, 3, 1.5, 3, false);
				for (int j = 0; j < 4; j += 3) {
					poutre(g, 0, j, 3, j, 4.5, 8, true);
					for (int i = 0; i < 4; i += 3) g.boite(i - 0.2, j - 0.36, 0, i + 0.2, j + 0.36, 8.8 / 16, P);
				}
			}
			case PLAFOND_PETITS -> {
				g.cadre(0, 0, 1, 1, 0, false, false, false, false, D, 0, 3, P, 1.6, 3, P, 1.6, 2.4, S, 2.6, 2.4, P, 3.6, 1, P, 4, 1, P, 4, 0.2, S, 5, 0.2, S);
				bouton(g, 0.5, 0.5, 0.4, 1.9);
			}
			case PLAFOND_VOLIGES -> {
				g.plan(0, 0, 0.5, 1, 0, D);
				g.plan(0.5, 0, 1, 1, 0, P);
				for (int i = 0; i < 3; i++) poutre(g, i / 2.0, 0, i / 2.0, 1, 0.9, 1.1, false);
			}
			case PLAFOND_LOSANGES -> {
				for (int k = -2; k < 3; k += 2) {
					poutre(g, k - 1, -1, k + 3, 3, 1.9, 2.4, false);
					poutre(g, k - 1, 3, k + 3, -1, 1.9, 2.3, false);
				}
				for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) if ((i + j) % 2 == 0 && i % 2 == j % 2) bouton(g, i, j, 2.6, 2.6);
			}
			case PLAFOND_PLATRE -> {
				g.cadre(0, 0, 3, 3, 0, false, false, false, false, P, 0, 0.8, P, 3, 0.8, P, 3.4, 1.8, P, 4.6, 1.8, P, 5.2, 0.6, P, 5.2, 0, S, 6, 0, S, 9, 0, P, 9, 0.6, S, 9.8, 0.6, F, 9.8, 0, S);
				for (int e = 0; e < 2; e++) {
					double[] d = e == 0 ? new double[] {0.62, 0.50, 1.2} : new double[] {0.40, 0.12, 1};
					for (int q = 0; q < 16; q++) {
						double a = q * Math.PI / 8, b = a + Math.PI / 8, k0 = e == 0 || q % 2 == 1 ? 1 : 0.8, k1 = e == 0 || q % 2 == 0 ? 1 : 0.8, mi = (d[0] + d[1]) / 2;
						g.quad(rayon(d[0] * k0, a, 0), rayon(d[0] * k1, b, 0), rayon(mi, b, d[2]), rayon(mi, a, d[2]), e == 0 ? S : P, v(0, 0, 1));
						g.quad(rayon(mi, a, d[2]), rayon(mi, b, d[2]), rayon(d[1], b, 0), rayon(d[1], a, 0), P, v(0, 0, 1));
					}
				}
				bouton(g, 1.5, 1.5, 0.8, 1.6);
			}
			default -> {
			}
		}
	}

	private static double[] rayon(double r, double a, double h) {
		return v(1.5 + r * Math.cos(a), 1.5 + r * Math.sin(a), 0.002 + h / 16);
	}

	// ---- arches en kit : l'appui est a gauche, au milieu de l'epaisseur

	private static final Geo.Plan MILIEU = (x, y, w) -> v(x, y, 0.5 + w);

	private static void bord(Geo g, List<double[]> c) {
		for (int d = -1; d < 2; d += 2) {
			double s = d;
			g.balayer(c, px(0, 0, 0, 1.1 * s, 1.9, 1.1 * s, 1.9, 0, 2.3, 0.06 * s), new int[] {P, P, P, S, -1}, false, true, (x, y, w) -> v(x, y, 0.5 + s * E + w));
		}
	}

	private static void gros(Geo g, List<double[]> c) {
		for (int d = -1; d < 2; d += 2) {
			double s = d;
			g.balayer(c, px(-1, -2 * s, -1, 1.6 * s, 0, 2.6 * s, 3, 2.6 * s, 3.6, 1.6 * s, 5, 1.6 * s, 5.6, 0.9 * s, 5.6, 0, 6.2, 0.08 * s), new int[] {P, P, P, S, P, P, P, S, -1}, false, true, (x, y, w) -> v(x, y, 0.5 + s * E + w));
		}
	}

	private static void deux(Geo g, double[] a, double[] b, double[] c, double[] d, int m) {
		for (int s = -1; s < 2; s += 2) {
			double z = 0.5 + s * E;
			g.quad(v(a[0], a[1], z), v(b[0], b[1], z), v(c[0], c[1], z), v(d[0], d[1], z), m, v(0, 0, s));
		}
	}

	private static double[] o(double x, double y) {
		return new double[] {x, y};
	}

	private static void rect(Geo g, double x0, double y0, double x1, double y1) {
		deux(g, o(x0, y0), o(x1, y0), o(x1, y1), o(x0, y1), D);
	}

	/** Planche pleine au-dessus d'une courbe, jusqu'a la hauteur h. */
	private static void planche(Geo g, List<double[]> c, double h) {
		for (int i = 0; i + 1 < c.size(); i++) {
			double[] a = c.get(i), b = c.get(i + 1);
			g.quad(v(a[0], a[1], 0.5 - E), v(b[0], b[1], 0.5 - E), v(b[0], b[1], 0.5 + E), v(a[0], a[1], 0.5 + E), P, v(b[1] - a[1], a[0] - b[0], 0));
			if (Math.abs(a[0] - b[0]) > 1e-6) deux(g, a, b, o(b[0], h), o(a[0], h), D);
		}
	}

	private static void angle(Geo g, int w, int h, int forme) {
		double top = h - 1 + CR;
		List<double[]> c = new ArrayList<>();
		if (forme == 0) for (int i = 0; i <= 10; i++) c.add(o(w - (w - J) * Math.cos(i * Math.PI / 20), top * Math.sin(i * Math.PI / 20)));
		if (forme == 1) c = bezier(12, J, 0, J, 0.55 * top, 0.45 * w + J * 0.5, 0.86 * top, w, top);
		if (forme == 2) {
			double n = Math.max(2, Math.round((w + h) * 0.8)) + 0.5;
			for (int i = 0; i <= (int) (n * 8); i++) {
				double t = i / (n * 8), a = t * Math.PI / 2, f = i > 0 ? 1 - 0.16 * Math.pow(1 - Math.abs(Math.sin(Math.PI * t * n)), 1.6) : 1;
				c.add(o(w - (w - J) * Math.cos(a) * f, top * Math.sin(a) * f));
			}
		}
		planche(g, c, h);
		rect(g, 0, 0, J, h);
		bord(g, c);
	}

	private static List<double[]> quadra(double... p) {
		return bezier(10, p[0], p[1], (p[0] + 2 * p[2]) / 3, (p[1] + 2 * p[3]) / 3, (p[4] + 2 * p[2]) / 3, (p[5] + 2 * p[3]) / 3, p[4], p[5]);
	}

	private static void troncon(Geo g, Piece piece, List<double[]> c) {
		planche(g, c, piece.haut);
		if (piece == Piece.TRONCON_DEPART) rect(g, 0, 0, J, 2);
		gros(g, c);
	}

	static void arche(Geo g, Piece piece) {
		switch (piece) {
			case ARCHE_MONTANT, TRONCON_MONTANT -> {
				rect(g, 0, 0, J, 1);
				List<double[]> c = ligne(J, 0, J, 1);
				g.quad(v(J, 0, 0.5 - E), v(J, 1, 0.5 - E), v(J, 1, 0.5 + E), v(J, 0, 0.5 + E), P, v(1, 0, 0));
				if (piece == Piece.ARCHE_MONTANT) bord(g, c);
				else gros(g, c);
			}
			case ARCHE_ANGLE, ARCHE_ANGLE_HAUT, ARCHE_ANGLE_LARGE, ARCHE_ANGLE_GRAND, ARCHE_ANGLE_TRES_LARGE -> angle(g, piece.large, piece.haut, 0);
			case ARCHE_OGIVE -> angle(g, 2, 2, 1);
			case ARCHE_LOBES -> angle(g, 2, 2, 2);
			case ARCHE_CONTRE_COURBE -> {
				List<double[]> c = bezier(9, J, 0, J + 0.05, 0.38, 0.55, 0.32, 1, CR);
				planche(g, c, 1);
				rect(g, 0, 0, J, 1);
				bord(g, c);
			}
			case ARCHE_LINTEAU, ARCHE_CLE -> {
				List<double[]> c = ligne(0, CR, 1, CR);
				planche(g, c, 1);
				bord(g, c);
				if (piece == Piece.ARCHE_CLE) for (int s = -1; s < 2; s += 2) {
					double z = 0.5 + s * (E + 0.13);
					g.quad(v(0.33, 0.42, z), v(0.67, 0.42, z), v(0.78, 1, z), v(0.22, 1, z), P, v(0, 0, s));
					g.quad(v(0.42, 0.56, z + s * 0.006), v(0.58, 0.56, z + s * 0.006), v(0.63, 0.88, z + s * 0.006), v(0.37, 0.88, z + s * 0.006), F, v(0, 0, s));
					g.quad(v(0.5 + s * 0.17, 0.42, 0.5 - E - 0.13), v(0.5 + s * 0.17, 0.42, 0.5 + E + 0.13), v(0.5 + s * 0.28, 1, 0.5 + E + 0.13), v(0.5 + s * 0.28, 1, 0.5 - E - 0.13), P, v(s, 0, 0));
					if (s > 0) g.sol(0.33, 0.5 - E - 0.13, 0.67, 0.5 + E + 0.13, 0.42, P, false);
				}
			}
			case ARCHE_POINTE -> {
				List<double[]> c = bezier(9, 0, CR, 0.45, CR + 0.02, 0.82, 0.86, 1, 1.45);
				for (int i = 8; i >= 0; i--) c.add(o(2 - c.get(i)[0], c.get(i)[1]));
				planche(g, c, 2);
				bord(g, c);
			}
			case ARCHE_PLEIN -> {
				rect(g, 0, 0, 1, 1);
				g.sol(0, 0.5 - E, 1, 0.5 + E, 0, D, false);
				g.sol(0, 0.5 - E, 1, 0.5 + E, 1, D, true);
				for (int s = 0; s < 2; s++) g.quad(v(s, 0, 0.5 - E), v(s, 0, 0.5 + E), v(s, 1, 0.5 + E), v(s, 1, 0.5 - E), D, v(2 * s - 1, 0, 0));
			}
			case ARCHE_RETOMBEE -> {
				angle(g.at(1, 0, 0), 1, 1, 0);
				angle(g.at(1, 0, 0, 0, true, 1), 1, 1, 0);
			}
			case ARCHE_OEIL -> oeil(g, 1, 1, 1);
			case ARCHE_AJOURE -> {
				oeil(g, 0.5, 0.5, 0.5);
				for (int q = 0; q < 4; q++) {
					double a = q * Math.PI / 2 + Math.PI / 4, x = 0.33 * Math.cos(a), y = 0.33 * Math.sin(a);
					g.balayer(ligne(0.5 + x, 0.5 + y, 0.5 + x * 0.42, 0.5 + y * 0.42), new double[][] {{-0.03, -0.07}, {-0.03, 0.07}, {0.03, 0.07}, {0.03, -0.07}}, P, false, true, MILIEU);
				}
			}
			case ARCHE_RAMPANT -> {
				deux(g, o(0, CR), o(1, 1 + CR), o(1, 2), o(0, 1), D);
				g.quad(v(0, CR, 0.5 - E), v(1, 1 + CR, 0.5 - E), v(1, 1 + CR, 0.5 + E), v(0, CR, 0.5 + E), P, v(1, -1, 0));
				g.quad(v(0, 1, 0.5 - E), v(1, 2, 0.5 - E), v(1, 2, 0.5 + E), v(0, 1, 0.5 + E), P, v(-1, 1, 0));
				bord(g, ligne(0, CR, 1, 1 + CR));
			}
			case ARCHE_PENDENTIF -> g.tourner(0.5, 0.58, 0.5, 4, 1, P, 0, 0, F, 1.9, 0.9, F, 3.2, 2, -1, 5.4, 2.8, -1, 6.8, 2.8, -1);
			case ARCHE_CONSOLE -> {
				List<double[]> c = bezier(8, 0, 0, 0.22, 0.1, 0.12, 0.55, 0.62, 0.72);
				for (int i = 0; i < 8; i++) {
					double[] a = c.get(i), b = c.get(i + 1);
					g.quad(v(a[0], a[1], 0.33), v(b[0], b[1], 0.33), v(b[0], b[1], 0.67), v(a[0], a[1], 0.67), P, v(b[1] - a[1], a[0] - b[0], 0));
					for (int s = -1; s < 2; s += 2) g.quad(v(0, a[1], 0.5 + s * 0.17), v(a[0], a[1], 0.5 + s * 0.17), v(b[0], b[1], 0.5 + s * 0.17), v(0, b[1], 0.5 + s * 0.17), D, v(0, 0, s));
				}
				g.boite(0, 0.72, 0.28, 0.7, 0.86, 0.72, P);
				g.boite(0, 0.86, 0.23, 0.76, 1, 0.77, P);
			}
			case ARCHE_TABLETTE -> g.balayer(ligne(0, 0, 1, 0), px(0, -2.5, 0, 2.5, 1, 3, 2, 4.6, 3.6, 4.9, 4.4, 4.4, 4.4, -4.4, 3.6, -4.9, 2, -4.6, 1, -3), P, false, true, MILIEU);
			case TRONCON_DEPART -> troncon(g, piece, quadra(J, 0, J, 0.38, 1, 2));
			case TRONCON_RAIDE -> troncon(g, piece, ligne(0, 0, 0.5, 1, 1, 2));
			case TRONCON_COUDE_HAUT -> troncon(g, piece, quadra(0, 0, 1, 2, 2, 3));
			case TRONCON_DIAGONALE -> troncon(g, piece, ligne(0, 0, 1, 1));
			case TRONCON_COUDE_BAS -> troncon(g, piece, quadra(0, 0, 1, 1, 3, 2));
			case TRONCON_DOUCE -> troncon(g, piece, ligne(0, 0, 1, 0.5, 2, 1));
			case TRONCON_ARRIVEE -> troncon(g, piece, quadra(0, 0, 2 * CR, CR, 2, CR));
			case TRONCON_LINTEAU -> {
				List<double[]> c = ligne(0, CR, 1, CR);
				planche(g, c, 1);
				gros(g, c);
			}
			default -> {
			}
		}
	}

	/** Trou rond dans un carre plein de cote 2R. */
	private static void oeil(Geo g, double x, double y, double R) {
		double r = R - Math.min(0.2, 0.36 * R);
		List<double[]> c = arc(x, y, r, r, 2 * Math.PI, 0, 32);
		for (int i = 0; i < 32; i++) {
			double[] a = c.get(i), b = c.get(i + 1);
			g.quad(v(a[0], a[1], 0.5 - E), v(b[0], b[1], 0.5 - E), v(b[0], b[1], 0.5 + E), v(a[0], a[1], 0.5 + E), P, v(2 * x - a[0] - b[0], 2 * y - a[1] - b[1], 0));
			deux(g, a, b, carre(b, x, y, R), carre(a, x, y, R), D);
		}
		bord(g, c);
	}

	private static double[] carre(double[] p, double x, double y, double R) {
		double k = R / Math.max(Math.abs(p[0] - x), Math.abs(p[1] - y));
		return o(x + (p[0] - x) * k, y + (p[1] - y) * k);
	}
}
