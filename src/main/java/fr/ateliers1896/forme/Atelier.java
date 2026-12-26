package fr.ateliers1896.forme;

import static fr.ateliers1896.forme.Geo.arc;
import static fr.ateliers1896.forme.Geo.bezier;
import static fr.ateliers1896.forme.Geo.ligne;
import static fr.ateliers1896.forme.Geo.ogive;
import static fr.ateliers1896.forme.Geo.px;
import static fr.ateliers1896.forme.Geo.v;

import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Dessine les pieces. Tous les dessins sont originaux. Aucune dependance au jeu. */
public final class Atelier {
	/** Matieres : principale, fond, filet, vitre, plomb. */
	public static final int P = 0, D = 1, F = 2, V = 3, L = 4;
	/** Nombre de cases par cote decore d'un mur : g, d, h, b, au-dessus, au-dessous, coin g, coin d, ix, iy, large, haut. */
	public static final int COTE = 12;
	private static final Map<String, List<Geo.Face>[]> GRANDS = new ConcurrentHashMap<>();

	private Atelier() {
	}

	/**
	 * Faces d'un bloc, avant rotation. a : le voisinage, selon le genre.
	 * MUR : masque des cotes, puis COTE cases par cote. ARC : largeur, i, j. LIBRE et MURAL : g, d, h, b, au-dessus, au-dessous. RAMPE : est, sud, ouest, nord (0 rien, 1 suite), pente (0 non, 1 oui), bas libre, haut libre.
	 * SOL : x, z. FRISE : est, sud, ouest, nord, ix, iz, lx, lz.
	 */
	public static List<Geo.Face> faire(Piece piece, int[] a) {
		Geo g = new Geo();
		switch (piece.genre) {
			case MUR -> mur(g, piece, a);
			case ARC -> {
				int l = a[0], h = piece.rangs(l);
				return GRANDS.computeIfAbsent(piece.id + l, k -> {
					Geo q = new Geo();
					arcs(q, piece, l, h);
					return q.decouper(l, h, 1, false);
				})[a[1] + l * a[2]];
			}
			case RAMPE -> rampe(g, a, piece == Piece.BALUSTRADE);
			case SOL -> {
				if (piece == Piece.PLANCHER) {
					for (int k = 0; k < 4; k++) cote(g, k).plan(0, 0, 1, 1, 0, P);
					g.sol(0, 0, 1, 1, 1, P, true);
					g.sol(0, 0, 1, 1, 0, F, false);
					for (int k = 0; k < 4; k++) g.sol(0, k / 4.0 + 0.02, 1, k / 4.0 + 0.23, -0.02, k % 2 == 0 ? P : D, false);
					return g.faces;
				}
				g.ajouter(GRANDS.computeIfAbsent(piece.id, k -> {
					Geo q = new Geo();
					Sols.carrelage(q, piece);
					return q.decouper(8, 1, 8, true);
				})[Math.floorMod(a[0], 8) + 8 * Math.floorMod(a[1], 8)]);
				cotes(g, false);
			}
			case FRISE -> {
				if (piece == Piece.MEDAILLON) g.ajouter(GRANDS.computeIfAbsent("m" + a[6] + "x" + a[7], k -> {
					Geo q = new Geo();
					Sols.medaillon(q, a[6], a[7]);
					return q.decouper(a[6], 1, a[7], false);
				})[a[4] + a[6] * a[5]]);
				else Sols.frise(g, piece, a);
				cotes(g, false);
			}
			default -> libre(g, piece, a);
		}
		return g.faces;
	}

	/** Les faces ordinaires d'un bloc plein, sans le dessus si dessus est faux. */
	private static void cotes(Geo g, boolean dessus) {
		for (int s = 0; s < 4; s++) cote(g, s).plan(0, 0, 1, 1, 0, P);
		g.sol(0, 0, 1, 1, 0, P, false);
		if (dessus) g.sol(0, 0, 1, 1, 1, P, true);
	}

	/** Repere d'une face : x vers la droite, y en haut, z vers l'observateur. 0 sud, 1 est, 2 nord, 3 ouest. */
	static Geo cote(Geo g, int s) {
		return s == 0 ? g.at(0, 0, 1) : s == 1 ? g.at(1, 0, 1, 1, false, 1) : s == 2 ? g.at(1, 0, 0, 2, false, 1) : g.at(0, 0, 0, 3, false, 1);
	}

	// ---- profils, en pixels

	private static final double[][] CORNICHE = px(0, 0, 0, 1, 1.5, 2, 2.5, 2.4, 3.5, 2.4, 4, 3.4, 8, 3.4, 8.6, 4.6, 10, 5.4, 11, 7.4, 12.4, 8.2, 13, 9.4, 16, 9.4, 16, 0);
	private static final double[][] PLINTHE = px(0, 0, 0, 2.4, 8, 2.4, 8.4, 2.9, 9.4, 2.9, 9.8, 2.2, 11.5, 1, 12, 0);
	private static final double[][] CIMAISE = px(0, 0, 0, 1, 1.4, 1.6, 2.2, 0.6, 9, 0.6, 9.6, 1.6, 10.6, 1.6, 11.4, 2.8, 13, 3.8, 14.6, 3.8, 15, 3, 15, 0);
	private static final double[] PANNEAU = {0, 0, P, 1.6, 0, P, 2, 0.9, F, 3, 0.9, F, 3.4, 0, F, 4.6, -1.8, P, 5.6, -2.4, P, 6.6, -2.4, P, 9.4, -0.8, P};
	private static final double[][] MAIN = px(-1.8, -1.5, -1.8, 1.5, -1, 2.6, 0.4, 3, 1.5, 2.3, 2.1, 1, 2.1, -1, 1.5, -2.3, 0.4, -3, -1, -2.6);

	/** Nervure plaquee sur un fond ; l'arete cachee n'est pas dessinee. */
	private static void nervure(Geo g, List<double[]> c, double l, double p, double z, int m) {
		g.balayer(c, px(-l / 2, 0, -l / 2, p * 0.45, -l * 0.2, p, l * 0.2, p, l / 2, p * 0.45, l / 2, 0), new int[] {m, m, m, m, m, -1}, false, false, (x, y, w) -> v(x, y, z + w));
	}

	/** Nervure a deux faces, pour l'ajoure. */
	public static void baguette(Geo g, List<double[]> c, double l, double p, double z, int m, boolean ferme) {
		double q = p / 2;
		g.balayer(c, px(-l / 2, -q * 0.45, -l / 2, q * 0.45, -l * 0.18, q, l * 0.18, q, l / 2, q * 0.45, l / 2, -q * 0.45, l * 0.18, -q, -l * 0.18, -q), m, ferme, !ferme, (x, y, w) -> v(x, y, z + w));
	}

