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
	/** Matieres : principale, fond, filet, vitre, plomb, ombre (la principale assombrie). DESSOUS s'ajoute quand la matiere est celle du bloc du dessous. MUR_HAUT et MUR_BAS : le bloc ordinaire au-dessus ou au-dessous. */
	public static final int P = 0, D = 1, F = 2, V = 3, L = 4, S = 5, DESSOUS = 8, MUR_HAUT = 16, MUR_BAS = 17;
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
				List<Geo.Face> r = GRANDS.computeIfAbsent(piece.id + l, k -> {
					Geo q = new Geo();
					arcs(q, piece, l, h);
					return q.decouper(l, h, 1, false);
				})[a[1] + l * a[2]];
				return a.length > 3 && a[3] == 1 ? appliquer(r) : r;
			}
			case RAMPE -> rampe(g, a, piece == Piece.BALUSTRADE);
			case SOL -> {
				if (piece == Piece.PLAFOND_CAISSONS) {
					for (int k = 0; k < 4; k++) cote(g, k).plan(0, 0, 1, 1, 0, P);
					g.sol(0, 0, 1, 1, 1, P, true);
					int i = a[0], k = a[1];
					g.dessous().cadre(0, 0, 1, 1, 0, i > 0, i < 2, k < 2, k > 0, D, 0, 3.4, P, 0.7, 3.4, S, 0.7, 4.4, S, 1.5, 4.4, P, 1.5, 3.6, S, 2.1, 3.6, S, 2.1, 4.4, S, 3, 4.4, P, 3, 2.6, P, 3.6, 2.6, P, 4.8, 1, P, 5.4, 1, P, 5.4, 0, S);
					if (i == 0 && k == 0) {
						g.boite(-0.24, -5.6 / 16, -0.24, 0.24, 0, 0.24, P);
						g.tourner(0, -9.2 / 16, 0, 8, 1, P, 0, 0, -1, 0.6, 1.3, -1, 1.6, 2, F, 2.6, 1.7, F, 3, 2.9, -1, 3.6, 2.9, -1);
					}
					return g.faces;
				}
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
			default -> {
				libre(g, piece, a);
				if (a.length > 6 && a[6] == 1) return appliquer(g.faces);
			}
		}
		return g.faces;
	}

	/** Recule d'un demi-bloc : l'arriere entre dans le mur, on ne garde que ce qui en sort. */
	private static List<Geo.Face> appliquer(List<Geo.Face> l) {
		List<Geo.Face> r = new java.util.ArrayList<>();
		for (Geo.Face f : l) {
			boolean devant = false;
			Geo.Face n = new Geo.Face();
			n.p = new double[4][];
			for (int i = 0; i < 4; i++) {
				n.p[i] = v(f.p[i][0], f.p[i][1], f.p[i][2] - 0.5);
				devant |= n.p[i][2] > 1e-4;
			}
			n.uv = f.uv;
			n.m = f.m;
			n.nuance = f.nuance;
			if (devant) r.add(n);
		}
		return r;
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
				g.quad(v(s, y + a[0], 0), v(s, y + a[0], a[1]), v(s, y + b[0], b[1]), v(s, y + b[0], 0), P, v((s == 0 ? -1 : 1) * (a[1] + b[1] < 0 ? -1 : 1), 0, 0));
			}
		}
	}

	private static int[] matieres(int n, int... filets) {
		int[] m = Geo.uni(P, n);
		for (int f : filets) m[f] = F;
		return m;
	}

	private static void mur(Geo g, Piece piece, int[] a) {
		if (a[0] > 15) {
			rampant(g, piece, a);
			return;
		}
		g.sol(0, 0, 1, 1, 0, P, false);
		g.sol(0, 0, 1, 1, 1, P, true);
		for (int s = 0; s < 4; s++) {
			Geo q = cote(g, s);
			if ((a[0] >> s & 1) == 0) q.plan(0, 0, 1, 1, 0, P);
			else face(q, piece, a, 1 + s * COTE);
		}
	}

	/**
	 * Mur qui suit un escalier montant vers l'est. Chaque rang est un parallelogramme a cheval sur deux blocs :
	 * le bloc montre le haut-gauche de son rang et le bas-droite du rang du dessous.
	 * a : 16 + cotes, dessus (0 autre piece, 1 libre, 2 incline, 3 mur ordinaire), piece du dessous ou -1, cotes du dessous, bout libre, puis les cases du rang et du rang du dessous pour le sud et le nord.
	 */
	private static void rampant(Geo g, Piece piece, int[] a) {
		g.sol(0, 0, 1, 1, 0, P, false);
		cote(g, 1).plan(0, 0, 1, 1, 0, P);
		cote(g, 3).plan(0, 0, 1, 1, 0, P);
		if (a[1] == 1) {
			g.quad(v(0, 1, 0), v(1, 2, 0), v(1, 2, 1), v(0, 1, 1), P, v(-1, 1, 0));
			if (a[4] == 1) cote(g, 1).plan(0, 1, 1, 2, 0, P);
		} else g.sol(0, 0, 1, 1, 1, P, true);
		for (int s = 0; s < 4; s += 2) {
			double k = s == 0 ? 1 : -1, bas = k > 0 ? 0 : 1, haut = 1 - bas;
			Geo q = cote(g, s);
			boolean decore = (a[0] >> s & 1) == 1;
			int o = 5 + s * COTE;
			if (decore && a[1] == 3) {
				// le dernier rang passe devant le mur ordinaire : il est tout entier en saillie
				double e = 1.25 / 16, y0 = k > 0 ? 0 : 1, y1 = 1 - y0;
				List<Geo.Face>[] r = rang(s, k, piece, a, o, e);
				copier(g, r[0], 0, 0);
				copier(g, r[1], 1, 0);
				for (int h = 0; h < 2; h++) q.quad(v(0, y0 + h, 0), v(1, y1 + h, 0), v(1, y1 + h, e), v(0, y0 + h, e), P, v(0, h == 0 ? -1 : 1, 0));
				for (int x = 0; x < 2; x++) if (a[o + x] == 0) q.quad(v(x, x == 0 ? y0 : y1, 0), v(x, x == 0 ? y0 : y1, e), v(x, (x == 0 ? y0 : y1) + 1, e), v(x, (x == 0 ? y0 : y1) + 1, 0), P, v(x == 0 ? -1 : 1, 0, 0));
			} else if (decore && a[1] > 0) {
				List<Geo.Face>[] r = rang(s, k, piece, a, o, 0);
				copier(g, r[0], 0, 0);
				if (a[1] == 1) copier(g, r[1], 1, 0);
			} else {
				q.quad(v(bas, 0, 0), v(haut, 1, 0), v(bas, 1, 0), v(bas, 1, 0), a[1] == 0 || a[1] == 3 ? MUR_HAUT : P, v(0, 0, 1));
				if (a[1] == 1) q.quad(v(bas, 1, 0), v(haut, 1, 0), v(haut, 2, 0), v(haut, 2, 0), P, v(0, 0, 1));
			}
			if (a[2] >= 0 && (a[3] >> s & 1) == 1) copier(g, rang(s, k, Piece.values()[a[2]], a, o + COTE, 0)[1], 0, DESSOUS);
			else q.quad(v(bas, 0, 0), v(haut, 0, 0), v(haut, 1, 0), v(haut, 1, 0), a[2] < 0 ? MUR_BAS : P, v(0, 0, 1));
		}
	}

	private static List<Geo.Face>[] rang(int s, double k, Piece piece, int[] a, int o, double saillie) {
		Geo n = new Geo();
		face(cote(n, s).at(0, 0, saillie).pente(k), piece, a, o);
		return n.decouper(1, 2, 1, false);
	}

	private static void copier(Geo g, List<Geo.Face> l, double dy, int dm) {
		for (Geo.Face f : l) {
			for (double[] p : f.p) p[1] += dy;
			f.m += dm;
			g.faces.add(f);
		}
	}

	/** Bandes horizontales superposees. l : hauteur, saillie, matiere de la bande qui finit la, en pixels. */
	private static void bandes(Geo g, boolean ga, boolean dr, boolean cg, boolean cd, double... l) {
		int n = l.length / 3;
		double[][] p = new double[n][];
		int[] m = new int[n];
		for (int i = 0; i < n; i++) {
			p[i] = new double[] {l[3 * i] / 16, l[3 * i + 1] / 16};
			if (i > 0) m[i - 1] = (int) l[3 * i + 2];
		}
		moulure(g, p, m, 0, ga, dr, cg, cd);
	}

	/** Nervure fine, avec son ombre de chaque cote. */
	private static void cote2(Geo g, List<double[]> c, double l, double h, double z) {
		double e = l / 2 - 0.1, w = 0.12;
		g.balayer(c, px(-e - 0.35, w, -e, w, e, w, e + 0.35, w), new int[] {S, P, S, -1}, false, false, (x, y, q) -> v(x, y, z + q));
	}

	/** Deux blocs de haut : tete trilobee, puis bulbe qui s'entrelace avec ses voisins. */
	private static void teteGothique(Geo g) {
		double yo = 0.05, t = 1.85;
		for (int s = 0; s < 2; s++) {
			Geo q = g.at(s, 0, 0, 0, s == 1, 1);
			cote2(q, bezier(7, 0, yo, 0, yo + 0.42, 0.2, yo + 0.62, 0.5, yo + 0.86), 1.5, 1.6, 0);
			cote2(q, bezier(5, 0.03, yo + 0.02, 0.06, yo + 0.26, 0.2, yo + 0.34, 0.3, yo + 0.28), 0.9, 1.1, 0.002);
			cote2(q, bezier(5, 0.3, yo + 0.28, 0.2, yo + 0.46, 0.34, yo + 0.62, 0.5, yo + 0.66), 0.9, 1.1, 0.002);
			cote2(q, bezier(7, 0.5, yo + 0.86, 0.38, yo + 1.02, 0, yo + 1.04, 0, yo + 1.32), 1.3, 1.5, 0.004);
			cote2(q, bezier(7, 0, yo + 1.32, 0, yo + 1.58, 0.38, yo + 1.6, 0.5, t), 1.3, 1.5, 0.004);
		}
		for (int i = 0; i < 2; i++) {
			double y = yo + (i == 0 ? 0.99 : 1.34), k = i == 0 ? 0.06 : 0.1;
			double[] c = v(0.5, y, 0.004), a = v(0.5 - k, y, 0.003), b = v(0.5, y - k * 1.3, 0.003), d = v(0.5 + k, y, 0.003), e = v(0.5, y + k * 1.3, 0.003);
			g.quad(a, b, c, c, F, v(-1, -1, 1));
			g.quad(b, d, c, c, F, v(1, -1, 1));
			g.quad(d, e, c, c, F, v(1, 1, 1));
			g.quad(e, a, c, c, F, v(-1, 1, 1));
		}
	}

	private static double[] v2(double x, double y) {
		return new double[] {x, y};
	}

	private static final double CREUX = 1.3 / 16;

	private static void entrelacs(Geo g, double k) {
		double yo = 0.05;
		List<List<double[]>> l = new java.util.ArrayList<>();
		double[] e = new double[10];
		for (int s = 0; s < 2; s++) {
			List<List<double[]>> m = List.of(bezier(10, 0, yo * k, 0, (yo + 0.42) * k, 0.2, (yo + 0.62) * k, 0.5, (yo + 0.86) * k),
					bezier(8, 0.5, (yo + 0.86) * k, 0.38, (yo + 1.02) * k, 0, (yo + 1.04) * k, 0, (yo + 1.32) * k), bezier(8, 0, (yo + 1.32) * k, 0, (yo + 1.58) * k, 0.38, (yo + 1.6) * k, 0.5, 1.87 * k),
					bezier(7, 0.04, yo * k, 0.07, (yo + 0.28) * k, 0.19, (yo + 0.36) * k, 0.3, (yo + 0.28) * k), bezier(8, 0.3, (yo + 0.28) * k, 0.19, (yo + 0.48) * k, 0.33, (yo + 0.62) * k, 0.5, (yo + 0.66) * k));
			for (int i = 0; i < 5; i++) {
				e[l.size()] = i < 3 ? 1.35 : 0.85;
				List<double[]> c = new java.util.ArrayList<>();
				for (double[] p : m.get(i)) c.add(v2(s == 0 ? p[0] : 1 - p[0], p[1]));
				l.add(c);
			}
		}
		sculpter(g, l, e);
		double y = (yo + 1.32) * k, r = 0.115 * k, q = r * 1.35;
		for (int i = 0; i < 3; i++) {
			double t = 1.6 - 0.2 * i, z = -CREUX + 0.003 + i * 0.001;
			g.nuance = new float[] {0.8f, 0.62f, 0.46f}[i];
			g.quad(v(0.5, y - q * t - 0.03, z), v(0.5 + r * t, y - 0.03, z), v(0.5, y + q * t - 0.03, z), v(0.5 - r * t, y - 0.03, z), D, v(0, 0, 1));
		}
		double[] c = v(0.5, y, -0.01), a = v(0.5 - r, y, -CREUX + 0.008), b = v(0.5, y - q, -CREUX + 0.008), d = v(0.5 + r, y, -CREUX + 0.008), h = v(0.5, y + q, -CREUX + 0.008);
		float[] n = {0.72f, 0.85f, 1.2f, 1.08f};
		double[][] o = {a, b, d, h, a};
		for (int i = 0; i < 4; i++) {
			g.nuance = n[i];
			g.quad(o[i], o[i + 1], c, c, F, v(0, 0, 1));
		}
		g.nuance = 1;
	}

	/** Nervures laissees en reserve : ombre degradee au fond, flanc sombre, arete chanfreinee claire en haut et sombre en bas. e : demi-largeurs en pixels. */
	private static void sculpter(Geo g, List<List<double[]>> l, double[] e) {
		double[] o = {2.7, 2.0, 1.3, 0.7};
		float[] n = {0.86f, 0.72f, 0.57f, 0.42f};
		for (int k = 0; k < 4; k++) for (int i = 0; i < l.size(); i++) ruban(g, l.get(i), -(e[i] + o[k]) / 16, (e[i] + o[k]) / 16, -CREUX + 0.002 + k * 0.001 + i * 0.00006, -CREUX + 0.002 + k * 0.001 + i * 0.00006, D, n[k], 0, -0.55 / 16);
		for (int i = 0; i < l.size(); i++) for (int s = -1; s < 2; s += 2) {
			double a = e[i] / 16, b = Math.max(0, e[i] - 0.65) / 16, z = i * 0.0001;
			ruban(g, l.get(i), s * a, s * a, -CREUX, -0.4 / 16, P, 0.46f, 0.12, 0);
			ruban(g, l.get(i), s * a, s * b, -0.4 / 16 + z, z, P, 0.98f, 0.30 * s, 0);
		}
		for (int i = 0; i < l.size(); i++) ruban(g, l.get(i), -Math.max(0, e[i] - 0.65) / 16, Math.max(0, e[i] - 0.65) / 16, i * 0.0001, i * 0.0001, P, 1.02f, 0, 0);
	}

	/** Bande le long d'une courbe, entre deux ecarts. haut : combien la clarte suit la pente, lumiere venant du dessus. */
	private static void ruban(Geo g, List<double[]> c, double a, double b, double za, double zb, int m, float n, double haut, double dy) {
		int t = c.size();
		double[][] w = new double[t][];
		for (int i = 0; i < t; i++) {
			double[] p = c.get(i), av = i > 0 ? c.get(i - 1) : p, ap = i < t - 1 ? c.get(i + 1) : p;
			double la = Math.max(1e-9, Geo.dist(p, av)), lb = Math.max(1e-9, Geo.dist(ap, p)), nx = 0, ny = 0;
			if (i > 0) {
				nx -= (p[1] - av[1]) / la;
				ny += (p[0] - av[0]) / la;
			}
			if (i < t - 1) {
				nx -= (ap[1] - p[1]) / lb;
				ny += (ap[0] - p[0]) / lb;
			}
			double q = Math.hypot(nx, ny);
			w[i] = v2(nx / q, ny / q);
		}
		for (int i = 0; i + 1 < t; i++) {
			double[] p = c.get(i), q = c.get(i + 1);
			g.nuance = (float) Math.max(0.3, n + haut * (w[i][1] + w[i + 1][1]) / 2);
			double s = Math.signum(a + b);
			g.quad(v(p[0] + w[i][0] * a, p[1] + w[i][1] * a + dy, za), v(q[0] + w[i + 1][0] * a, q[1] + w[i + 1][1] * a + dy, za), v(q[0] + w[i + 1][0] * b, q[1] + w[i + 1][1] * b + dy, zb), v(p[0] + w[i][0] * b, p[1] + w[i][1] * b + dy, zb), m, a == b ? v(w[i][0] * s, w[i][1] * s, 0) : v(0, 0, 1));
		}
		g.nuance = 1;
	}

	/** Lancettes trilobees, amandes et larmes. k : hauteur de la tete. */
	private static void ajours(Geo g, double bas, double k, boolean ga, boolean dr) {
		ajour(g, symetrie(k, List.of(new double[] {0.11, bas / k, 0.11, 0.1, 0.11, 0.18, 0.11, 0.24}, new double[] {0.11, 0.24, 0.07, 0.38, 0.13, 0.52, 0.26, 0.47}, new double[] {0.26, 0.47, 0.13, 0.66, 0.35, 0.78, 0.5, 0.95})));
		ajour(g, symetrie(k, List.of(new double[] {0.5, 1.04, 0.38, 1.17, 0.07, 1.16, 0.07, 1.42}, new double[] {0.07, 1.42, 0.07, 1.64, 0.38, 1.66, 0.5, 1.81})));
		double z = 0.016, y = 1.42 * k;
		g.quad(v(0.5, y - 0.15 * k, z), v(0.59, y, z), v(0.5, y + 0.15 * k, z), v(0.41, y, z), F, v(0, 0, 1));
		for (int s = 0; s < 2; s++) if (s == 0 ? ga : dr) {
			Geo q = g.at(s, 0, 0, 0, s == 1, 1);
			for (double[] c : new double[][] {{0.62, 0.95, 1.19, 0.19}, {1.62, 1.80, 1.86, 0.2}}) {
				List<double[]> o = new java.util.ArrayList<>(bezier(6, 0, c[0] * k, c[3] * 0.25, (c[0] * 0.6 + c[1] * 0.4) * k, c[3], (c[0] * 0.3 + c[1] * 0.7) * k, c[3], c[1] * k)), h = bezier(5, c[3], c[1] * k, c[3], (c[1] * 0.45 + c[2] * 0.55) * k, c[3] * 0.3, (c[1] * 0.3 + c[2] * 0.7) * k, 0, c[2] * k);
				o.addAll(h.subList(1, h.size()));
				ajour(q, o);
			}
		}
	}

	/** Contour ferme a partir de sa moitie gauche, de bas en haut. */
	private static List<double[]> symetrie(double k, List<double[]> moitie) {
		List<double[]> g = new java.util.ArrayList<>(), r = new java.util.ArrayList<>();
		for (double[] b : moitie) for (int i = g.isEmpty() ? 0 : 1; i <= 6; i++) {
			double t = i / 6.0, u = 1 - t;
			g.add(v2(u * u * u * b[0] + 3 * u * u * t * b[2] + 3 * u * t * t * b[4] + t * t * t * b[6], k * (u * u * u * b[1] + 3 * u * u * t * b[3] + 3 * u * t * t * b[5] + t * t * t * b[7])));
		}
		for (double[] p : g) r.add(v2(1 - p[0], p[1]));
		for (int i = g.size() - 1; i >= 0; i--) if (Math.abs(g.get(i)[0] - 0.5) > 1e-6) r.add(g.get(i));
		return r;
	}

	/** Un ajour dessine a plat : ombre, fil clair, fond. */
	private static void ajour(Geo g, List<double[]> c) {
		polygone(g, c, 0.004, S);
		g.nuance = 1.14f;
		polygone(g, retrait(c, 1.3 / 16), 0.008, P);
		g.nuance = 1;
		polygone(g, retrait(c, 1.9 / 16), 0.012, D);
	}

	private static double aire(List<double[]> c) {
		double a = 0;
		for (int i = 0; i < c.size(); i++) {
			double[] p = c.get(i), q = c.get((i + 1) % c.size());
			a += p[0] * q[1] - q[0] * p[1];
		}
		return a / 2;
	}

	private static List<double[]> retrait(List<double[]> c, double e) {
		List<double[]> r = new java.util.ArrayList<>();
		int n = c.size();
		double s = Math.signum(aire(c));
		for (int i = 0; i < n; i++) {
			double[] a = c.get((i + n - 1) % n), p = c.get(i), b = c.get((i + 1) % n);
			double la = Math.hypot(p[0] - a[0], p[1] - a[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]);
			double nx = -(p[1] - a[1]) / la, ny = (p[0] - a[0]) / la, mx = -(b[1] - p[1]) / lb, my = (b[0] - p[0]) / lb, q = Math.max(0.4, 1 + nx * mx + ny * my);
			r.add(v2(p[0] + s * e * (nx + mx) / q, p[1] + s * e * (ny + my) / q));
		}
		return r;
	}

	/** Polygone quelconque, coupe en triangles. */
	private static void polygone(Geo g, List<double[]> c, double z, int m) {
		List<double[]> p = new java.util.ArrayList<>(c);
		if (aire(p) < 0) java.util.Collections.reverse(p);
		for (int garde = 0; p.size() > 2 && garde < 400; garde++) {
			int n = p.size();
			for (int i = 0; i < n; i++) {
				double[] a = p.get((i + n - 1) % n), b = p.get(i), d = p.get((i + 1) % n);
				if (tri(a, b, d) <= 1e-12 && n > 3) continue;
				boolean libre = true;
				for (double[] q : p) if (q != a && q != b && q != d && tri(a, b, q) > 1e-12 && tri(b, d, q) > 1e-12 && tri(d, a, q) > 1e-12) libre = false;
				if (!libre) continue;
				g.quad(v(a[0], a[1], z), v(b[0], b[1], z), v(d[0], d[1], z), v(d[0], d[1], z), m, v(0, 0, 1));
				p.remove(i);
				break;
			}
		}
	}

	private static double tri(double[] a, double[] b, double[] c) {
		return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
	}

	private static void face(Geo g, Piece piece, int[] t, int o) {
		boolean ga = t[o] == 1, dr = t[o + 1] == 1, ha = t[o + 2] == 1, ba = t[o + 3] == 1, cg = t[o + 6] == 1, cd = t[o + 7] == 1;
		int haut = t[o + 4], bas = t[o + 5], ix = t[o + 8], iy = t[o + 9], l = t[o + 10], h = t[o + 11];
		boolean etroit = !ga && !dr || !ha && !ba;
		switch (piece) {
			case PANNEAU -> {
				double e = etroit ? 1.7 : 2.5, k = etroit ? 0.8 : 1;
				g.cadre(0, 0, 1, 1, 0, ga, dr, ha, ba, D, 0, 0, P, e, 0, P, e + 0.1, 0.6, F, e + 0.8, 0.6, F, e + 0.9, -0.9, S, e + 1.5, -0.9, S, e + 1.5, -0.1, S, e + 1.5 + 3.1 * k, -0.6, P, e + 1.5 + 3.1 * k, -1.2, S, e + 2.1 + 3.1 * k, -1.2, S, e + 2.1 + 3.1 * k, -0.5, S);
			}
			case INCRUSTE -> {
				double e = etroit ? 2 : 3;
				g.cadre(0, 0, 1, 1, 0, ga, dr, ha, ba, D, 0, 0, P, e, 0, P, e + 0.8, 0, S);
				// filets qui se croisent aux angles
				double a = (e + 1.7) / 16, b = a + 0.5 / 16, c = (e + 0.4) / 16, x0 = ga ? 0 : c, x1 = dr ? 1 : 1 - c, y0 = ba ? 0 : c, y1 = ha ? 1 : 1 - c, z = 0.008;
				if (!ga) g.plan(a, y0, b, y1, z, F);
				if (!dr) g.plan(1 - b, y0, 1 - a, y1, z, F);
				if (!ba) g.plan(x0, a, x1, b, z + 0.003, F);
				if (!ha) g.plan(x0, 1 - b, x1, 1 - a, z + 0.003, F);
			}
			case LAMBRIS -> {
				g.cadre(0, ba ? 0 : 1 / 16.0, 1, ha ? 1 : 14.8 / 16, 0, false, false, ha, ba, D, 0, 0, P, 2, 0, P, 2, -0.6, S, 2.5, -0.6, P, 2.5, -2, S, 3.5, -2, S, 3.5, -1.3, P, 4.5, -1.3, P, 4.5, -0.4, P);
				boolean g0 = ix == 1, d0 = iy == 1;
				if (!ha) bandes(g, g0, d0, cg, cd, 13.7, 0, P, 14, 0.8, P, 14.4, 0.8, F, 14.6, 0.4, S, 15, 1.4, P, 15.7, 1.5, P, 16, 1.1, P, 16, 0, P);
				if (!ba) bandes(g, g0, d0, cg, cd, 0, 0, P, 0, 1.4, P, 2.2, 1.4, P, 2.6, 0.9, F, 3, 0.5, P, 3.2, 0, S);
			}
			case ENCADRE -> g.cadre(0, 0, 1, 1, 0, ga, dr, ha, ba, D, 0, 0, F, 0, 1, F, 1.25, 1, F, 1.25, 0.6, F, 2, 0.6, F, 2, 0, F, 3, 0, P, 3, 0.25, F, 3.5, 0.25, F, 3.5, 0, F);
			case PLINTHE -> bandes(g, ga, dr, cg, cd, 0, 0, P, 0, 1.4, P, 8, 1.4, P, 8.4, 1, P, 8.6, 1, F, 9.4, 1, F, 9.6, 0.4, P, 11, 0, P, 11.2, -0.6, S, 12, -0.6, S, 12, 0, S, 16, 0, P);
			case CIMAISE -> bandes(g, ga, dr, cg, cd, 0, 0, P, 1.4, 0, P, 1.4, -0.7, S, 2.2, -0.7, S, 2.2, 0.3, S, 2.4, 0.8, F, 3.1, 0.8, F, 3.4, 0.2, F, 4.2, -0.3, P, 10.6, -0.3, D, 11, 0.4, P, 11.2, 0.9, F, 11.9, 0.9, F, 12.2, 0.5, F, 13.2, 1.5, P, 15.2, 1.5, P, 16, 0.8, P, 16, 0, P);
			case CORNICHE -> {
				bandes(g, ga, dr, cg, cd, 0, 0, P, 1.6, 0, P, 1.8, 0.6, F, 2.5, 0.6, F, 2.7, -0.4, S, 6.4, -0.4, D, 6.6, 0.8, P, 8, 1, P, 8.3, 1.4, F, 9, 1.4, F, 9.4, 1.2, P, 11.4, 2, P, 12.4, 2.4, P, 16, 2.4, P, 16, 0, P);
				for (int i = 0; i < 4; i++) g.boite((i + 0.25) / 4, 2.9 / 16, -0.3 / 16, (i + 0.75) / 4, 6.5 / 16, 0.9 / 16, P);
			}
			case PILASTRE -> pilastre(g, haut, bas);
			case GOTHIQUE -> {
				// le dessin d'origine, creuse dans le bois comme le lambris : rien ne depasse du mur
				g.plan(0, 0, 1, 1, -CREUX, D);
				boolean seul = haut + bas == 0;
				if (haut < 2) g.ajouter(GRANDS.computeIfAbsent("entrelacs" + seul, k -> {
					Geo n = new Geo();
					// chaque bloc ne garde que ce qui tombe chez lui
					Geo c = new Geo();
					entrelacs(c.at(1, 0, 0), seul ? 0.46 : 1);
					return c.decouper(3, 2, 1, false);
				})[haut == 0 && !seul ? 4 : 1]);
				double y1 = haut == 0 && !seul ? 0 : haut < 2 ? 0.12 : 1;
				Geo c = new Geo(), n = c.at(1, 0, 0);
				if (y1 > 0) sculpter(n, List.of(ligne(0, 0, 0, y1), ligne(1, 0, 1, y1)), new double[] {1.9, 1.9});
				if (bas == 0) sculpter(n, List.of(ligne(-0.1, 1.8 / 16, 1.1, 1.8 / 16)), new double[] {1.8});
				g.ajouter(c.decouper(3, 1, 1, false)[1]);
				if (!ga) g.plan(0, 0, 1.4 / 16, 1, 0.0006, P);
				if (!dr) g.plan(1 - 1.4 / 16, 0, 1, 1, 0.0006, P);
				if (haut == 0) bandes(g, ga, dr, cg, cd, 13.7, 0, P, 14, 0.8, P, 14.4, 0.8, F, 14.6, 0.4, S, 15, 1.4, P, 15.7, 1.5, P, 16, 1.1, P, 16, 0, P);
				if (bas == 0) bandes(g, ga, dr, cg, cd, 0, 0, P, 0, 1.4, P, 2.2, 1.4, P, 2.6, 0.9, F, 3, 0.5, P, 3.2, 0, S);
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

	private static void pilastre(Geo g, int haut, int bas) {
		g.plan(0, 0, 1, 1, 0, P);
		double y0 = bas == 0 ? 10 / 16.0 : 0, y1 = haut == 0 ? bas == 0 ? 11.6 / 16 : 1 / 16.0 : 1;
		if (y1 > y0) g.balayer(ligne(0.5, y0, 0.5, y1), px(6, 0, 6, 1.4, 4.2, 1.4, 4.2, 1.1, 3.6, 1.1, 3.6, 0.5, 2.7, 0.5, 2.7, 1.2, 1.5, 1.2, 1.5, 0.5, 0.6, 0.5, 0.6, 1.2, -0.6, 1.2, -0.6, 0.5, -1.5, 0.5, -1.5, 1.2, -2.7, 1.2, -2.7, 0.5, -3.6, 0.5, -3.6, 1.1, -4.2, 1.1, -4.2, 1.4, -6, 1.4, -6, 0),
				new int[] {P, P, P, F, F, S, S, P, S, S, S, P, S, S, S, P, S, S, F, F, P, P, P, -1}, false, false, Geo.DROIT);
		if (bas == 0) ceinture(g, 0, 0, 7.6, 2.2, P, 7, 7.6, 2.2, P, 7, 7.2, 1.9, P, 7.8, 7.2, 1.9, F, 7.8, 6.8, 1.7, F, 10, 6.4, 1.5, P, 10, 6, 0, P);
		if (haut == 0) {
			if (bas > 0) {
				ceinture(g, 0, 1, 6, 0, P, 1, 6.6, 1.8, F, 1.8, 6.6, 1.8, F, 1.8, 6.4, 1.6, P);
				// cartouche carre et sa boule
				for (int s = -1; s < 2; s += 2) g.quad(v(0.5 + s * 0.4, 1.8 / 16, 0), v(0.5 + s * 0.4, 1.8 / 16, 0.1), v(0.5 + s * 0.4, 11.6 / 16, 0.1), v(0.5 + s * 0.4, 11.6 / 16, 0), P, v(s, 0, 0));
				g.cadre(0.1, 1.8 / 16, 0.9, 11.6 / 16, 0.1, false, false, false, false, D, 0, 0, P, 1.3, 0, P, 1.4, 0.5, F, 2.1, 0.5, F, 2.2, -0.5, S, 3, -0.5, S);
				for (int i = 0; i < 8; i++) {
					double a = i * Math.PI / 4, b = a + Math.PI / 4, y = 6.7 / 16;
					double[][] r = {{2, 1.1}, {1.4, 2.2}, {0, 2.6}};
					for (int e = 0; e < 2; e++) g.quad(v(0.5 + Math.cos(a) * r[e][0] / 16, y + Math.sin(a) * r[e][0] / 16, r[e][1] / 16), v(0.5 + Math.cos(b) * r[e][0] / 16, y + Math.sin(b) * r[e][0] / 16, r[e][1] / 16), v(0.5 + Math.cos(b) * r[e + 1][0] / 16, y + Math.sin(b) * r[e + 1][0] / 16, r[e + 1][1] / 16), v(0.5 + Math.cos(a) * r[e + 1][0] / 16, y + Math.sin(a) * r[e + 1][0] / 16, r[e + 1][1] / 16), F, v(Math.cos(a + 0.4), Math.sin(a + 0.4), 1));
				}
			}
			ceinture(g, 0, 11.6, 6.4, 0, P, 11.6, 6.8, 1.9, F, 12.4, 6.8, 1.9, F, 12.4, 7.6, 2.3, P, 16, 7.6, 2.3, P, 16, 7.6, 0, P);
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

	/** Demi-ellipse incrustee au ras du mur, avec sa bordure a double filet. */
	private static void demiLune(Geo g, int l, int h) {
		double e = 0.12, k = Math.min(1, Math.min(l / 3.0, h / 1.5));
		double[] retraits = {e, e + 0.05 * k, e + 0.14 * k, e + 0.18 * k, e + 0.26 * k};
		int[] m = {S, P, F, P};
		int n = Math.max(12, 8 + l * 2);
		List<double[]> avant = null;
		for (int r = 0; r < retraits.length; r++) {
			double t = retraits[r];
			List<double[]> o = arc(l / 2.0, t, l / 2.0 - t, h - 2 * t, Math.PI, 0, n);
			o.get(n)[1] = t;
			o.add(o.get(0));
			if (avant != null) for (int i = 0; i <= n; i++) {
				double[] a = avant.get(i), b = avant.get(i + 1), c = o.get(i + 1), d = o.get(i);
				g.quad(v(a[0], a[1], 0), v(b[0], b[1], 0), v(c[0], c[1], 0), v(d[0], d[1], 0), m[r - 1], v(0, 0, 1));
			} else for (int i = 0; i < n; i++) {
				double[] a = o.get(i), b = o.get(i + 1);
				g.quad(v(a[0], a[1], 0), v(b[0], b[1], 0), v(b[0], h, 0), v(a[0], h, 0), P, v(0, 0, 1));
			}
			avant = o;
		}
		double t = retraits[4];
		for (int i = 0; i < n; i++) {
			double[] a = avant.get(i), b = avant.get(i + 1);
			g.quad(v(a[0], t, 0), v(b[0], t, 0), v(b[0], b[1], 0), v(a[0], a[1], 0), D, v(0, 0, 1));
		}
		g.plan(0, 0, l, e, 0, P);
		g.plan(0, e, e, h, 0, P);
		g.plan(l - e, e, l, h, 0, P);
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
				if (Geo.STYLE == 2) {
					List<double[]> d = new java.util.ArrayList<>(bezier(9, 0, 0, 0, 0.2375 * l, 0.25 * l, 0.2875 * l, 0.3625 * l, 0.33 * l)), b = bezier(6, 0.3625 * l, 0.33 * l, 0.45 * l, 0.3625 * l, 0.485 * l, 0.40 * l, 0.5 * l, 0.47 * l);
					d.addAll(b.subList(1, b.size()));
					for (int i = d.size() - 2; i >= 0; i--) d.add(new double[] {l - d.get(i)[0], d.get(i)[1]});
					planche(g, d, l, Math.ceil(0.47 * l + 0.3), 5 / 16.0);
					return;
				}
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
				if (Geo.STYLE == 2) {
					// cinq lobes : on suit l'arc, les pointes descendent entre les lobes
					List<double[]> d = new java.util.ArrayList<>();
					int n = 5, q = 8;
					for (int i = 0; i <= n * q; i++) {
						double t = i / (double) (n * q), an = Math.PI * (1 - t), f = 1 - 0.13 * Math.pow(1 - Math.abs(Math.sin(Math.PI * t * n)), 1.6);
						if (i == 0 || i == n * q) f = 1;
						d.add(new double[] {c + Math.cos(an) * c * f, Math.sin(an) * hh * f});
					}
					planche(g, d, l, Math.ceil(hh + 0.25), 5 / 16.0);
					return;
				}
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
		if (Geo.STYLE == 2) {
			chapiteauCarre(g, x, y, z, k);
			return;
		}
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

	/** Fut carre cannele, a plat, comme le pilastre. */
	private static void futCarre(Geo g, double y0, double y1) {
		g.tourner(0.5, 0, 0.5, 8, 1, P, y0 * 16, 5, -1, y1 * 16, 5, -1);
		for (int s = 0; s < 4; s++) {
			Geo q = g.at(0.5, 0, 0.5, s, false, 1);
			for (int i = -1; i < 2; i++) q.plan(i * 1.9 / 16 - 0.55 / 16, y0, i * 1.9 / 16 + 0.55 / 16, y1, 4.78 / 16, S);
		}
	}

	/** Chapiteau menuise : gorge, corbeille evasee, cartouche sur chaque face, tablette. */
	private static void chapiteauCarre(Geo g, double x, double y, double z, double k) {
		g.tourner(x, y, z, 8, k, P, 0, 5.3, -1, 0.6, 6.2, F, 1.6, 6.2, F, 2.2, 5.6, -1, 2.8, 6, -1, 9.4, 6, -1, 10.4, 6.8, -1, 11.4, 8, -1, 12.2, 8.2, -1);
		for (int s = 0; s < 4; s++) g.at(x, y, z, s, false, k).cadre(-3.4 / 16, 3.2 / 16, 3.4 / 16, 9 / 16.0, 5.66 / 16, false, false, false, false, D, 0, 0, P, 0, 0.8, P, 1, 0.8, P, 1, 0.1, S, 1.5, 0.1, S);
		g.tourner(x, y, z, 4, k, P, 12.2, 8.4, -1, 12.8, 9, F, 13.4, 9, F, 13.4, 9.4, -1, 16, 9.4, -1, 16, 0, -1);
	}

	/** Planche decoupee pleine au-dessus d'une courbe, bordee d'un filet : l'arche fait corps avec le mur. */
	private static void planche(Geo g, List<double[]> c, double l, double h, double e) {
		double z0 = 0.5 - e / 2, z1 = 0.5 + e / 2;
		for (int i = 0; i + 1 < c.size(); i++) {
			double[] a = c.get(i), b = c.get(i + 1);
			g.quad(v(a[0], a[1], z0), v(b[0], b[1], z0), v(b[0], b[1], z1), v(a[0], a[1], z1), P, v(b[1] - a[1], a[0] - b[0], 0));
			if (Math.abs(a[0] - b[0]) < 1e-9) continue;
			for (int s = 0; s < 2; s++) g.quad(v(a[0], a[1], s == 0 ? z0 : z1), v(b[0], b[1], s == 0 ? z0 : z1), v(b[0], h, s == 0 ? z0 : z1), v(a[0], h, s == 0 ? z0 : z1), D, v(0, 0, s == 0 ? -1 : 1));
		}
		for (int s = 0; s < 2; s++) {
			double z = s == 0 ? z0 : z1, d = s == 0 ? -1 : 1;
			g.balayer(c, px(0.2, 0, 0.2, 1.1 * d, 1.9, 1.1 * d, 1.9, 0, 2.4, 0.1 * d, 2.4, 0.1 * d), new int[] {P, P, P, S, -1, -1}, false, false, (x, y, w) -> v(x, y, z + w));
		}
		g.boite(0, h - 2.4 / 16, z0 - 1.1 / 16, l, h, z1 + 1.1 / 16, P);
		for (int s = 0; s < 2; s++) g.boite(s == 0 ? 0 : l - 1.8 / 16, c.get(0)[1], z0 - 1.1 / 16, s == 0 ? 1.8 / 16 : l, h, z1 + 1.1 / 16, P);
	}

	private static void futs(Geo g, double y0, double y1) {
		if (Geo.STYLE == 2) {
			futCarre(g, y0, y1);
			return;
		}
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
		if (Geo.STYLE == 2) g.tourner(x, t, z, 4, 1, P, 0, 4.6, -1, 0.8, 4.6, -1, 1.2, 3.8, F, 2, 3.8, F, 2.3, 5, -1, 3.4, 5, -1, 6.6, 0, -1);
		else if (boule) g.tourner(x, t, z, 10, 1, P, 0, 3.6, -1, 1, 3.4, F, 1.4, 2.2, F, 2.2, 2.4, F, 3.2, 3.7, -1, 5, 4.6, -1, 7.4, 4.6, -1, 9.4, 3.6, -1, 10.7, 2, -1, 11.2, 0, -1);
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
				if (bas == 0 && haut > 0) g.tourner(0.5, 0, 0.5, 8, 1, P, 0, 8.6, -1, 7.4, 8.6, -1, 8, 8, -1, 8.6, 7.6, -1, 9.4, 7.6, -1, 9.8, 6.8, -1, 11, 6.6, -1, 12, 6, -1, 14.5, 5.4, -1);
				if (haut == 0) chapiteau(g, 0.5, 0, 0.5, 1);
				else if (haut == 2 && bas > 2) g.tourner(0.5, bas == 3 ? 0.66 : 0.845, 0.5, 8, 1, F, 0, 5.8, -1, 0.6, 6.7, -1, 1.4, 6.9, -1, 2, 6.7, -1, 2.5, 5.8, -1);
				else if (bas > 0 && (haut == bas || haut == bas + 1) && haut + bas >= 4) g.tourner(0.5, 0.4, 0.5, 8, 1, F, 0, 5.8, -1, 0.8, 7, -1, 1.8, 7.3, -1, 2.8, 7, -1, 3.6, 5.8, -1);
			}
			case CHAPITEAU -> chapiteau(g, 0.5, 0, 0.5, 1);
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
				g.balayer(ligne(ga ? 0 : 0.5, 5 / 16.0, dr ? 1 : 0.5, 5 / 16.0), px(0, -1, 0, 1, 0.6, 1.6, 2.4, 1.6, 3, 1, 3, -1, 2.4, -1.6, 0.6, -1.6), P, false, true, p);
				// un poteau plus fort a chaque bout
				if (ga && dr) {
					g.boite(0.4, 0, 0.4, 0.6, 9 / 16.0, 0.6, P);
					epi(g, 0.5, 8.6 / 16, 0.95);
				} else {
					g.tourner(0.5, 0, 0.5, 4, 1, P, 0, 3.6, -1, 1.6, 3.6, -1, 2.2, 2.8, F, 11, 2.8, -1, 11.6, 3.6, F, 13, 3.6, -1, 13.6, 2.4, -1, 14, 0, -1);
					epi(g, 0.5, 13.4 / 16, 1.1);
				}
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
