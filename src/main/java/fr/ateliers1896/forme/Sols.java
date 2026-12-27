package fr.ateliers1896.forme;

import static fr.ateliers1896.forme.Atelier.D;
import static fr.ateliers1896.forme.Atelier.F;
import static fr.ateliers1896.forme.Atelier.P;
import static fr.ateliers1896.forme.Geo.v;

import java.util.Random;

/** Dallages et marqueteries. P : dalles claires, D : dalles foncees, F : joints et filets. */
final class Sols {
	/** Largeur d'un joint ; les dalles depassent a peine du fond, pour ne jamais ouvrir de fente au bord. */
	private static final double J = 0.03, HAUT = 1, DALLE = 1.01;

	private Sols() {
	}

	/** Polygone convexe a plat, legerement retreci. Nuance propre a chaque dalle. */
	private static void dalle(Geo g, int m, double joint, long graine, double y, double... p) {
		int n = p.length / 2;
		double cx = 0, cz = 0;
		for (int i = 0; i < n; i++) {
			cx += p[2 * i] / n;
			cz += p[2 * i + 1] / n;
		}
		double[][] q = new double[n][];
		double sens = 0;
		for (int i = 0; i < n; i++) sens += p[2 * i] * p[2 * ((i + 1) % n) + 1] - p[2 * ((i + 1) % n)] * p[2 * i + 1];
		sens = Math.signum(sens);
		for (int i = 0; i < n; i++) {
			int a = (i + n - 1) % n, b = (i + 1) % n;
			double ax = p[2 * i] - p[2 * a], az = p[2 * i + 1] - p[2 * a + 1], bx = p[2 * b] - p[2 * i], bz = p[2 * b + 1] - p[2 * i + 1], la = Math.hypot(ax, az), lb = Math.hypot(bx, bz);
			double nx = (-az / la - bz / lb) * sens, nz = (ax / la + bx / lb) * sens, k = Math.max(0.3, 1 + (ax * bx + az * bz) / la / lb);
			q[i] = v(p[2 * i] + nx / k * joint / 2, y, p[2 * i + 1] + nz / k * joint / 2);
		}
		g.nuance = graine == 0 ? 1 : (float) (0.93 + 0.09 * new Random(graine * 7919).nextDouble());
		for (int i = 1; i + 1 < n; i += 2) g.quad(q[0], q[i], q[i + 1], q[Math.min(i + 2, n - 1)], m, v(0, 1, 0));
		g.nuance = 1;
	}

	private static long gr(double a, double b) {
		return 1 + Math.floorMod(Math.round(a * 16) * 131 + Math.round(b * 16) * 977, 4096);
	}