	/** Deux redents de chaque cote d'une ogive. */
	private static void redents(Geo g, double y, double h, boolean ajoure, double z) {
		for (int s = 0; s < 2; s++) {
			double x0 = s, k = s == 0 ? 1 : -1;
			double[][] q = {{0.05, 0, 0.03, 0.44, 0.29, 0.40}, {0.29, 0.40, 0.24, 0.80, 0.5, 0.80}};
			for (double[] c : q) {
				List<double[]> l = new java.util.ArrayList<>();
				for (int i = 0; i <= 4; i++) {
					double t = i / 4.0, u = 1 - t;
					l.add(new double[] {x0 + k * (u * u * c[0] + 2 * u * t * c[2] + t * t * c[4]), y + h * (u * u * c[1] + 2 * u * t * c[3] + t * t * c[5])});
				}
				double a = 0.7 / 16, p = ajoure ? 1.2 / 16 : 1.6 / 16;
				if (ajoure) g.balayer(l, new double[][] {{-a, 0}, {0, p}, {a, 0}, {0, -p}}, P, false, true, (u, w, e) -> v(u, w, z + e));
				else g.balayer(l, new double[][] {{-a, 0}, {0, p}, {a, 0}}, new int[] {P, P, -1}, false, false, (u, w, e) -> v(u, w, z + e));
			}
		}
	}

	/** Moulure horizontale d'un bloc, avec retour d'angle ou bout ferme. */
	private static void moulure(Geo g, double[][] prof, int[] m, double y, boolean suiteG, boolean suiteD, boolean coinG, boolean coinD) {
		int k = prof.length;
		for (int j = 0; j < k - 1; j++) {
			double[] a = prof[j], b = prof[j + 1];
			double ag = coinG ? -a[1] : 0, bg = coinG ? -b[1] : 0, ad = coinD ? 1 + a[1] : 1, bd = coinD ? 1 + b[1] : 1, dy = b[0] - a[0], dz = b[1] - a[1], u = Math.min(j * 0.07, 1 - Math.hypot(dy, dz)), w = Math.hypot(dy, dz);
			g.quad(v(ag, y + a[0], a[1]), v(ad, y + a[0], a[1]), v(bd, y + b[0], b[1]), v(bg, y + b[0], b[1]), m[j], new double[][] {{u, 0}, {u, 1}, {u + w, 1}, {u + w, 0}}, v(0, -dz, dy));
		}
		for (int s = 0; s < 2; s++) if (s == 0 ? !suiteG && !coinG : !suiteD && !coinD) {
			double mz = 0;
			for (double[] p : prof) mz = Math.max(mz, p[1]);
			for (int j = 0; j < k - 1; j++) {
				double[] a = prof[j], b = prof[j + 1];
				g.quad(v(s, y + a[0], 0), v(s, y + a[0], a[1]), v(s, y + b[0], b[1]), v(s, y + b[0], 0), P, v(s == 0 ? -1 : 1, 0, 0));
			}
		}
	}

	private static int[] matieres(int n, int... filets) {
		int[] m = Geo.uni(P, n);
		for (int f : filets) m[f] = F;
		return m;
	}

	private static void mur(Geo g, Piece piece, int[] a) {
		g.sol(0, 0, 1, 1, 0, P, false);
		g.sol(0, 0, 1, 1, 1, P, true);
		for (int s = 0; s < 4; s++) {
			Geo q = cote(g, s);
			if ((a[0] >> s & 1) == 0) {
				q.plan(0, 0, 1, 1, 0, P);
				continue;
			}
			int o = 1 + s * COTE;
			face(q, piece, a[o] == 1, a[o + 1] == 1, a[o + 2] == 1, a[o + 3] == 1, a[o + 4], a[o + 5], a[o + 6] == 1, a[o + 7] == 1, a[o + 8], a[o + 9], a[o + 10], a[o + 11]);
		}
	}

	private static void face(Geo g, Piece piece, boolean ga, boolean dr, boolean ha, boolean ba, int haut, int bas, boolean cg, boolean cd, int ix, int iy, int l, int h) {
		switch (piece) {
			case PANNEAU -> {
				double[] r = PANNEAU;
				if (!ga && !dr || !ha && !ba) {
					// un seul bloc de large ou de haut : la moulure se resserre
					r = PANNEAU.clone();
					for (int i = 0; i < r.length; i += 3) r[i] *= 0.66;
				}
				g.cadre(0, 0, 1, 1, 0, ga, dr, ha, ba, D, r);
			}
			case PLINTHE -> {
				g.plan(0, 0, 1, 1, 0, P);
				moulure(g, PLINTHE, matieres(8, 3), 0, ga, dr, cg, cd);
			}
			case CIMAISE -> {
				g.plan(0, 0, 1, 1, 0, P);
				int[] m = matieres(12, 1, 5);
				m[3] = D;
				moulure(g, CIMAISE, m, 0, ga, dr, cg, cd);
			}
			case CORNICHE -> {
				g.plan(0, 0, 1, 1, 0, P);
				moulure(g, CORNICHE, matieres(14, 2), 0, ga, dr, cg, cd);
				for (int i = 0; i < 4; i++) g.boite((i + 0.22) / 4, 4.6 / 16, 3.3 / 16, (i + 0.78) / 4, 7.6 / 16, 4.9 / 16, P);
			}
			case PILASTRE -> {
				g.plan(0, 0, 1, 1, 0, P);
				double y0 = bas == 0 ? 10.0 / 16 : 0, y1 = haut == 0 ? 7.0 / 16 : 1;
				if (y1 > y0) g.balayer(ligne(0.5, y0, 0.5, y1), px(-5, 0, -5, 2.4, -3.4, 2.4, -2.9, 1.6, -1.6, 1.6, -1.1, 2.4, 1.1, 2.4, 1.6, 1.6, 2.9, 1.6, 3.4, 2.4, 5, 2.4, 5, 0), new int[] {P, P, P, F, P, P, P, F, P, P, P, -1}, false, false, Geo.DROIT);
				if (bas == 0) ceinture(g, 0, 0, 7.4, 4.4, P, 5, 7.4, 4.4, P, 5.8, 6.6, 3.6, F, 6.8, 6.6, 3.6, P, 8, 5.8, 3, P, 9, 5.8, 3, P, 10, 5, 2.4, P);
				if (haut == 0) {
					ceinture(g, 0, 7, 5, 2.4, F, 7.6, 5.8, 3.2, F, 8.4, 5, 2.4, P, 12.6, 5, 2.4, P, 13.4, 6.4, 3.8, P, 14.4, 7.2, 4.6, P, 16, 7.2, 4.6, P, 16, 0, 0, P);
					g.cadre(4.6 / 16, 8.6 / 16, 11.4 / 16, 12.4 / 16, 2.4 / 16, false, false, false, false, -1, 0, 0, P, 0.5, 0.6, F, 1.1, 0.6, F, 1.4, 0, F);
				}
			}
			case GOTHIQUE -> {
				g.plan(0, 0, 1, 1, 0, D);
				boolean grand = haut + bas >= 2;
				if (bas == 0) moulure(g, px(0, 0, 0, 3.4, 2.5, 3.4, 4, 1.6, 4, 0), matieres(5), 0, ga, dr, cg, cd);
				if (haut == 0) moulure(g, px(0, 0, 0, 1.8, 1, 3, 3, 3, 3, 0), matieres(5), 13.0 / 16, ga, dr, cg, cd);
				for (int s = 0; s < 2; s++) if (s == 0 || !dr) nervure(g, ligne(s, 0, s, 1), 2.6, 2.4, 0, P);
				if (grand ? haut == 1 : haut == 0) {
					double y = grand ? 0.1 : -0.03;
					nervure(g, ogive(0, 1, y, 0.95, 5), 2.2, 2.3, 0, P);
					redents(g, y, 0.83, false, 0.01);
				}
				if (grand && haut == 0) {
					double t = 13.0 / 16, y = -0.07;
					for (int s = 0; s < 2; s++) nervure(g, bezier(6, 0.5, y, 0.5, y + 0.42 * (t - y), s, y + 0.35 * (t - y), s, t), 2, 2, 0, P);
					g.tourner(0.5, 0.42, 0.04, 4, 1, F, 0, 0, -1, 1.7, 1.7, -1, 3.4, 0, -1);
				}
			}
			case DEMI_LUNE -> {
				List<Geo.Face>[] q = GRANDS.computeIfAbsent("lune" + l + "x" + h, k -> {
					Geo n = new Geo();
					demiLune(n, l, h);
					return n.decouper(l, h, 1, false);
				});
				g.ajouter(q[ix + l * iy]);
			}
			default -> g.plan(0, 0, 1, 1, 0, P);
		}
	}

