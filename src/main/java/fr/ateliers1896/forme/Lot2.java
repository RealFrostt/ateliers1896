package fr.ateliers1896.forme;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.forme.Voisinage.Donnee;
import fr.ateliers1896.forme.Voisinage.Monde;
import fr.ateliers1896.forme.Voisinage.Site;

import static fr.ateliers1896.forme.Geo.v;

/** Deuxieme lot de toiles : dessins de outils/toiles/lot2.py. Aucune dependance au jeu. */
public final class Lot2 {
	public enum Famille {
		SOL, PLAFOND, CORNICHE, ARCHE, CADRE, ENTIER, MIROIR, BIBLIO, CHEMINEE, RIDEAU, TAPIS, BALUSTRADE, POTEAU, TETE, COLONNE, ECHELLE
	}

	private static final Famille[] FAMILLES = new Famille[Piece.values().length];
	private static final int[][] SENS = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};
	private static final int P = Atelier.P, D = Atelier.D, F = Atelier.F;
	private static final String[] CORBEILLES = {"godrons", "entrelacs", "palmes", "cloches", "menuise"};

	static {
		for (Piece p : Piece.values()) if (p.ordinal() > Piece.ARCHE_CINTRE.ordinal()) FAMILLES[p.ordinal()] = trier(p.id);
	}

	private Lot2() {
	}

	private static Famille trier(String id) {
		if (id.startsWith("sol_")) return Famille.SOL;
		if (id.startsWith("plafond_")) return Famille.PLAFOND;
		if (id.startsWith("corniche_")) return Famille.CORNICHE;
		if (id.startsWith("arche_")) return Famille.ARCHE;
		if (id.startsWith("cadre_")) return Toiles.CADRES.containsKey(id) ? Famille.CADRE : Famille.ENTIER;
		if (id.startsWith("miroir_")) return Famille.MIROIR;
		if (id.startsWith("biblio_")) return Famille.BIBLIO;
		if (id.startsWith("cheminee_")) return Famille.CHEMINEE;
		if (id.startsWith("rideau_")) return Famille.RIDEAU;
		if (id.startsWith("tapis_")) return Famille.TAPIS;
		if (id.startsWith("balustrade_")) return Famille.BALUSTRADE;
		if (id.startsWith("poteau_")) return Famille.POTEAU;
		if (id.startsWith("tete_")) return Famille.TETE;
		if (id.startsWith("colonne_")) return Famille.COLONNE;
		if (id.startsWith("echelle_")) return Famille.ECHELLE;
		throw new IllegalStateException(id);
	}

	/** Null si la piece n'est pas de ce lot. */
	public static Famille famille(Piece p) {
		return FAMILLES[p.ordinal()];
	}

	public static boolean plein(Piece p) {
		return p.genre.plein();
	}

	/** La taille de l'ensemble est gardee dans chaque bloc. */
	public static boolean mesure(Piece p) {
		Famille f = famille(p);
		return f == Famille.ENTIER || f == Famille.MIROIR || f == Famille.BIBLIO || f == Famille.RIDEAU || f == Famille.ECHELLE;
	}

	/** Deux pieces qui ne forment qu'un seul ensemble. */
	public static boolean ensemble(Piece a, Piece b) {
		return a == b || famille(a) == Famille.BIBLIO && famille(b) == Famille.BIBLIO;
	}

	private static boolean meme(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && ensemble(b.piece(), d.piece()) && (d.piece().genre.plein() || famille(d.piece()) == Famille.TAPIS || famille(d.piece()) == Famille.CORNICHE || b.tour() == d.tour() && b.cotes() == d.cotes());
	}

	private static int suite(Monde m, Donnee d, int x, int y, int z, int dx, int dy, int dz) {
		int n = 0;
		while (n < Toiles.LOIN && meme(m, d, x + dx * (n + 1), y + dy * (n + 1), z + dz * (n + 1))) n++;
		return n;
	}

	public static int[] mesurer(Monde m, Donnee d, int x, int y, int z) {
		int dx = SENS[d.tour()][0], dz = SENS[d.tour()][1], g = suite(m, d, x, y, z, -dx, 0, -dz), j = suite(m, d, x, y, z, 0, -1, 0);
		return new int[] {Math.min(63, g + 1 + suite(m, d, x, y, z, dx, 0, dz)), Math.min(62, g), Math.min(63, j + 1 + suite(m, d, x, y, z, 0, 1, 0)), Math.min(62, j)};
	}

	private static boolean garde(Donnee b) {
		return b != null && (famille(b.piece()) == Famille.BALUSTRADE || famille(b.piece()) == Famille.POTEAU);
	}

	/** Cotes ou la balustrade continue, au meme niveau ou d'une marche. */
	private static int suites(Monde m, int x, int y, int z) {
		int r = 0;
		for (int s = 0; s < 4; s++) for (int h = -1; h < 2; h++) {
			int nx = x + SENS[s][0], nz = z + SENS[s][1];
			if (garde(m.lire(nx, y + h, nz)) && (h == 0 || m.marche(nx, y + h - 1, nz) >= 0 || m.marche(x, y - 1, z) >= 0)) r |= 1 << s;
		}
		return r;
	}

	private static boolean coude(Monde m, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		if (!garde(b)) return false;
		int s = suites(m, x, y, z);
		return famille(b.piece()) == Famille.POTEAU || (s & 5) != 0 && (s & 10) != 0 && m.marche(x, y - 1, z) < 0;
	}

	static Site lire(Monde m, Donnee d, int x, int y, int z) {
		Piece p = d.piece();
		switch (famille(p)) {
			case SOL -> {
				int[] q = Toiles.PERIODES.get(sol(p));
				return new Site(p, new int[] {Toiles.MASQUES[voisins(m, d, x, y, z)], Math.floorMod(x, q[0]), Math.floorMod(z, q[1])}, 0, false);
			}
			case PLAFOND -> {
				int[] q = Toiles.PERIODES.get(plafond(p));
				return new Site(p, new int[] {Math.floorMod(x, q[0]), Math.floorMod(z, q[1])}, 0, false);
			}
			case CORNICHE -> {
				return Toiles.lireCorniche(m, d, x, y, z);
			}
			case ARCHE -> {
				return Toiles.lireArche(d);
			}
			case CADRE -> {
				return Toiles.lireCadre(m, d, x, y, z);
			}
			case ENTIER, MIROIR, BIBLIO, RIDEAU -> {
				int l = Math.max(1, d.large()), g = Math.min(d.i(), l - 1), h = Math.max(1, d.coupes()), t = h - 1 - Math.min(d.j(), h - 1), w = l, hh = h;
				int[] max = Toiles.TAILLES.get(taille(p));
				int n = (l + max[0] - 1) / max[0];
				for (int k = 0; k < n; k++) {
					w = l / n + (k < l % n ? 1 : 0);
					if (g < w) break;
					g -= w;
				}
				Famille f = famille(p);
				if (f == Famille.ENTIER || f == Famille.MIROIR) {
					int e = (h + max[1] - 1) / max[1];
					for (int k = 0; k < e; k++) {
						hh = h / e + (k < h % e ? 1 : 0);
						if (t < hh) break;
						t -= hh;
					}
				} else if (max[1] == 1) {
					hh = 1;
					t = 0;
				} else if (h > max[1]) {
					// le haut et le bas restent entiers, une rangee du milieu se repete
					int haut = max[1] / 2 + 1;
					hh = max[1];
					t = t < haut ? t : h - t <= hh - haut ? hh - (h - t) : haut - 1;
				}
				if (f == Famille.BIBLIO && h == 1) {
					hh = 2;
					t = 0;
				}
				return new Site(p, new int[] {w, g, hh, t, d.cotes() == 2 ? 1 : 0, Math.floorMod(x + z, 4), h > d.j() + 1 ? 1 : 0}, d.tour(), false);
			}
			case CHEMINEE -> {
				int l = Math.clamp(d.large(), 3, 7), i = Math.clamp(d.i(), 0, l - 1), dx = SENS[(d.tour() + 3) % 4][0], dz = SENS[(d.tour() + 3) % 4][1];
				return new Site(p, new int[] {l, i, Math.clamp(d.j(), 0, 2), m.plein(x + dx, y, z + dz) ? 1 : 0}, d.tour(), false);
			}
			case TAPIS -> {
				int l = d.large(), h = d.coupes(), v = voisins(m, d, x, y, z);
				if (l < 2 || h < 2) return new Site(p, new int[] {v, 0, 0, 0, 0, Math.floorMod(x, 6), Math.floorMod(z, 6)}, 0, false);
				return new Site(p, new int[] {v, l, Math.min(d.i(), l - 1), h, Math.min(d.j(), h - 1), 0, 0}, 0, false);
			}
			case BALUSTRADE -> {
				int f = m.marche(x, y - 1, z), s = suites(m, x, y, z);
				if (f >= 0) return new Site(p, new int[] {1, 0, 0, 0}, f, false);
				if (coude(m, x, y, z)) return new Site(p, new int[] {2, s, 0, 0}, 0, false);
				int t = (s & 5) != 0 ? 0 : (s & 10) != 0 ? 1 : d.tour() % 2;
				return new Site(p, new int[] {0, 0, (s >> t & 1) == 0 ? 1 : 0, (s >> t + 2 & 1) == 0 ? 1 : 0}, t, false);
			}
			case POTEAU -> {
				return new Site(p, new int[] {2, suites(m, x, y, z), 0, 0}, 0, false);
			}
			case TETE -> {
				return new Site(p, new int[] {coude(m, x, y - 1, z) ? 1 : 0}, 0, false);
			}
			case COLONNE -> {
				Donnee a = m.lire(x, y - 1, z), b = m.lire(x, y + 1, z);
				boolean bas = a == null || a.piece() != p || a.cotes() != d.cotes(), haut = b == null || b.piece() != p || b.cotes() != d.cotes();
				int mode = 0;
				if (d.cotes() == 2) {
					int e = d.tour(), o = (d.tour() + 2) % 4;
					mode = m.plein(x + SENS[o][0], y, z + SENS[o][1]) ? 2 : m.plein(x + SENS[e][0], y, z + SENS[e][1]) ? 3 : 1;
				}
				return new Site(p, new int[] {bas ? 1 : 0, haut && !bas ? 1 : 0, mode, Math.floorMod(d.i(), CORBEILLES.length)}, d.tour(), false);
			}
			default -> {
				int h = Math.max(1, d.coupes());
				return new Site(p, new int[] {h, Math.min(d.j(), h - 1)}, d.tour(), false);
			}
		}
	}

	/** Est, sud, ouest, nord, puis sud-est, sud-ouest, nord-ouest, nord-est si leurs deux cotes sont la. */
	private static int voisins(Monde m, Donnee d, int x, int y, int z) {
		int q = 0;
		for (int s = 0; s < 4; s++) if (meme(m, d, x + SENS[s][0], y, z + SENS[s][1])) q |= 1 << s;
		for (int s = 0; s < 4; s++) {
			int[] a = SENS[s], b = SENS[(s + 1) % 4];
			if ((q >> s & 1) == 1 && (q >> (s + 1) % 4 & 1) == 1 && meme(m, d, x + a[0] + b[0], y, z + a[1] + b[1])) q |= 16 << s;
		}
		return q;
	}

	private static String sol(Piece p) {
		return "sol_" + p.id.substring(10);
	}

	private static String plafond(Piece p) {
		return "plafond_" + p.id.substring(14);
	}

	private static String taille(Piece p) {
		return switch (famille(p)) {
			case BIBLIO -> "biblio";
			case MIROIR -> "cadre_" + p.id.substring(9);
			default -> p.id;
		};
	}

	// ---------------------------------------------------------------- dessin

	static List<Geo.Face> faire(Piece p, int[] a) {
		Geo g = new Geo();
		switch (famille(p)) {
			case SOL -> {
				int[] q = Toiles.PERIODES.get(sol(p));
				bloc(g, false);
				dessus(g, 1, Toiles.carreau(sol(p), (a[0] * q[1] + a[2]) * q[0] + a[1]), false, false, false);
			}
			case PLAFOND -> {
				String n = plafond(p);
				bloc(g, true);
				g.quad(v(0, 0, 0), v(1, 0, 0), v(1, 0, 1), v(0, 0, 1), Toiles.carreau(n, a[1] * Toiles.PERIODES.get(n)[0] + a[0]), new double[][] {{0, 0}, {1, 0}, {1, 1}, {0, 1}}, v(0, -1, 0));
			}
			case CORNICHE -> Toiles.corniche(g, a, p.id);
			case ARCHE -> Toiles.arche(g, a, Toiles.arche(p));
			case CADRE -> Toiles.cadre(g, a, p.id);
			case ENTIER, MIROIR -> {
				String n = taille(p);
				int k = a[3] * a[0] + a[1], m = Toiles.carreau(n + "_" + a[0] + "_" + a[2], k);
				Toiles.face(g, 0, 0, 1, 1, 3 / 32.0, false, m, 0, 0, 1, 1);
				Toiles.face(g, 0, 0, 1, 1, 2 / 32.0, false, sombre(m), 0, 0, 1, 1);
				if (famille(p) == Famille.MIROIR) Toiles.face(g, 0, 0, 1, 1, 0.6 / 32, false, Toiles.carreau(n + "_glace_" + a[0] + "_" + a[2], k), 0, 0, 1, 1);
			}
			case BIBLIO -> biblio(g, a, p.id);
			case CHEMINEE -> cheminee(g, a);
			case RIDEAU -> rideau(g, a, p.id);
			case TAPIS -> tapis(g, a, p);
			case BALUSTRADE, POTEAU -> {
				if (a[0] == 2) poteau(g, a[1]);
				else travee(g, a, p.id);
			}
			case TETE -> tete(g, a[0] * 0.18, p.id);
			case COLONNE -> colonne(g, a, p.id);
			default -> echelle(g, a);
		}
		return g.faces;
	}

	private static int sombre(int m) {
		return m < 0 ? m : m | Toiles.SOMBRE;
	}

	/** Les cinq faces ordinaires d'un bloc plein ; la sixieme porte le dessin. */
	private static void bloc(Geo g, boolean dessus) {
		for (int k = 0; k < 4; k++) g.quad(Toiles.t(k, 0, 0, 0), Toiles.t(k, 1, 0, 0), Toiles.t(k, 1, 1, 0), Toiles.t(k, 0, 1, 0), P, Toiles.n(k, 0, 0, -1));
		g.sol(0, 0, 1, 1, dessus ? 1 : 0, P, dessus);
	}

	/** Carreau pose a plat, retourne en x, en z, puis transpose. */
	private static void dessus(Geo g, double y, int m, boolean fx, boolean fz, boolean tr) {
		if (m < 0) return;
		double[][] c = {{0, 0}, {1, 0}, {1, 1}, {0, 1}}, uv = new double[4][];
		for (int i = 0; i < 4; i++) {
			double u = fx ? 1 - c[i][0] : c[i][0], w = fz ? 1 - c[i][1] : c[i][1];
			uv[i] = tr ? new double[] {w, u} : new double[] {u, w};
		}
		g.quad(v(0, y, 0), v(1, y, 0), v(1, y, 1), v(0, y, 1), m, uv, v(0, 1, 0));
	}

	/** Image decoupee vue des deux cotes, de a en bas a gauche ; x et y sont ses cotes. */
	private static void ajoure(Geo g, double[] a, double[] x, double[] y, int m, double u0, double u1) {
		double[] b = {a[0] + x[0], a[1] + x[1], a[2] + x[2]}, c = {b[0] + y[0], b[1] + y[1], b[2] + y[2]}, d = {a[0] + y[0], a[1] + y[1], a[2] + y[2]}, n = Geo.croix(x, y);
		double[][] uv = {{u0, 1}, {u1, 1}, {u1, 0}, {u0, 0}};
		g.quad(a, b, c, d, m, uv, n);
		g.quad(a, b, c, d, m, uv, v(-n[0], -n[1], -n[2]));
	}

	private static void biblio(Geo g, int[] a, String id) {
		boolean x = id.endsWith("parchemins"), bas = a[3] == a[2] - 1, haut = a[3] == 0;
		int m = Toiles.carreau("biblio" + (x ? "_x_" : "_") + a[0] + "_" + a[2], a[3] * a[0] + a[1]);
		double zf = 0.80;
		if (bas) {
			Toiles.face(g, 0, 0, 1, 1, 0.90, false, m, 0, 0, 1, 1);
			g.boite(0, 28 / 32.0, 0.88, 1, 1, 31 / 32.0, P);
			g.sol(0, 0, 1, 0.9, 1, P, true);
		} else {
			Toiles.face(g, 0, 0, 1, 1, zf, false, m, 0, 0, 1, 1);
			Toiles.face(g, 0, 0, 1, 1, zf - 1 / 32.0, false, sombre(m), 0, 0, 1, 1);
			g.nuance = 0.3f;
			g.plan(0, 0, 1, 1, x ? 0.58 : 0.24, P);
			g.nuance = 1;
			int l = x ? Toiles.carreau("rouleaux", 0) : Toiles.carreau("livres_" + id.substring(7), 24 - 8 * Math.floorMod(a[2] - 2 - a[3], 4) + Math.floorMod(a[1] + a[5], 8));
			double hautLivres = haut ? 15 / 32.0 : 1;
			Toiles.face(g, 0, 0, 1, hautLivres, 0.66, false, l, 0, 1 - hautLivres, 1, 1);
			if (!x) {
				Toiles.face(g, 0, 0, 1, hautLivres, 0.62, false, sombre(l), 0, 1 - hautLivres, 1, 1);
				for (int r = 0; r < (haut ? 1 : 2); r++) {
					g.sol(0, 0.24, 1, zf, r * 0.5 + 2 / 32.0, P, true);
					g.nuance = 0.72f;
					g.sol(0, 0.24, 1, zf, r * 0.5, P, false);
					g.nuance = 1;
				}
			}
		}
		double e = bas ? 0.9 : zf;
		if (a[1] == 0) g.quad(v(0, 0, 0), v(0, 0, e), v(0, 1, e), v(0, 1, 0), P, v(-1, 0, 0));
		if (a[1] == a[0] - 1) g.quad(v(1, 0, 0), v(1, 0, e), v(1, 1, e), v(1, 1, 0), P, v(1, 0, 0));
		if (haut) {
			double g0 = a[1] == 0 ? 1 / 16.0 : 0, d0 = a[1] == a[0] - 1 ? 1 / 16.0 : 0;
			g.boite(-g0 / 2, 27 / 32.0, 0, 1 + d0 / 2, 30 / 32.0, 30 / 32.0, P);
			g.boite(-g0, 30 / 32.0, 0, 1 + d0, 34 / 32.0, 34 / 32.0, P);
		}
	}

	private static double borne(double x, double lo, double hi) {
		return Math.max(lo, Math.min(hi, x));
	}

	/** Boite de la cheminee, en pixels de l'ensemble, coupee au bloc. m negatif : la face avant prend le dessin. */
	private static void pave(Geo g, int[] a, int dessin, double x0, double x1, double y0, double y1, double z, boolean peint) {
		int l = a[0] * 32;
		double g0 = a[1] == 0 ? -8 : 0, d0 = a[1] == a[0] - 1 ? 40 : 32, h0 = a[2] == 2 ? 48 : 32, X = a[1] * 32, Y = a[2] * 32;
		double p = borne(x0 - X, g0, d0), q = borne(x1 - X, g0, d0), r = borne(y0 - Y, 0, h0), s = borne(y1 - Y, 0, h0);
		if (q - p < 1e-6 || s - r < 1e-6) return;
		p /= 32;
		q /= 32;
		r /= 32;
		s /= 32;
		if (peint) Toiles.face(g, p, r, q, s, z / 32, false, dessin, p, 1 - s, q, 1 - r);
		else g.plan(p, r, q, s, z / 32, P);
		if (x0 - X >= g0) g.quad(v(p, r, 0), v(p, r, z / 32), v(p, s, z / 32), v(p, s, 0), P, v(-1, 0, 0));
		if (x1 - X <= d0) g.quad(v(q, r, 0), v(q, r, z / 32), v(q, s, z / 32), v(q, s, 0), P, v(1, 0, 0));
		if (y1 - Y <= h0) g.sol(p, 0, q, z / 32, s, P, true);
		if (y0 - Y >= 0 && y0 > 0) {
			g.nuance = 0.6f;
			g.sol(p, 0, q, z / 32, r, P, false);
			g.nuance = 1;
		}
	}

	private static void cheminee(Geo g, int[] a) {
		int l = a[0] * 32, m = Toiles.carreau("cheminee_" + a[0], (2 - a[2]) * a[0] + a[1]);
		for (int x : new int[] {0, l - 32}) {
			pave(g, a, m, x, x + 32, 0, 12, 10, true);
			pave(g, a, m, x + 3, x + 29, 12, 62, 7, true);
			pave(g, a, m, x + 2, x + 30, 62, 96, 11, true);
		}
		pave(g, a, m, 32, l - 32, 64, 96, 4, true);
		pave(g, a, m, -1, l + 1, 96, 99, 13, false);
		pave(g, a, m, -3, l + 3, 99, 103, 17, false);
		pave(g, a, m, -6, l + 6, 103, 108, 22, false);
		if (a[1] > 0 && a[1] < a[0] - 1 && a[2] < 2 && a[3] == 1) {
			// fond noirci tant que le mur est la ; sans lui, le foyer s'ouvre sur ce qu'on batit derriere
			g.nuance = 0.12f;
			g.plan(0, 0, 1, 1, 0.01, P);
			g.nuance = 1;
		}
		if (a[2] == 0) {
			g.sol(0, 0, 1, 1, 0.07, F, true);
			g.quad(v(0, 0, 1), v(1, 0, 1), v(1, 0.07, 1), v(0, 0.07, 1), F, v(0, 0, 1));
			if (a[1] == 0) g.quad(v(0, 0, 0), v(0, 0, 1), v(0, 0.07, 1), v(0, 0.07, 0), F, v(-1, 0, 0));
			if (a[1] == a[0] - 1) g.quad(v(1, 0, 0), v(1, 0, 1), v(1, 0.07, 1), v(1, 0.07, 0), F, v(1, 0, 0));
		}
	}

	private static void pan(Geo g, double y, double z, int m) {
		Toiles.face(g, 0, y, 1, y + 1, z + 0.4 / 32, false, m, 0, 0, 1, 1);
		Toiles.face(g, 0, y, 1, y + 1, z - 0.4 / 32, true, m, 0, 0, 1, 1);
	}

	private static void rideau(Geo g, int[] a, String id) {
		boolean mur = a[4] == 1;
		double z = mur ? 0.16 : 0.5;
		if (id.endsWith("feston")) {
			// un seul rang de festons, en haut ; l'image fait un bloc et demi
			if (a[6] == 0) {
				pan(g, 0, z + 0.06, Toiles.carreau(id + "_" + a[0] + "_1", a[1]));
				pan(g, -1, z + 0.06, Toiles.carreau(id + "_" + a[0] + "_1", a[0] + a[1]));
			}
		} else {
			int k = a[3] * a[0] + a[1];
			pan(g, 0, z, Toiles.carreau(id + "_" + a[0] + "_" + a[2], k));
			if (id.endsWith("portiere") && !mur) pan(g, 0, z - 0.14, Toiles.carreau(id + "_doublure_" + a[0] + "_" + a[2], k));
		}
		if (a[3] == 0 && a[6] == 0) {
			double e = 0.045;
			g.boite(0, 0.93, z - e, 1, 0.93 + 2 * e, z + e, F);
		}
	}

	// ---------------------------------------------------------------- tapis

	private static void tapis(Geo g, int[] a, Piece p) {
		boolean plein = p.genre.plein();
		double y = plein ? 1 : 1 / 16.0;
		int base = Toiles.base("tapis_" + p.id.split("_")[1]), q = a[0];
		int[] bord = Toiles.index("tapis_bord");
		boolean nord = (q >> 3 & 1) == 0, est = (q & 1) == 0, sud = (q >> 1 & 1) == 0, ouest = (q >> 2 & 1) == 0;
		int vides = (nord ? 1 : 0) + (est ? 1 : 0) + (sud ? 1 : 0) + (ouest ? 1 : 0);
		if (plein) bloc(g, false);
		else for (int k = 0; k < 4; k++) if ((q >> (k + 3) % 4 & 1) == 0) g.quad(Toiles.t(k, 0, 0, 0), Toiles.t(k, 1, 0, 0), Toiles.t(k, 1, y, 0), Toiles.t(k, 0, y, 0), base + bord[0], new double[][] {{0, 0.06}, {1, 0.06}, {1, 0}, {0, 0}}, Toiles.n(k, 0, 0, -1));
		if (vides >= 2 && (nord || sud) && (est || ouest)) {
			dessus(g, y, base + bord[1], est && !ouest, sud && !nord, false);
			return;
		}
		if (vides >= 1) {
			dessus(g, y, base + bord[0], !nord && !sud && !ouest, !nord && sud, !nord && !sud);
			return;
		}
		// angle rentrant : sud-est, sud-ouest, nord-ouest, nord-est
		for (int s = 0; s < 4; s++) if ((q >> 4 + s & 1) == 0) {
			dessus(g, y, base + bord[2], s == 0 || s == 3, s < 2, false);
			return;
		}
		if (a[1] == 0) {
			dessus(g, y, base + Toiles.index("tapis_champ_0_0")[a[6] * 6 + a[5]], false, false, false);
			return;
		}
		int l = a[1], i = a[2], h = a[3], j = a[4], px = l % 2, pz = h % 2;
		dessus(g, y, base + Toiles.index("tapis_champ_" + px + "_" + pz)[Math.floorMod(j - (h - pz) / 2, 6) * 6 + Math.floorMod(i - (l - px) / 2, 6)], false, false, false);
		// le grand cote suit l'axe du dessin
		boolean tr = l > h;
		if (tr) {
			int c = l;
			l = h;
			h = c;
			c = i;
			i = j;
			j = c;
		}
		if (l < 3) return;
		int wi = l <= 10 ? l - 2 : l % 2 == 0 ? 8 : 7;
		double r = (h - 2.0) / (l - 2.0);
		String t = r > 2.15 ? "couloir" : r > 1.2 ? "long" : "carre";
		int n = r > 2.15 ? Math.max(2, (int) Math.round((h - 2) / (wi * 1.45))) : 1, pas = n == 1 ? 0 : (int) Math.round((h - 2.0) / n);
		for (int k = 0; k < n; k++) {
			// centre en demi-blocs
			int c2 = h + (2 * k - (n - 1)) * pas;
			String nom = "tapis_" + t + "_" + wi + "_" + Math.floorMod(c2, 2);
			int[] d = Toiles.MOTIFS.get(nom);
			int u = i - (l - d[0]) / 2, w = j - (c2 - d[1]) / 2;
			if (u < 0 || w < 0 || u >= d[0] || w >= d[1]) continue;
			int m = Toiles.index(nom)[w * d[0] + u];
			if (m < 0) continue;
			dessus(g, y + 1 / 400.0, base + m, false, false, tr);
			return;
		}
		if (wi < 4 || n > 1) return;
		int[] d = Toiles.MOTIFS.get("tapis_coin_" + wi);
		boolean fx = i < l / 2, fz = j < h / 2;
		int u = d[0] - 1 - ((fx ? i : l - 1 - i) - 1), w = d[1] - 1 - ((fz ? j : h - 1 - j) - 1);
		if (u < 0 || w < 0 || u >= d[0] || w >= d[1]) return;
		int m = Toiles.index("tapis_coin_" + wi)[w * d[0] + u];
		if (m >= 0) dessus(g, y + 1 / 400.0, base + m, tr ? fz : fx, tr ? fx : fz, tr);
	}

	// ---------------------------------------------------------------- balustrades

	/** Boite qui monte de k par bloc vers l'est. faces : nord, sud, dessus, dessous, ouest, est. */
	private static void barre(Geo g, double k, double x0, double y0, double z0, double x1, double y1, double z1, int m, boolean ouest, boolean est) {
		double o = k == 0 ? 0 : -0.5, a = o + k * x0, b = o + k * x1;
		g.quad(v(x0, y0 + a, z1), v(x1, y0 + b, z1), v(x1, y1 + b, z1), v(x0, y1 + a, z1), m, v(0, 0, 1));
		g.quad(v(x0, y0 + a, z0), v(x1, y0 + b, z0), v(x1, y1 + b, z0), v(x0, y1 + a, z0), m, v(0, 0, -1));
		g.quad(v(x0, y1 + a, z0), v(x1, y1 + b, z0), v(x1, y1 + b, z1), v(x0, y1 + a, z1), m, v(0, 1, 0));
		if (y0 > 0.01) g.quad(v(x0, y0 + a, z0), v(x1, y0 + b, z0), v(x1, y0 + b, z1), v(x0, y0 + a, z1), m, v(0, -1, 0));
		if (ouest) g.quad(v(x0, y0 + a, z0), v(x0, y0 + a, z1), v(x0, y1 + a, z1), v(x0, y1 + a, z0), m, v(-1, 0, 0));
		if (est) g.quad(v(x1, y0 + b, z0), v(x1, y0 + b, z1), v(x1, y1 + b, z1), v(x1, y1 + b, z0), m, v(1, 0, 0));
	}

	private static void lisses(Geo g, double k, double x0, double x1, boolean ouest, boolean est) {
		barre(g, k, x0, 0, 0.3, x1, 2 / 16.0, 0.7, P, ouest, est);
		barre(g, k, x0, 13 / 16.0, 0.33, x1, 14 / 16.0, 0.67, F, ouest, est);
		barre(g, k, x0, 14 / 16.0, 0.24, x1, 1, 0.76, P, ouest, est);
	}

	private static void travee(Geo g, int[] a, String id) {
		double k = a[0] == 1 ? 1 : 0, o = k == 0 ? 0 : -0.5;
		String n = "balustre_" + id.substring(11);
		int m = Toiles.base(n);
		lisses(g, k, 0, 1, a[3] == 1, a[2] == 1);
		if (n.endsWith("arcades") || n.endsWith("fer_forge") || n.endsWith("entrelacs")) {
			ajoure(g, v(0, o, 0.5), v(1, k, 0), v(0, 1, 0), m, 0, 1);
			return;
		}
		for (int i = 0; i < 3; i++) {
			double c = (i + 0.5) / 3;
			ajoure(g, v(c - 0.166, o + k * (c - 0.166), 0.5), v(0.332, k * 0.332, 0), v(0, 1, 0), m, 0.334, 0.666);
			ajoure(g, v(c, o + k * c, 0.334), v(0, 0, 0.332), v(0, 1, 0), m, 0.334, 0.666);
		}
	}

	private static void poteau(Geo g, int suites) {
		double q = 0.33;
		int m = Toiles.base("poteau");
		g.boite(0.10, 0, 0.10, 0.90, 0.18, 0.90, P);
		for (int k = 0; k < 4; k++) g.quad(Toiles.t(k, 0.5 - q, 0.18, 0.5 + q), Toiles.t(k, 0.5 + q, 0.18, 0.5 + q), Toiles.t(k, 0.5 + q, 1.06, 0.5 + q), Toiles.t(k, 0.5 - q, 1.06, 0.5 + q), m, new double[][] {{0, 1}, {1, 1}, {1, 0}, {0, 0}}, Toiles.n(k, 0, 0, 1));
		g.boite(0.08, 1.06, 0.08, 0.92, 1.18, 0.92, P);
		// la lisse voisine vient mourir contre le poteau
		for (int s = 0; s < 4; s++) if ((suites >> s & 1) == 1) {
			double lo = 0.83, hi = 1, a = 0.24, b = 0.76;
			if (s == 0) g.boite(lo, 14 / 16.0, a, hi, 1, b, P);
			else if (s == 1) g.boite(a, 14 / 16.0, lo, b, 1, hi, P);
			else if (s == 2) g.boite(0, 14 / 16.0, a, 1 - lo, 1, b, P);
			else g.boite(a, 14 / 16.0, 0, b, 1, 1 - lo, P);
		}
	}

	private static void tete(Geo g, double y, String id) {
		String t = id.substring(5);
		double c = 0.5;
		switch (t) {
			case "gradins" -> {
				double[] q = {0.34, 0.25, 0.16};
				for (int i = 0; i < 3; i++) g.boite(c - q[i], y + i * 0.1, c - q[i], c + q[i], y + (i + 1) * 0.1, c + q[i], i == 1 ? F : P);
			}
			case "tablette" -> {
				g.boite(0.20, y, 0.20, 0.80, y + 0.07, 0.80, F);
				g.boite(0.15, y + 0.07, 0.15, 0.85, y + 0.15, 0.85, P);
			}
			case "coussin" -> {
				int m = Toiles.base("godrons");
				g.boite(0.20, y, 0.20, 0.80, y + 0.05, 0.80, F);
				pans(g, 0, c, c, y + 0.05, y + 0.15, 0.27, 0.33, m);
				pans(g, 0, c, c, y + 0.15, y + 0.26, 0.33, 0.24, m);
				g.sol(0.27, 0.27, 0.73, 0.73, y + 0.26, D, true);
			}
			case "cannelee" -> {
				int m = Toiles.base("godrons");
				pans(g, 0, c, c, y, y + 0.13, 0.15, 0.275, sombre(m));
				pans(g, 0, c, c, y + 0.13, y + 0.32, 0.275, 0.275, m);
				pans(g, 0, c, c, y + 0.32, y + 0.47, 0.275, 0.05, m);
			}
			default -> {
				int m = Toiles.base(id);
				for (int i = 0; i < 4; i++) {
					double b = i * Math.PI / 4, x = Math.cos(b), z = Math.sin(b);
					ajoure(g, v(c - x / 2, y, c - z / 2), v(x, 0, z), v(0, 1, 0), m, 0, 1);
				}
			}
		}
	}

	// ---------------------------------------------------------------- colonnes

	/** Faces cachees par le mur. */
	private static boolean cache(int mode, double[][] p) {
		if (mode == 0) return false;
		double z = -9, x0 = 9, x1 = -9;
		for (double[] q : p) {
			z = Math.max(z, q[2]);
			x0 = Math.min(x0, q[0]);
			x1 = Math.max(x1, q[0]);
		}
		return z < 0.002 || mode == 2 && x1 < 0.002 || mode == 3 && x0 > 0.998;
	}

	/** Tronc a huit pans de rayon r0 a r1 ; m est une matiere ou un carreau. */
	private static void pans(Geo g, int mode, double x, double z, double y0, double y1, double r0, double r1, int m) {
		double a = 0.62, h = Math.min(1, Math.hypot(y1 - y0, r1 - r0));
		double[][] o = {{-a, 1}, {a, 1}, {1, a}, {1, -a}, {a, -1}, {-a, -1}, {-1, -a}, {-1, a}};
		for (int i = 0; i < 8; i++) {
			double[] p = o[i], q = o[(i + 1) % 8];
			double[][] c = {v(x + p[0] * r0, y0, z + p[1] * r0), v(x + q[0] * r0, y0, z + q[1] * r0), v(x + q[0] * r1, y1, z + q[1] * r1), v(x + p[0] * r1, y1, z + p[1] * r1)};
			if (cache(mode, c)) continue;
			double l0 = Geo.dist(new double[] {c[0][0], c[0][2]}, new double[] {c[1][0], c[1][2]}) / 2, l1 = Geo.dist(new double[] {c[3][0], c[3][2]}, new double[] {c[2][0], c[2][2]}) / 2;
			double[][] uv = m < Toiles.CODE && h < 0.06 ? null : new double[][] {{0.5 - l0, 1}, {0.5 + l0, 1}, {0.5 + l1, 1 - h}, {0.5 - l1, 1 - h}};
			g.quad(c[0], c[1], c[2], c[3], m, uv, v((p[0] + q[0]) * (y1 - y0), 2 * (r0 - r1), (p[1] + q[1]) * (y1 - y0)));
		}
	}

	private static void dalle(Geo g, int mode, double x, double z, double q, double y0, double y1, int m, boolean dessous, boolean dessus) {
		double[][] c = {{-q, q, q, q, 0, 1}, {q, q, q, -q, 1, 0}, {q, -q, -q, -q, 0, -1}, {-q, -q, -q, q, -1, 0}};
		for (double[] f : c) {
			double[][] p = {v(x + f[0], y0, z + f[1]), v(x + f[2], y0, z + f[3]), v(x + f[2], y1, z + f[3]), v(x + f[0], y1, z + f[1])};
			if (!cache(mode, p)) g.quad(p[0], p[1], p[2], p[3], m, v(f[4], 0, f[5]));
		}
		double a = mode == 0 ? z - q : 0, b = mode == 2 ? 0 : x - q, d = mode == 3 ? 1 : x + q;
		if (dessous) g.sol(b, a, d, z + q, y0, m, false);
		if (dessus) g.sol(b, a, d, z + q, y1, m, true);
	}

	private static void colonne(Geo g, int[] a, String id) {
		int mode = a[2], fut = Toiles.base("fut_" + id.substring(15));
		double x = mode == 2 ? 0 : mode == 3 ? 1 : 0.5, z = mode == 0 ? 0.5 : 0, r = id.endsWith("faisceau") ? 0.33 : 0.30;
		if (a[0] == 1) {
			dalle(g, mode, x, z, 0.5, 0, 0.30, P, false, true);
			pans(g, mode, x, z, 0.30, 0.46, 0.47, 0.47, P);
			pans(g, mode, x, z, 0.46, 0.58, 0.47, 0.39, F);
			pans(g, mode, x, z, 0.58, 0.80, 0.39, r, P);
			pans(g, mode, x, z, 0.80, 1, r, r, fut);
			return;
		}
		if (a[1] == 0) {
			pans(g, mode, x, z, 0, 1, r, r, fut);
			return;
		}
		pans(g, mode, x, z, 0, 0.12, r + 0.07, r + 0.07, F);
		switch (CORBEILLES[a[3]]) {
			case "cloches" -> {
				pans(g, mode, x, z, 0.12, 0.40, r, 0.36, D);
				pans(g, mode, x, z, 0.40, 0.76, 0.36, 0.50, Toiles.base("corbeille_cloches"));
			}
			case "menuise" -> {
				pans(g, mode, x, z, 0.12, 0.56, 0.36, 0.36, Toiles.base("panneau_socle"));
				pans(g, mode, x, z, 0.56, 0.76, 0.38, 0.50, P);
			}
			default -> {
				pans(g, mode, x, z, 0.12, 0.76, r + 0.01, 0.42, Toiles.base("corbeille_" + CORBEILLES[a[3]]));
				for (int q = 0; q < 4; q++) {
					double b = q * Math.PI / 2 + Math.PI / 4, c = Math.cos(b), s = Math.sin(b);
					double[] bout = v(x + c * 0.74, 0, z + s * 0.74);
					if (!cache(mode, new double[][] {bout})) ajoure(g, v(x + c * 0.12, 0.02, z + s * 0.12), v(c * 0.62, 0, s * 0.62), v(0, 0.82, 0), Toiles.base("volute"), 0, 1);
				}
			}
		}
		dalle(g, mode, x, z, 0.53, 0.76, 0.84, F, true, false);
		dalle(g, mode, x, z, 0.56, 0.84, 1, P, true, true);
	}

	private static void echelle(Geo g, int[] a) {
		double h = a[0], j = a[1], z0 = 0.62 - 0.5 * j / h, z1 = 0.62 - 0.5 * (j + 1) / h, e = 0.05;
		for (double x : new double[] {0.05, 0.84}) {
			double y = x + 0.11;
			g.quad(v(x, 0, z0 + e), v(y, 0, z0 + e), v(y, 1, z1 + e), v(x, 1, z1 + e), P, v(0, 0, 1));
			g.quad(v(x, 0, z0 - e), v(y, 0, z0 - e), v(y, 1, z1 - e), v(x, 1, z1 - e), P, v(0, 0, -1));
			g.quad(v(x, 0, z0 - e), v(x, 0, z0 + e), v(x, 1, z1 + e), v(x, 1, z1 - e), P, v(-1, 0, 0));
			g.quad(v(y, 0, z0 - e), v(y, 0, z0 + e), v(y, 1, z1 + e), v(y, 1, z1 - e), P, v(1, 0, 0));
		}
		for (int i = 0; i < 3; i++) {
			double y = (i + 0.5) / 3, z = z0 + (z1 - z0) * y, d = 0.035, w = 0.06;
			g.plan(0.16, y - d, 0.84, y + d, z + w, P);
			g.quad(v(0.16, y - d, z - w), v(0.84, y - d, z - w), v(0.84, y + d, z - w), v(0.16, y + d, z - w), P, v(0, 0, -1));
			g.sol(0.16, z - w, 0.84, z + w, y + d, P, true);
			g.sol(0.16, z - w, 0.84, z + w, y - d, P, false);
		}
	}

	// ---------------------------------------------------------------- volume

	/** Boites a viser, dans le repere de la piece : x0, y0, z0, x1, y1, z1. Null : bloc entier. */
	public static List<double[]> volume(Piece p, int[] a) {
		List<double[]> r = new ArrayList<>();
		switch (famille(p)) {
			case ENTIER -> {
				if (a[1] == 0) r.add(new double[] {0, 0, 0, 0.2, 1, 0.09});
				if (a[1] == a[0] - 1) r.add(new double[] {0.8, 0, 0, 1, 1, 0.09});
				if (a[3] == 0) r.add(new double[] {0, 0.8, 0, 1, 1, 0.09});
				if (a[3] == a[2] - 1) r.add(new double[] {0, 0, 0, 1, 0.2, 0.09});
			}
			case MIROIR -> r.add(new double[] {0, 0, 0, 1, 1, 0.09});
			case BIBLIO -> r.add(new double[] {0, 0, 0, 1, 1, a[3] == a[2] - 1 ? 0.95 : 0.8});
			case CHEMINEE -> {
				boolean foyer = a[1] > 0 && a[1] < a[0] - 1;
				if (a[2] == 2) r.add(new double[] {0, 0, 0, 1, 1, 0.4});
				else if (!foyer) r.add(new double[] {0, 0, 0, 1, 1, 0.31});
				if (a[2] == 0) r.add(new double[] {0, 0, 0, 1, 0.07, 1});
				if (r.isEmpty()) r.add(new double[] {0, 0, 0, 1, 1, 0.03});
			}
			case RIDEAU -> r.add(a[4] == 1 ? new double[] {0, 0, 0.08, 1, 1, 0.25} : new double[] {0, 0, 0.35, 1, 1, 0.6});
			case TAPIS -> r.add(new double[] {0, 0, 0, 1, 1 / 16.0, 1});
			case BALUSTRADE, POTEAU -> {
				if (a[0] == 2) r.add(new double[] {0.1, 0, 0.1, 0.9, 1, 0.9});
				else if (a[0] == 1) {
					r.add(new double[] {0, 0, 0.3, 0.5, 0.5, 0.7});
					r.add(new double[] {0.5, 0, 0.3, 1, 1, 0.7});
				} else r.add(new double[] {0, 0, 0.3, 1, 1, 0.7});
			}
			case TETE -> r.add(new double[] {0.2, 0, 0.2, 0.8, 0.9, 0.8});
			case COLONNE -> {
				double q = a[0] == 1 || a[1] == 1 ? 0.5 : 0.31, x = a[2] == 2 ? 0 : a[2] == 3 ? 1 : 0.5;
				r.add(new double[] {Math.max(0, x - q), 0, a[2] == 0 ? 0.5 - q : 0, Math.min(1, x + q), 1, a[2] == 0 ? 0.5 + q : q});
			}
			case ECHELLE -> r.add(new double[] {0.05, 0, 0, 0.95, 1, 0.2});
			default -> {
				return null;
			}
		}
		return r;
	}
}