	/** Un motif de 8 x 8 blocs, raccordable. */
	static void carrelage(Geo g, Piece piece) {
		g.sol(0, 0, 8, 8, HAUT, F, true);
		switch (piece) {
			case SOL_HEXAGONES -> {
				for (int j = -1; j <= 8; j++) for (int i = -1; i <= 8; i++) {
					double x = i + (Math.floorMod(j, 2)) * 0.5, z = j, s = 2 / 3.0, t = 1 / 3.0;
					int ii = Math.floorMod(i, 8), jj = Math.floorMod(j, 8);
					dalle(g, (ii * 5 + jj * 3) % 7 == 0 ? D : P, J, gr(ii + jj * 8, 3), DALLE, x, z - s, x + 0.5, z - t, x + 0.5, z + t, x, z + s, x - 0.5, z + t, x - 0.5, z - t);
				}
			}
			case SOL_LOSANGES -> {
				// carres sur la pointe et hexagones allonges, ton sur ton
				double w = 1.6, h = 1, a = 0.62, b = 0.42;
				for (int j = 0; j <= 8; j++) for (int i = 0; i <= 5; i++) {
					double x = i * w, z = j * h;
					dalle(g, D, J, gr(i % 5, j % 8 + 40), DALLE, x - a, z, x, z - b, x + a, z, x, z + b);
					dalle(g, P, J, gr(i % 5 + 9, j % 8 + 80), DALLE, x, z + b, x + a, z, x + w - a, z, x + w, z + b, x + w, z + h - b, x + w - a, z + h, x + a, z + h, x, z + h - b);
				}
			}
			case SOL_CABOCHONS -> {
				// grandes dalles a coins coupes, petit carre sombre a chaque angle
				double c = 0.24;
				for (int j = 0; j < 8; j += 2) for (int i = 0; i < 8; i += 2) dalle(g, P, 0.02, gr(i, j + 3), DALLE, i + c, j, i + 2 - c, j, i + 2, j + c, i + 2, j + 2 - c, i + 2 - c, j + 2, i + c, j + 2, i, j + 2 - c, i, j + c);
				for (int j = 0; j <= 8; j += 2) for (int i = 0; i <= 8; i += 2) dalle(g, D, 0.02, 0, DALLE, i - c, j, i, j - c, i + c, j, i, j + c);
			}
			case SOL_OPUS -> {
				for (int j = 0; j < 8; j += 2) for (int i = -1; i < 4; i++) {
					double x = i * 2 + j / 2 % 2;
					rect(g, P, J, gr(Math.floorMod(i, 4), j), x, j, x + 2, j + 2);
				}
			}
			case SOL_CHEVRONS -> {
				for (int i = 0; i < 8; i++) for (int j = -5; j <= 32; j++) {
					double z = j * 0.25, a = i % 2 == 0 ? 0 : 0.75, b = 0.75 - a;
					dalle(g, Math.floorMod(j * 5 + i * 3, 7) < 2 ? D : P, 0.018, gr(i + 30, Math.floorMod(j, 32)), DALLE, i, z + a, i + 1, z + b, i + 1, z + b + 0.25, i, z + a + 0.25);
				}
			}
			default -> {
				for (int j = 0; j < 8; j += 2) for (int i = 0; i < 8; i += 2) {
					double b = 0.17;
					rect(g, P, 0.018, gr(i, j + 1), i, j, i + 2, j + b);
					rect(g, P, 0.018, gr(i, j + 2), i, j + 2 - b, i + 2, j + 2);
					rect(g, P, 0.018, gr(i, j + 3), i, j + b, i + b, j + 2 - b);
					rect(g, P, 0.018, gr(i, j + 4), i + 2 - b, j + b, i + 2, j + 2 - b);
					double w = 2 - 2 * b, x = i + b, z = j + b, k = w / 6;
					// lames en biais tressees : carres droits, puis un cadre en pointe
					for (int q = 0; q < 6; q++) for (int r = 0; r < 6; r++) {
						boolean h = (q / 2 + r / 2) % 2 == 0;
						rect(g, h ? D : P, 0.014, gr(i * 9 + q, j * 9 + (h ? r : q)), x + q * k, z + r * k, x + q * k + k, z + r * k + k);
					}
				}
			}
		}
	}

	private static void rect(Geo g, int m, double joint, long graine, double x0, double z0, double x1, double z1) {
		dalle(g, m, joint, graine, DALLE, x0, z0, x1, z0, x1, z1, x0, z1);
	}

	private static final double Y1 = 1.003, Y2 = 1.006, Y3 = 1.009;

	/** Trait d'epaisseur e entre deux points. */
	private static void trait(Geo g, int m, double e, double y, double... p) {
		float avant = g.nuance;
		if (m == F) g.nuance = 0.8f;
		for (int i = 0; i + 3 < p.length; i += 2) {
			double dx = p[i + 2] - p[i], dz = p[i + 3] - p[i + 1], l = Math.hypot(dx, dz), nx = -dz / l * e / 2, nz = dx / l * e / 2, ax = dx / l * e / 2, az = dz / l * e / 2;
			g.quad(v(p[i] + nx - ax, y, p[i + 1] + nz - az), v(p[i + 2] + nx + ax, y, p[i + 3] + nz + az), v(p[i + 2] - nx + ax, y, p[i + 3] - nz + az), v(p[i] - nx - ax, y, p[i + 1] - nz - az), m, v(0, 1, 0));
		}
		g.nuance = avant;
	}