	/** Bandeau carre autour d'un pilastre : hauteur, demi-largeur, saillie, matiere. */
	private static void ceinture(Geo g, double y, double... l) {
		for (int e = 0; e + 7 < l.length; e += 4) {
			double y0 = y + l[e] / 16, a = l[e + 1] / 16, p = l[e + 2] / 16, y1 = y + l[e + 4] / 16, b = l[e + 5] / 16, q = l[e + 6] / 16;
			int m = (int) l[e + 7];
			g.quad(v(0.5 - a, y0, p), v(0.5 + a, y0, p), v(0.5 + b, y1, q), v(0.5 - b, y1, q), m, v(0, p - q, y1 - y0 + 1e-6));
			for (int s = -1; s < 2; s += 2) g.quad(v(0.5 + s * a, y0, 0), v(0.5 + s * a, y0, p), v(0.5 + s * b, y1, q), v(0.5 + s * b, y1, 0), m, v(s * (y1 - y0 + 1e-6), a - b, 0));
		}
	}

	private static void demiLune(Geo g, int l, int h) {
		double e = 0.16, rx = l / 2.0 - e, ry = h - 2 * e, y0 = e;
		List<double[]> o = arc(l / 2.0, y0, rx, ry, Math.PI, 0, Math.max(10, 6 + l * 2));
		o.get(0)[1] = o.get(o.size() - 1)[1] = y0;
		// le mur autour, puis le fond
		for (int i = 0; i + 1 < o.size(); i++) {
			double[] a = o.get(i), b = o.get(i + 1);
			g.quad(v(a[0], a[1], 0), v(b[0], b[1], 0), v(b[0], h, 0), v(a[0], h, 0), P, v(0, 0, 1));
			g.quad(v(a[0], y0, 0.01), v(b[0], y0, 0.01), v(b[0], b[1], 0.01), v(a[0], a[1], 0.01), D, v(0, 0, 1));
		}
		g.plan(0, 0, l, y0, 0, P);
		g.plan(0, y0, e, h, 0, P);
		g.plan(l - e, y0, l, h, 0, P);
		List<double[]> c = new java.util.ArrayList<>(o);
		c.add(o.get(0));
		g.balayer(c, px(-2.4, 0, -2.4, 1, -1.6, 2, -0.6, 2, 0, 0.9, 0.8, 0.9, 1.4, 2.4, 2.3, 2.4, 2.4, 0), new int[] {P, P, F, F, P, P, P, P, -1}, true, false, Geo.DROIT);
	}

	// ---- grands arcs

	private static final double[] ARCHIVOLTE = {0, 1, 0.7, 1.8, 1.6, 1.8, 2.2, 0.8, 3, 1.6, 3.6, 3, 4.8, 3.8, 6, 3, 6.4, 2.2, 7.2, 3.4, 8, 5, 9.6, 5.6, 10.4, 5, 10.8, 3.4, 10.8, 0};

	private static void archivolte(Geo g, List<double[]> c, boolean bouts) {
		int n = ARCHIVOLTE.length / 2;
		double[][] p = new double[2 * n][];
		int[] m = Geo.uni(P, 2 * n);
		for (int i = 0; i < n; i++) {
			p[i] = new double[] {ARCHIVOLTE[2 * i] / 16, 0.5 + ARCHIVOLTE[2 * i + 1] / 16};
			p[2 * n - 1 - i] = new double[] {ARCHIVOLTE[2 * i] / 16, -0.5 - ARCHIVOLTE[2 * i + 1] / 16};
		}
		m[1] = m[2 * n - 3] = F;
		m[n - 1] = -1;
		g.balayer(c, p, m, false, false, (x, y, w) -> v(x, y, 0.5 + w));
	}

	/** Mur plein au-dessus d'une courbe, deux faces, dessus et bouts. */
	private static void remplir(Geo g, List<double[]> c, double haut, double z0, double z1, int m) {
		for (int i = 0; i + 1 < c.size(); i++) {
			double[] a = c.get(i), b = c.get(i + 1);
			if (Math.abs(a[0] - b[0]) < 1e-9) continue;
			g.quad(v(a[0], a[1], z1), v(b[0], b[1], z1), v(b[0], haut, z1), v(a[0], haut, z1), m, v(0, 0, 1));
			g.quad(v(a[0], a[1], z0), v(b[0], b[1], z0), v(b[0], haut, z0), v(a[0], haut, z0), m, v(0, 0, -1));
		}
		double x0 = c.get(0)[0], x1 = c.get(c.size() - 1)[0];
		g.sol(x0, z0, x1, z1, haut, m, true);
		g.quad(v(x0, 0, z0), v(x0, 0, z1), v(x0, haut, z1), v(x0, haut, z0), m, v(-1, 0, 0));
		g.quad(v(x1, 0, z0), v(x1, 0, z1), v(x1, haut, z1), v(x1, haut, z0), m, v(1, 0, 0));
	}

	private static void arcs(Geo g, Piece piece, int l, int h) {
		double c = l / 2.0;
		switch (piece) {
			case ARC_PIERRE -> {
				List<double[]> o = ogive(0, l, 0, 0.8, Math.max(6, 4 + l));
				archivolte(g, o, false);
				remplir(g, o, h, 0, 1, D);
			}
			case ARC_VITRE -> {
				List<double[]> o = arc(c, 0, c, c, Math.PI, 0, Math.max(12, 8 + 2 * l));
				archivolte(g, o, false);
				remplir(g, o, h, 0, 1, D);
				for (int s = 0; s < 2; s++) for (int i = 0; i + 1 < o.size(); i++) g.quad(v(c, 0, 0.5), v(o.get(i)[0], o.get(i)[1], 0.5), v(o.get(i + 1)[0], o.get(i + 1)[1], 0.5), v(c, 0, 0.5), V, v(0, 0, s == 0 ? 1 : -1));
				baguette(g, arc(c, 0, c - 0.08, c - 0.08, Math.PI, 0, Math.max(12, 8 + 2 * l)), 2.6, 6, 0.5, P, false);
				baguette(g, ligne(0, 0.04, l, 0.04), 2.6, 5, 0.5, P, false);
				int n = Math.max(4, (int) Math.round(Math.PI * c / 0.9)) / 2 * 2;
				double r0 = c > 1.4 ? c * 0.3 : 0.12;
				if (c > 1.4) baguette(g, arc(c, 0, r0, r0, Math.PI, 0, 10), 2.2, 5, 0.5, P, false);
				for (int i = 1; i < n; i++) {
					double a = Math.PI * i / n;
					g.balayer(ligne(c + Math.cos(a) * r0, Math.sin(a) * r0, c + Math.cos(a) * (c - 0.1), Math.sin(a) * (c - 0.1)), px(-0.4, -0.8, -0.4, 0.8, 0.4, 0.8, 0.4, -0.8), L, false, false, (x, y, w) -> v(x, y, 0.5 + w));
				}
				for (double r = r0 + 0.6; r < c - 0.3; r += 0.6) g.balayer(arc(c, 0, r, r, Math.PI, 0, 12 + l), px(-0.4, -0.8, -0.4, 0.8, 0.4, 0.8, 0.4, -0.8), L, false, false, (x, y, w) -> v(x, y, 0.5 + w));
			}
			case ACCOLADE -> {
				double y = 0.525 * l;
				for (int s = 0; s < 2; s++) {
					Geo q = g.at(s == 0 ? 0 : l, 0, 0, 0, s == 1, 1);
					List<double[]> a = bezier(7, 0, 0, 0, 0.2375 * l, 0.25 * l, 0.2875 * l, 0.3625 * l, 0.33 * l), b = bezier(6, 0.3625 * l, 0.33 * l, 0.45 * l, 0.3625 * l, 0.495 * l, 0.4125 * l, 0.5 * l, y);
					a.addAll(b.subList(1, b.size()));
					baguette(q, a, 3.4, 6, 0.5, P, false);
				}
				fleuron(g, c, y - 0.12, 0.5, 1.1);
			}
			case ARC_CHARPENTE -> {
				int n = 12 + l;
				double r1 = c - 0.12, h1 = 0.34 * l * 0.80, h2 = 0.34 * l;
				baguette(g, arc(c, 0, r1 - 0.28, h1, Math.PI, 0, n), 5, 8, 0.5, P, false);
				baguette(g, arc(c, 0.06, r1, h2, Math.PI, 0, n), 5, 9, 0.5, P, false);
				int k = l < 4 ? 1 : 3;
				for (int i = 1; i <= k; i++) {
					double x = l * (double) i / (k + 1), u = (x - c) / (r1 - 0.28), y = h1 * Math.sqrt(Math.max(0, 1 - u * u)), t = Math.min(1, 0.5 + l * 0.05);
					culot(g, x, y - 0.95 * t, 0.5, 0.85 * t);
					double w = (x - c) / r1, yy = 0.06 + h2 * Math.sqrt(Math.max(0, 1 - w * w));
					g.boite(x - 0.2 * t, y - 0.15 * t, 0.5 - 0.2 * t, x + 0.2 * t, Math.max(yy + 0.2, y + 0.2), 0.5 + 0.2 * t, P);
				}
			}
			case DENTELLE -> {
				double hh = 0.43 * l;
				for (int s = 0; s < 2; s++) dentelle(g.at(s == 0 ? 0 : l, 0, 0, 0, s == 1, 1), bezier(32, 0, 0, 0, 0.62 * hh, 0.2 * l, 0.9 * hh, c, hh), 0.5, Math.min(1, 0.45 + l * 0.08), true, P, F);
				double k = Math.min(1, 0.45 + l * 0.08);
				g.tourner(c, hh - 0.55 * k, 0.5, 8, k, F, 0, 0, -1, 1.3, 1.3, -1, 3.2, 2.7, -1, 5.6, 2.7, -1, 7.2, 1.9, -1, 9, 1.9, -1);
			}
			default -> {
			}
		}
	}