	private static void aplat(Geo g, int m, double y, double... p) {
		int n = p.length / 2;
		for (int i = 1; i + 1 < n; i += 2) {
			int q = Math.min(i + 2, n - 1);
			g.quad(v(p[0], y, p[1]), v(p[2 * i], y, p[2 * i + 1]), v(p[2 * i + 2], y, p[2 * i + 3]), v(p[2 * q], y, p[2 * q + 1]), m, v(0, 1, 0));
		}
	}

	private static void rond(Geo g, int m, double y, double x, double z, double r) {
		double[] p = new double[24];
		for (int i = 0; i < 12; i++) {
			p[2 * i] = x + r * Math.cos(Math.PI * i / 6);
			p[2 * i + 1] = z + r * Math.sin(Math.PI * i / 6);
		}
		aplat(g, m, y, p);
	}

	/** Une bande d'un bloc le long de x, ou un angle ; a : est, sud, ouest, nord. */
	static void frise(Geo g, Piece piece, int[] a) {
		g.sol(0, 0, 1, 1, HAUT, P, true);
		boolean x = a[0] + a[2] > 0, z = a[1] + a[3] > 0;
		double e = 0.026;
		if (x && z) {
			for (int i = 0; i < 2; i++) {
				double t = i == 0 ? 0.06 : 0.14;
				trait(g, F, e, Y1, t, t, 1 - t, t, 1 - t, 1 - t, t, 1 - t, t, t);
			}
			g.nuance = 1.12f;
			aplat(g, P, Y1, 0.5, 0.2, 0.8, 0.5, 0.5, 0.8, 0.2, 0.5);
			g.nuance = 1;
			trait(g, F, 0.034, Y2, 0.5, 0.18, 0.82, 0.5, 0.5, 0.82, 0.18, 0.5, 0.5, 0.18);
			cercle(g, F, 0.034, Y3, 0.5, 0.5, 0.17);
			return;
		}
		Geo q = z ? g.at(1, 0, 0, 3, false, 1) : g;
		for (int i = 0; i < 2; i++) {
			double k = i == 0 ? 0 : 1, s = 1 - 2 * k;
			q.nuance = 0.8f;
			trait2(q, P, 0, k + s * 0.073, 1, k + s * 0.127);
			q.nuance = 1;
			trait2(q, F, 0, k + s * 0.047, 1, k + s * 0.073);
			trait2(q, F, 0, k + s * 0.127, 1, k + s * 0.153);
		}
		switch (piece) {
			case FRISE_ENTRELACS -> {
				double t = 0.235, l = 0.036;
				q.nuance = 1.12f;
				aplat(q, P, Y1, 0.03, 0.5, 0.25, 0.28, 0.75, 0.28, 0.97, 0.5, 0.75, 0.72, 0.25, 0.72);
				q.nuance = 1;
				for (int s = -1; s < 2; s += 2) {
					trait(q, F, l, Y2, 0, 0.5, 0.224, 0.5 + s * t, 0.776, 0.5 + s * t, 1, 0.5);
					trait(q, F, l, Y2, 0, 0.5 + s * t, 0.276, 0.5 + s * t, 0.5, 0.5, 0.724, 0.5 + s * t, 1, 0.5 + s * t);
				}
				cercle(q, F, l, Y3, 0.5, 0.5, 0.115);
			}
			case FRISE_LOSANGES -> {
				for (int i = 0; i < 3; i++) {
					double u = 0.46 - 0.16 * i, w = u * 0.62;
					trait(q, F, 0.032, Y1, 0.5 - u, 0.5, 0.5, 0.5 - w, 0.5 + u, 0.5, 0.5, 0.5 + w, 0.5 - u, 0.5);
				}
			}
			case FRISE_GRECQUE -> trait(q, F, 0.045, Y1, 0, 0.72, 0.12, 0.72, 0.12, 0.28, 0.88, 0.28, 0.88, 0.6, 0.38, 0.6, 0.38, 0.44, 0.7, 0.44);
			default -> {
			}
		}
		if (piece == Piece.FRISE_GRECQUE) trait2(q, F, 0.12, 0.6975, 1, 0.7425);
	}