	/** Lobes, redents et pointes sous un demi-arc donne par ses points, de la naissance a la cle. */
	public static void dentelle(Geo g, List<double[]> demi, double z, double k, boolean arc, int m, int f) {
		int n = demi.size() - 1;
		double[] s = new double[n + 1];
		for (int i = 1; i <= n; i++) s[i] = s[i - 1] + Geo.dist(demi.get(i), demi.get(i - 1));
		if (arc) {
			List<double[]> c = new java.util.ArrayList<>();
			for (int i = 0; i <= n; i += 2) c.add(demi.get(i));
			baguette(g, c, 5 * k, 8 * k, z, m, false);
		}
		double[][] t = {{0, 0.12}, {0.34, 0.98}, {0.68, 0.98}, {1, 0.20}};
		for (int e = 0; e < 3; e++) {
			List<double[]> gros = new java.util.ArrayList<>(), fin = new java.util.ArrayList<>();
			for (int i = 0; i <= 24; i++) {
				double u = i / 24.0, li = t[e][1] + (t[e + 1][1] - t[e][1]) * u, dp = li - (li - 0.16) * Math.pow(Math.max(0, Math.sin(Math.PI * u)), 0.62), a = t[e][0] + (t[e + 1][0] - t[e][0]) * u;
				double q = Math.max(0, Math.max(1 - Math.abs(u - 1 / 3.0) / 0.17, 1 - Math.abs(u - 2 / 3.0) / 0.17));
				if (i % 2 == 0) gros.add(sous(demi, s, a, dp * k));
				if (i % 2 == 0 || i == 7 || i == 9 || i == 15 || i == 17) fin.add(sous(demi, s, a, (dp + (u > 0.04 && u < 0.96 ? 0.10 + 0.22 * q * q : 0)) * k));
			}
			baguette(g, gros, 2.6 * k, 5 * k, z, m, false);
			double b = 0.75 * k / 16, p = 1.5 * k / 16;
			g.balayer(fin, new double[][] {{-b, 0}, {0, p}, {b, 0}, {0, -p}}, m, false, false, (x, y, w) -> v(x, y, z + w));
		}
		for (int e = 1; e < 3; e++) {
			double[] a = sous(demi, s, t[e][0], t[e][1] * k);
			for (int q = -1; q < 2; q += 2) {
				double[] b = sous(demi, s, t[e][0] + q * 0.075, 0.05), c = sous(demi, s, t[e][0] + q * 0.019, 0.5 * k);
				baguette(g, bezier(5, b[0], b[1], c[0], c[1], c[0], c[1], a[0], a[1]), 1.7 * k, 3.4 * k, z, m, false);
			}
			g.tourner(a[0], a[1] - 0.26 * k, z, 6, k, f, 0, 0, -1, 1, 1, -1, 2.6, 2.3, -1, 4.4, 2.3, -1, 5.8, 1.2, -1);
		}
	}

	private static double[] sous(List<double[]> l, double[] s, double t, double prof) {
		double q = Math.max(0, Math.min(1, t)) * s[s.length - 1];
		int i = 1;
		while (i < s.length - 1 && s[i] < q) i++;
		double[] a = l.get(i - 1), b = l.get(i);
		double e = s[i] - s[i - 1], u = (q - s[i - 1]) / e, dx = (b[0] - a[0]) / e, dy = (b[1] - a[1]) / e;
		return new double[] {a[0] + dx * u * e + dy * prof, a[1] + dy * u * e - dx * prof};
	}

	// ---- ornements

	private static void feuille(Geo g, double x, double y, double z, double angle, List<double[]> c, double l, int m) {
		double s = Math.sin(angle), k = Math.cos(angle), a = l / 32;
		g.balayer(c, new double[][] {{-0.02, -a}, {0.035, 0}, {-0.02, a}}, m, false, true, (u, w, e) -> v(x + k * u - s * e, y + w, z + s * u + k * e));
	}

	private static void fleuron(Geo g, double x, double y, double z, double k) {
		g.tourner(x, y, z, 8, k, F, 0, 0.8, -1, 1.9, 0.8, -1, 2.4, 1.6, -1, 3.2, 0.8, -1, 6.7, 0, -1);
		for (int i = 0; i < 4; i++) feuille(g, x, y, z, i * Math.PI / 2, bezier(4, 0.04 * k, 0.1 * k, 0.16 * k, 0.12 * k, 0.22 * k, 0.26 * k, 0.12 * k, 0.3 * k), 2 * k, F);
	}

	static void culot(Geo g, double x, double y, double z, double k) {
		g.tourner(x, y, z, 4, k, P, 0, 0, -1, 0, 1.6, -1, 0.6, 2.2, F, 2.4, 2.2, F, 3, 1.8, -1, 3.6, 3, -1, 4.4, 3.2, -1, 7, 4.4, -1, 9, 5.4, -1, 12, 6.2, -1, 12.6, 7.2, -1, 14, 7.6, F, 14, 8.2, -1, 16, 8.2, -1, 16, 0, -1);
		for (int i = 0; i < 4; i++) {
			double a = i * Math.PI / 2, c = Math.cos(a), s = Math.sin(a);
			for (int e = -1; e < 2; e++) {
				double ec = e * 3.2 * k / 16;
				g.balayer(ligne(0, 4.6 * k / 16, ec * 0.5, 7.4 * k / 16, ec, 10.8 * k / 16), new double[][] {{-0.03 * k, 0}, {0, 0.04 * k}, {0.03 * k, 0}}, new int[] {D, D, -1}, false, true, (u, w, d) -> {
					double r = (3.2 + Math.max(0, w / k * 16 - 4.6) * 0.47) * k / 16 + d;
					return v(x + c * r - s * u, y + w, z + s * r + c * u);
				});
			}
		}
	}

	private static void chapiteau(Geo g, double x, double y, double z, double k) {
		g.tourner(x, y, z, 8, k, P, 0, 5.2, -1, 0.6, 6.2, F, 1.6, 6.4, F, 2.2, 5.4, F, 7, 5.2, D, 11, 6.4, D, 12, 7.6, D);
		double q = k / 16;
		for (int i = 0; i < 8; i++) feuille(g, x, y, z, i * Math.PI / 4, i % 2 == 1 ? bezier(4, 5.4 * q, 2 * q, 5.6 * q, 5 * q, 5.6 * q, 7 * q, 7.8 * q, 6.4 * q) : bezier(4, 5.4 * q, 2 * q, 5.6 * q, 5 * q, 5.6 * q, 7.6 * q, 7.4 * q, 7.6 * q), 4.2 * k, D);
		for (int i = 0; i < 4; i++) {
			double a = Math.PI / 4 + i * Math.PI / 2, c = Math.cos(a), s = Math.sin(a);
			List<double[]> sp = new java.util.ArrayList<>();
			for (int j = 0; j <= 11; j++) {
				double t = j / 11.0, r = 2.3 - 1.9 * t, w = -Math.PI * 0.9 + t * 2.6 * Math.PI;
				sp.add(new double[] {(8.6 + r * Math.cos(w)) * q, (9.6 + r * Math.sin(w)) * q});
			}
			feuille(g, x, y, z, a, bezier(4, 5.4 * q, 4 * q, 5.6 * q, 8 * q, 5.8 * q, 11.6 * q, 8.4 * q, 11.9 * q), 3 * k, D);
			g.balayer(sp, new double[][] {{-0.03 * k, -0.09 * k}, {-0.03 * k, 0.09 * k}, {0.03 * k, 0.09 * k}, {0.03 * k, -0.09 * k}}, D, false, true, (u, w, e) -> v(x + c * u - s * e, y + w, z + s * u + c * e));
		}
		g.tourner(x, y, z, 4, k, P, 11.9, 7.2, -1, 12.6, 8.4, -1, 14, 8.8, F, 14.4, 9.6, -1, 16, 9.6, -1, 16, 0, -1);
	}

	private static void futs(Geo g, double y0, double y1) {
		double h0 = y0 * 16, h1 = y1 * 16;
		g.tourner(0.5, 0, 0.5, 8, 1, P, h0, 4.5, -1, h1, 4.5, -1);
		for (int i = 0; i < 4; i++) {
			double a = Math.PI / 4 + i * Math.PI / 2, b = i * Math.PI / 2;
			g.tourner(0.5 + 0.27 * Math.cos(a), 0, 0.5 + 0.27 * Math.sin(a), 8, 1, P, h0, 1.84, -1, h1, 1.84, -1);
			g.tourner(0.5 + 0.29 * Math.cos(b), 0, 0.5 + 0.29 * Math.sin(b), 6, 1, P, h0, 0.96, -1, h1, 0.96, -1);
		}
	}

	private static void balustre(Geo g, double x, double y, double z, int m, double k, double h) {
		double q = h / k;
		g.tourner(x, y, z, 8, k, m, 0, 2, -1, 1.2 * q, 2, -1, 1.7 * q, 1.2, -1, 3 * q, 1.6, -1, 3.6 * q, 1, -1, 6.6 * q, 2.1, -1, 8.2 * q, 1.9, -1, 11 * q, 0.95, -1, 12 * q, 1.5, -1, 12.7 * q, 1, -1, 14.4 * q, 1.9, -1);
	}

	/** Poteau de rampe, avec pomme ou boule. */
	private static void pilastreRampe(Geo g, double x, double y, double z, boolean boule) {
		double h = 21;
		g.tourner(x, y, z, 4, 1, P, 0, 6.4, -1, 3, 6.4, -1, 3.6, 5.8, F, 4.4, 5.2, F, h - 3, 5.2, -1, h - 2.4, 6, F, h - 1.6, 6.4, F, h - 0.6, 6.8, -1, h, 6.4, -1, h, 0, -1);
		for (int s = 0; s < 4; s++) {
			Geo q = g.at(x, y, z, s, false, 1);
			q.cadre(-0.25, 5.6 / 16, 0.25, (h - 4) / 16, 5.22 / 16, false, false, false, false, D, 0, 0, P, 0.7, 0.6, P, 1.4, 0.6, P, 2, 0.05, P);
		}
		double t = y + h / 16;
		if (boule) g.tourner(x, t, z, 10, 1, P, 0, 3.6, -1, 1, 3.4, F, 1.4, 2.2, F, 2.2, 2.4, F, 3.2, 3.7, -1, 5, 4.6, -1, 7.4, 4.6, -1, 9.4, 3.6, -1, 10.7, 2, -1, 11.2, 0, -1);
		else g.tourner(x, t, z, 8, 1, P, 0, 4.4, -1, 1, 4.6, -1, 1.6, 3, F, 2.4, 2.8, F, 3.6, 4.6, -1, 5.4, 5.4, -1, 7.4, 5, -1, 9.2, 3.4, -1, 10.2, 2, -1, 11, 1.7, F, 11.6, 2.2, F, 12.4, 1.8, F, 14, 0, F);
	}

	// ---- rampes

	private static final double[][] PIED_BOIS = px(0, -2.4, 0, 2.4, 1.4, 2.4, 2.2, 1.6, 3, 1.6, 3, -1.6, 2.2, -1.6, 1.4, -2.4), PIED_PIERRE = px(0, -4.4, 0, 4.4, 2, 4.4, 3, 3.4, 4, 3.4, 4, -3.4, 3, -3.4, 2, -4.4), LISSE_PIERRE = px(-1.8, -3, -1.8, 3, -0.8, 4.4, 0.8, 4.8, 2.2, 4.2, 2.8, 3, 2.8, -3, 2.2, -4.2, 0.8, -4.8, -0.8, -4.4), FILET = px(-0.6, -1, -0.6, 1, 0.6, 1, 0.6, -1);

	private static void rampe(Geo g, int[] a, boolean pierre) {
		if (a[4] == 1) {
			// marche : monte vers l'est, la ligne des nez est au-dessous
			double b = pierre ? 1.16 : 1.28;
			g.balayer(ligne(0, b - 1, 1, b), pierre ? LISSE_PIERRE : MAIN, P, false, true, (x, y, w) -> v(x, y, 0.5 + w));
			if (!pierre) g.balayer(ligne(0, b - 1.15, 1, b - 0.15), FILET, F, false, false, (x, y, w) -> v(x, y, 0.5 + w));
			double e = pierre ? 1.6 : 1;
			g.balayer(ligne(0, -0.88, 1, 0.12), px(-2.6, -1.4 * e, -2.6, 1.4 * e, 4.2, 1.4 * e, 4.8, 2.2 * e, 6, 2.2 * e, 6.6, 1.4 * e, 6.6, -1.4 * e, 6, -2.2 * e, 4.8, -2.2 * e, 4.2, -1.4 * e), P, false, true, (x, y, w) -> v(x, y, 0.5 + w));
			int n = pierre ? 2 : 3;
			for (int i = 0; i < n; i++) {
				double x = (i + 0.5) / n;
				balustre(g, x, x - 0.45, 0.5, D, pierre ? 1.3 : 1, pierre ? 0.62 : 0.72);
			}
			if (a[5] == 1) pilastreRampe(g, -0.12, -1, 0.5, pierre);
			if (a[6] == 1) pilastreRampe(g, 1.12, 0, 0.5, pierre);
			return;
		}
		boolean droitX = a[0] == 1 && a[2] == 1 && a[1] == 0 && a[3] == 0, droitZ = a[1] == 1 && a[3] == 1 && a[0] == 0 && a[2] == 0;
		if (droitX) travee(g, 0, 1, pierre);
		else if (droitZ) travee(g.at(1, 0, 0, 3, false, 1), 0, 1, pierre);
		else {
			for (int s = 0; s < 4; s++) if (a[s] == 1) travee(s == 0 ? g : s == 1 ? g.at(1, 0, 0, 3, false, 1) : s == 2 ? g.at(1, 0, 1, 2, false, 1) : g.at(0, 0, 1, 1, false, 1), 0.5, 1, pierre);
			pilastreRampe(g, 0.5, 0, 0.5, pierre);
		}
	}