	private static void trait2(Geo g, int m, double x0, double z0, double x1, double z1) {
		float avant = g.nuance;
		if (m == F) g.nuance = 0.8f;
		aplat(g, m, Y1, x0, z0, x1, z0, x1, z1, x0, z1);
		g.nuance = avant;
	}

	private static void cercle(Geo g, int m, double e, double y, double x, double z, double r) {
		float avant = g.nuance;
		g.nuance = 0.8f;
		for (int i = 0; i < 16; i++) {
			double a = Math.PI * i / 8, b = Math.PI * (i + 1) / 8, p = r - e / 2, q = r + e / 2;
			g.quad(v(x + p * Math.cos(a), y, z + p * Math.sin(a)), v(x + q * Math.cos(a), y, z + q * Math.sin(a)), v(x + q * Math.cos(b), y, z + q * Math.sin(b)), v(x + p * Math.cos(b), y, z + p * Math.sin(b)), m, v(0, 1, 0));
		}
		g.nuance = avant;
	}

	/** Un rond ou un ovale inscrit dans lx x lz blocs. P : l'anneau, D : le centre et les coins, F : les filets. */
	static void medaillon(Geo g, int lx, int lz) {
		double cx = lx / 2.0, cz = lz / 2.0;
		g.sol(0, 0, lx, lz, HAUT, D, true);
		int n = 24 + 4 * (lx + lz);
		double w = Math.min(1, Math.min(lx, lz) / 5.0), l = 0.036 * w, e = 0.026 * w;
		anneau(g, P, Y1, cx, cz, 0.02, w, n);
		g.nuance = 0.8f;
		anneau(g, P, Y2, cx, cz, 0.073 * w + 0.02, 0.127 * w + 0.02, n);
		anneau(g, P, Y2, cx, cz, 0.873 * w, 0.927 * w, n);
		g.nuance = 0.8f;
		for (double t : new double[] {0.06, 0.14, 0.86, 0.94}) anneau(g, F, Y2, cx, cz, t * w + (t < 0.5 ? 0.02 : 0) - e / 2, t * w + (t < 0.5 ? 0.02 : 0) + e / 2, n);
		g.nuance = 1;
		int k = Math.max(8, (int) Math.round(Math.PI * (lx + lz - 2 * w) / 2 / w));
		for (int i = 0; i < k; i++) for (int s = -1; s < 2; s += 2) for (int d = 0; d < 2; d++) {
			double[] t = {0, 0, 0.224, 0.235, 0.5, 0.235, 0.776, 0.235, 1, 0}, p = new double[10];
			for (int j = 0; j < 5; j++) {
				double[] c = el(cx, cz, (0.5 + s * t[2 * j + 1]) * w, 2 * Math.PI * (i + d * 0.5 + t[2 * j]) / k);
				p[2 * j] = c[0];
				p[2 * j + 1] = c[1];
			}
			trait(g, F, l, Y3, p);
		}
		if (Math.min(lx, lz) < 3) return;
		double[] b = el(cx, cz, w, 0), c = el(cx, cz, w, Math.PI / 2);
		g.nuance = 0.62f;
		trait(g, D, J, Y1, 2 * cx - b[0], cz, b[0], cz);
		trait(g, D, J, Y1, cx, 2 * cz - c[1], cx, c[1]);
		g.nuance = 1;
	}

	private static double[] el(double cx, double cz, double retrait, double a) {
		return new double[] {cx + (cx - retrait) * Math.cos(a), cz + (cz - retrait) * Math.sin(a)};
	}

	private static void anneau(Geo g, int m, double y, double cx, double cz, double r0, double r1, int n) {
		for (int i = 0; i < n; i++) {
			double a = 2 * Math.PI * i / n, b = 2 * Math.PI * (i + 1) / n;
			double[] p = el(cx, cz, r0, a), q = el(cx, cz, r0, b), r = el(cx, cz, r1, b), s = el(cx, cz, r1, a);
			g.quad(v(p[0], y, p[1]), v(q[0], y, q[1]), v(r[0], y, r[1]), v(s[0], y, s[1]), m, v(0, 1, 0));
		}
	}
}