	/** Rampe a plat le long de x, de x0 a x1, au milieu du bloc. */
	private static void travee(Geo g, double x0, double x1, boolean pierre) {
		Geo.Plan p = (x, y, w) -> v(x, y, 0.5 + w);
		boolean bouts = false;
		g.balayer(ligne(x0, 0, x1, 0), pierre ? PIED_PIERRE : PIED_BOIS, P, false, bouts, p);
		g.balayer(ligne(x0, 1.12, x1, 1.12), pierre ? LISSE_PIERRE : MAIN, P, false, bouts, p);
		if (!pierre) {
			g.balayer(ligne(x0, 0.97, x1, 0.97), FILET, F, false, bouts, p);
			for (double x = 1 / 6.0; x < 1; x += 1 / 3.0) if (x > x0 + (x0 > 0 ? 0.3 : 0)) balustre(g, x, 0.18, 0.5, D, 1, 0.88);
			return;
		}
		// deux balustres et leurs petites arcades
		for (int i = 0; i < 2; i++) {
			double x = 0.25 + i * 0.5;
			if (x < x0) continue;
			balustre(g, x, 0.24, 0.5, D, 1.35, 0.62);
			g.boite(x - 0.11, 0.78, 0.38, x + 0.11, 1.0, 0.62, D);
		}
		for (int i = 0; i < 3; i++) {
			double c = i * 0.5;
			List<double[]> o = arc(c, 0.76, 0.14, 0.14, Math.PI, 0, 6);
			for (int k = 0; k < 6; k++) {
				double[] a = o.get(k), b = o.get(k + 1);
				if (a[0] < x0 - 1e-6 || b[0] > x1 + 1e-6) continue;
				g.quad(v(a[0], a[1], 0.6), v(b[0], b[1], 0.6), v(b[0], 1.02, 0.6), v(a[0], 1.02, 0.6), D, v(0, 0, 1));
				g.quad(v(a[0], a[1], 0.4), v(b[0], b[1], 0.4), v(b[0], 1.02, 0.4), v(a[0], 1.02, 0.4), D, v(0, 0, -1));
				g.quad(v(a[0], a[1], 0.4), v(b[0], b[1], 0.4), v(b[0], b[1], 0.6), v(a[0], a[1], 0.6), D, v(c - (a[0] + b[0]) / 2, 0.76 - (a[1] + b[1]) / 2, 0));
			}
		}
	}

	// ---- pieces isolees

	private static final double[][] BOIS = px(-5, -3.4, -5, 3.4, -3.4, 5, 3.4, 5, 5, 3.4, 5, -3.4, 3.4, -5, -3.4, -5);

	private static void libre(Geo g, Piece piece, int[] a) {
		boolean ga = a[0] == 1, dr = a[1] == 1, ha = a[2] == 1, ba = a[3] == 1;
		int haut = a[4], bas = a[5];
		Geo.Plan p = (x, y, w) -> v(x, y, 0.5 + w);
		switch (piece) {
			case PIEDROIT -> archivolte(g, ligne(0, 0, 0, 1), false);
			case VITRAGE -> {
				for (int s = 0; s < 2; s++) g.quad(v(0, 0, 0.5), v(1, 0, 0.5), v(1, 1, 0.5), v(0, 1, 0.5), V, v(0, 0, s == 0 ? 1 : -1));
				for (int i = 0; i < 2; i++) {
					double c = i / 2.0;
					if (i > 0) g.balayer(ligne(c, 0, c, 1), px(-0.4, -0.8, -0.4, 0.8, 0.4, 0.8, 0.4, -0.8), L, false, false, p);
					g.balayer(ligne(0, c, 1, c), px(-0.4, -0.8, -0.4, 0.8, 0.4, 0.8, 0.4, -0.8), L, false, false, p);
				}
				double[][] cadre = px(0, -3.4, 0, 3.4, 1.6, 3.4, 2.4, 2.2, 3, 1.4, 3, -1.4, 2.4, -2.2, 1.6, -3.4);
				if (!ba) g.balayer(ligne(0, 0, 1, 0), cadre, P, false, false, p);
				if (!ha) g.balayer(ligne(1, 1, 0, 1), cadre, P, false, false, p);
				if (!dr) g.balayer(ligne(1, 0, 1, 1), cadre, P, false, false, p);
				if (!ga) g.balayer(ligne(0, 1, 0, 0), cadre, P, false, false, p);
				if (ga) baguette(g, ligne(0, 0, 0, 1), 2.2, 5, 0.5, P, false);
			}
			case COLONNE -> {
				double y0 = bas == 0 && haut > 0 ? 14 / 16.0 : 0, y1 = haut == 0 ? 0.1 : 1;
				if (y1 > y0) futs(g, y0, y1);
				if (bas == 0 && haut > 0) g.tourner(0.5, 0, 0.5, 8, 1, P, 0, 9, -1, 5, 9, -1, 6, 8.2, -1, 9, 8.2, -1, 10, 7.2, -1, 11, 7.6, F, 12, 7.2, F, 13.5, 6.2, -1, 14.5, 5.4, -1);
				if (haut == 0) chapiteau(g, 0.5, 0, 0.5, 1);
				else if (bas > 0 && (haut == bas || haut == bas + 1) && haut + bas >= 4) g.tourner(0.5, 0.4, 0.5, 8, 1, F, 0, 5.8, -1, 0.8, 7, -1, 1.8, 7.3, -1, 2.8, 7, -1, 3.6, 5.8, -1);
			}
			case CHAPITEAU_SUSPENDU -> {
				chapiteau(g, 0.5, 0, 0.5, 1);
				g.tourner(0.5, -0.62, 0.5, 8, 1, P, 0, 0, -1, 0.5, 1.1, D, 2, 2.3, D, 4, 3.8, D, 5.4, 4.6, D, 5.8, 5.4, -1, 7, 5.6, -1, 7.6, 4.8, F, 8.6, 4.8, F, 9.4, 5.6, -1, 10.2, 5.4, -1);
			}
			case CLAUSTRA -> {
				for (int s = 0; s < 2; s++) if (s == 0 || !dr) {
					if (bas == 0) g.tourner(s, 0, 0.5, 8, 1, P, 0, 2.2, -1, 1.4, 2.2, -1, 2.4, 1.2, -1, 9, 1.2, -1, 9.8, 1.8, F, 11, 1.8, F, 11.8, 1.1, -1, 16, 1.1, -1);
					else g.tourner(s, 0, 0.5, 8, 1, P, 0, 1.1, -1, 16, 1.1, -1);
				}
				if (haut == 0) {
					baguette(g, ogive(0, 1, 0.04, 0.95, 5), 2.2, 4, 0.5, P, false);
					redents(g, 0.04, 0.82, true, 0.5);
				}
			}
			case FRISE_CERCLES -> {
				g.balayer(ligne(0, 0, 1, 0), px(0, -1.6, 0, 1.6, 1, 1.6, 1.6, 0.8, 1.6, -0.8, 1, -1.6), P, false, true, p);
				g.balayer(ligne(0, 13 / 16.0, 1, 13 / 16.0), px(0, -1.6, 0, 1.6, 1, 2.6, 3, 2.6, 3, -2.6, 1, -2.6), P, false, true, p);
				for (int i = 0; i < 2; i++) baguette(g, arc(0.25 + i * 0.5, 7.3 / 16, 0.29, 0.31, 0, 2 * Math.PI, 12), 1.5, 3, 0.5, F, true);
			}
			case CRETE -> {
				g.balayer(ligne(0, 0, 1, 0), px(0, -1.6, 0, 1.6, 1.6, 1.6, 2.2, 0.8, 2.2, -0.8, 1.6, -1.6), P, false, true, p);
				baguette(g, ogive(0, 1, 0.12, 0.62, 5), 1.6, 2.4, 0.5, P, false);
				for (int s = 0; s < 2; s++) if (s == 0 || !dr) epi(g, s, 0.1, 0.85);
				g.tourner(0.5, 0.55, 0.5, 4, 1, F, 0, 0.8, -1, 2.7, 0.8, -1, 3.4, 1.8, -1, 4.6, 0.8, -1, 7.2, 0, -1);
			}
			case EPIS -> {
				g.balayer(ligne(0, 5 / 16.0, 1, 5 / 16.0), px(0, -1, 0, 1, 0.6, 1.6, 2.4, 1.6, 3, 1, 3, -1, 2.4, -1.6, 0.6, -1.6), P, false, true, p);
				g.boite(0.4, 0, 0.4, 0.6, 9 / 16.0, 0.6, P);
				epi(g, 0.5, 8.6 / 16, 0.95);
			}
			case POUTRE -> g.balayer(ligne(0, 0.5, 1, 0.5), BOIS, P, false, true, p);
			case POTEAU -> {
				g.balayer(ligne(0.5, 0, 0.5, 1), BOIS, P, false, true, p);
				if (bas == 0) g.tourner(0.5, 0, 0.5, 4, 1, P, 0, 6.7, -1, 8, 6.7, -1, 9.6, 5, -1);
			}
			case COLLIER -> {
				g.tourner(0.5, 0, 0.5, 4, 1, P, 0, 0, -1, 0, 5, -1, 0.6, 7.6, -1, 2, 7.6, -1, 3, 6.2, -1, 12, 6.2, -1, 13, 7.6, -1, 14.6, 8.2, -1, 16, 8.2, -1, 16, 0, -1);
				for (int s = 0; s < 4; s++) {
					Geo q = g.at(0.5, 0, 0.5, s, false, 1);
					q.balayer(ligne(0, 4.6 / 16, 2.6 / 16, 7.5 / 16, 0, 10.4 / 16, -2.6 / 16, 7.5 / 16, 0, 4.6 / 16), new double[][] {{-0.03, 0}, {0, 0.05}, {0.03, 0}}, new int[] {F, F, -1}, true, false, (x, y, w) -> v(x, y, 6.2 / 16 + w));
				}
			}
			case CULOT -> culot(g, 0.5, 0, 0.5, 1);
			case ECHARPE -> g.balayer(ligne(0, 0, 1, 1), px(-3.5, -2.4, -3.5, 2.4, -2.4, 3.5, 2.4, 3.5, 3.5, 2.4, 3.5, -2.4, 2.4, -3.5, -2.4, -3.5), P, false, true, p);
			case CADRE -> {
				Geo q = g;
				q.cadre(0, 0, 1, 1, 0, ga, dr, ha, ba, D, 0, 0, P, 0, 1.4, P, 0.8, 2.6, P, 2.2, 2.6, P, 3.2, 1.2, P, 3.8, 1.8, F, 4.4, 0.8, F);
			}
			case MIROIR -> {
				double cx = 0.5, cy = 0.5;
				List<double[]> e = arc(cx, cy, 0.68, 0.95, 0, 2 * Math.PI, 24);
				for (int i = 0; i < 24; i++) g.quad(v(cx, cy, 0.06), v(e.get(i)[0], e.get(i)[1], 0.06), v(e.get(i + 1)[0], e.get(i + 1)[1], 0.06), v(cx, cy, 0.06), D, v(0, 0, 1));
				g.balayer(e, px(-3, 0, -3, 2, -2, 3.4, -0.8, 3.4, 0, 2, 0.8, 1.4, 0.8, 0), new int[] {P, P, P, F, P, F, -1}, true, false, (x, y, w) -> v(x, y, w));
				for (int s = -1; s < 2; s += 2) {
					for (int k = -1; k < 2; k += 2) nervure(g, bezier(6, cx, cy + s * 1.0, cx + k * 0.1, cy + s * 1.38, cx + k * 0.48, cy + s * 1.33, cx + k * 0.4, cy + s * 1.06), 2.2, 3, 0, P);
					g.tourner(cx, cy + s * 1.1 - 0.12, 0.1, 8, 1, F, 0, 0, -1, 1.9, 1.9, -1, 4.4, 0, -1);
				}
			}
			default -> {
			}
		}
	}

	private static void epi(Geo g, double x, double y, double k) {
		g.tourner(x, y, 0.5, 8, k, P, 0, 1.9, -1, 4, 1.9, -1, 4.5, 2.5, -1, 5.4, 2.5, -1, 5.8, 1.3, F, 6.6, 1, F, 8, 2.1, F, 9.6, 2.3, F, 11, 1.6, F, 11.6, 0.8, F, 12.4, 1.3, F, 13.2, 1.1, F, 15, 0, F);
	}

	/** Cle de cache pour un voisinage. */
	public static String cle(Piece p, int[] a) {
		return p.id + Arrays.toString(a);
	}
}
