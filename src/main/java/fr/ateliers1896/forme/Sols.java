package fr.ateliers1896.forme;

import static fr.ateliers1896.forme.Atelier.D;
import static fr.ateliers1896.forme.Atelier.F;
import static fr.ateliers1896.forme.Atelier.P;
import static fr.ateliers1896.forme.Geo.v;

import java.util.Random;

/** Dallages et marqueteries. P : dalles claires, D : dalles foncees, F : joints et filets. */
final class Sols {
	/** Largeur d'un joint ; les dalles depassent a peine du fond, pour ne jamais ouvrir de fente au bord. */
	private static final double J = 0.032, HAUT = 1, DALLE = 1.01;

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
		g.nuance = graine == 0 ? 1 : (float) (0.88 + 0.12 * new Random(graine * 7919).nextDouble());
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
				double w = 2, h = 1;
				for (int j = 0; j <= 8; j++) for (int i = 0; i <= 4; i++) {
					double x = i * w, z = j * h, a = 0.8 * w / 2, b = 0.8 * h / 2;
					dalle(g, D, J, gr(i % 4, j % 8 + 40), DALLE, x - a, z, x, z - b, x + a, z, x, z + b);
					// hexagone entre quatre losanges
					double cx = x + w / 2, cz = z + h / 2;
					dalle(g, P, J, gr(i % 4 + 9, j % 8 + 80), DALLE, x, z + b, x + a, z, x + w - a, z, x + w, z + b, x + w, z + h - b, x + w - a, z + h, x + a, z + h, x, z + h - b);
				}
			}
			case SOL_OPUS -> {
				double[][] r = {{0, 0, 1.25, 1.25, P}, {1.25, 0, 0.75, 0.75, D}, {1.25, 0.75, 0.75, 1.25, P}, {0, 1.25, 0.75, 0.75, D}, {0.75, 1.25, 0.5, 0.75, P}};
				for (int j = 0; j < 8; j += 2) for (int i = 0; i < 8; i += 2) for (double[] q : r) rect(g, (int) q[4], J, gr(i + q[0], j + q[1]), i + q[0], j + q[1], i + q[0] + q[2], j + q[1] + q[3]);
			}
			case SOL_ECAILLES -> {
				// une ecaille : le bas suit son arc, le haut les arcs de ses deux voisines
				for (int j = -1; j <= 17; j++) for (int i = -1; i <= 8; i++) {
					double x = i + (Math.floorMod(j, 2)) * 0.5, z = j * 0.5;
					g.nuance = (float) (0.88 + 0.12 * new Random(gr(Math.floorMod(i, 8), Math.floorMod(j, 16) + 200) * 7919).nextDouble());
					for (int c = 0; c < 2; c++) {
						double k = c == 0 ? 0.94 : 0.55, y = c == 0 ? DALLE : DALLE + 0.004, o = c == 0 ? 0.02 : 0.10;
						for (int e = 0; e < 8; e++) {
							double u0 = 0.5 * Math.sin(Math.PI * (e - 4) / 8), u1 = 0.5 * Math.sin(Math.PI * (e - 3) / 8);
							g.quad(v(x + u0 * k, y, z + (ecaille(u0, true) + 0.5) * k - 0.5 + o), v(x + u1 * k, y, z + (ecaille(u1, true) + 0.5) * k - 0.5 + o), v(x + u1 * k, y, z + (ecaille(u1, false) + 0.5) * k - 0.5 + o), v(x + u0 * k, y, z + (ecaille(u0, false) + 0.5) * k - 0.5 + o), c == 0 ? P : D, v(0, 1, 0));
						}
					}
					g.nuance = 1;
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

	private static double ecaille(double u, boolean dessus) {
		double t = 0.5 - Math.abs(u);
		return dessus ? -0.5 + Math.sqrt(Math.max(0, 0.25 - t * t)) : Math.sqrt(Math.max(0, 0.25 - u * u));
	}

	private static void rect(Geo g, int m, double joint, long graine, double x0, double z0, double x1, double z1) {
		dalle(g, m, joint, graine, DALLE, x0, z0, x1, z0, x1, z1, x0, z1);
	}

	private static final double Y1 = 1.002, Y2 = 1.004, Y3 = 1.006;

	/** Trait d'epaisseur e entre deux points. */
	private static void trait(Geo g, int m, double e, double y, double... p) {
		for (int i = 0; i + 3 < p.length; i += 2) {
			double dx = p[i + 2] - p[i], dz = p[i + 3] - p[i + 1], l = Math.hypot(dx, dz), nx = -dz / l * e / 2, nz = dx / l * e / 2, ax = dx / l * e / 2, az = dz / l * e / 2;
			g.quad(v(p[i] + nx - ax, y, p[i + 1] + nz - az), v(p[i + 2] + nx + ax, y, p[i + 3] + nz + az), v(p[i + 2] - nx + ax, y, p[i + 3] - nz + az), v(p[i] - nx - ax, y, p[i + 1] - nz - az), m, v(0, 1, 0));
		}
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
		if (x && z) {
			// angle ou croisement : un carre a rosace
			for (int i = 0; i < 2; i++) {
				trait(g, F, 0.10, Y1, 0, 0.05 + i * 0.9, 1, 0.05 + i * 0.9);
				trait(g, F, 0.10, Y1, 0.05 + i * 0.9, 0, 0.05 + i * 0.9, 1);
				trait(g, D, 0.05, Y1, 0.125, 0.125 + i * 0.75, 0.875, 0.125 + i * 0.75);
				trait(g, D, 0.05, Y1, 0.125 + i * 0.75, 0.125, 0.125 + i * 0.75, 0.875);
			}
			rond(g, F, Y1, 0.5, 0.5, 0.30);
			rond(g, D, Y2, 0.5, 0.5, 0.25);
			aplat(g, F, Y3, 0.5, 0.36, 0.64, 0.5, 0.5, 0.64, 0.36, 0.5);
			return;
		}
		Geo q = z ? g.at(1, 0, 0, 3, false, 1) : g;
		for (int i = 0; i < 2; i++) {
			trait2(q, F, 0, 0.9 * i, 1, 0.9 * i + 0.1);
			trait2(q, D, 0, i == 0 ? 0.1 : 0.85, 1, i == 0 ? 0.15 : 0.9);
		}
		switch (piece) {
			case FRISE_ENTRELACS -> {
				for (int i = 0; i < 2; i++) {
					double c = i * 0.5;
					for (int s = 0; s < 2; s++) {
						// deux lignes brisees decalees, coupees au bord du bloc
						double y0 = s == 0 ? 0.5 : 0.5, h = s == 0 ? 0.27 : -0.27;
						trait(q, F, 0.05, Y1, c + 0.03, y0 + h * 0.12, c + 0.25, y0 + h, c + 0.47, y0 + h * 0.12);
					}
					aplat(q, D, Y1, c + 0.25, 0.38, c + 0.34, 0.5, c + 0.25, 0.62, c + 0.16, 0.5);
				}
				aplat(q, F, Y2, 0.5, 0.42, 0.56, 0.5, 0.5, 0.58, 0.44, 0.5);
				aplat(q, F, Y2, 0, 0.42, 0.06, 0.5, 0, 0.58);
				aplat(q, F, Y2, 1, 0.42, 0.94, 0.5, 1, 0.58);
			}
			case FRISE_LOSANGES -> {
				aplat(q, F, Y1, 0.02, 0.5, 0.5, 0.18, 0.98, 0.5, 0.5, 0.82);
				aplat(q, D, Y2, 0.12, 0.5, 0.5, 0.245, 0.88, 0.5, 0.5, 0.755);
				aplat(q, F, Y3, 0.33, 0.5, 0.5, 0.385, 0.67, 0.5, 0.5, 0.615);
			}
			case FRISE_TRESSE -> {
				for (int s = -1; s < 2; s += 2) for (int c = 0; c < 2; c++) {
					double[] p = new double[26];
					for (int i = 0; i <= 12; i++) {
						p[2 * i] = i / 12.0;
						p[2 * i + 1] = 0.5 + s * 0.19 * Math.sin(2 * Math.PI * i / 12);
					}
					ruban(q, c == 0 ? F : D, c == 0 ? 0.16 : 0.095, c == 0 ? Y1 + (s > 0 ? 0.002 : 0) : Y3 + (s > 0 ? 0.002 : 0), p);
				}
				for (int i = 0; i < 2; i++) rond(q, F, Y1, 0.25 + 0.5 * i, 0.5, 0.05);
			}
			case FRISE_GRECQUE -> trait(q, F, 0.07, Y1, 0.0, 0.76, 0.12, 0.76, 0.12, 0.24, 0.88, 0.24, 0.88, 0.62, 0.40, 0.62, 0.40, 0.46, 0.68, 0.46);
			default -> {
				trait2(q, F, 0, 0.33, 1, 0.37);
				trait2(q, D, 0, 0.37, 1, 0.63);
				trait2(q, F, 0, 0.63, 1, 0.67);
			}
		}
		if (piece == Piece.FRISE_GRECQUE) trait2(q, F, 0.84, 0.725, 1, 0.795);
	}

	private static void trait2(Geo g, int m, double x0, double z0, double x1, double z1) {
		aplat(g, m, Y1, x0, z0, x1, z0, x1, z1, x0, z1);
	}

	private static void ruban(Geo g, int m, double e, double y, double[] p) {
		int n = p.length / 2;
		double[][] a = new double[n][], b = new double[n][];
		for (int i = 0; i < n; i++) {
			int u = Math.max(0, i - 1), w = Math.min(n - 1, i + 1);
			double dx = p[2 * w] - p[2 * u], dz = p[2 * w + 1] - p[2 * u + 1], l = Math.hypot(dx, dz);
			double nx = i == 0 || i == n - 1 ? 0 : -dz / l * e / 2, nz = i == 0 || i == n - 1 ? e / 2 : dx / l * e / 2;
			a[i] = v(p[2 * i] + nx, y, p[2 * i + 1] + nz);
			b[i] = v(p[2 * i] - nx, y, p[2 * i + 1] - nz);
		}
		for (int i = 0; i + 1 < n; i++) g.quad(a[i], a[i + 1], b[i + 1], b[i], m, v(0, 1, 0));
	}

	/** Un rond ou un ovale inscrit dans lx x lz blocs. */
	static void medaillon(Geo g, int lx, int lz) {
		double cx = lx / 2.0, cz = lz / 2.0;
		g.sol(0, 0, lx, lz, HAUT, P, true);
		if (lx < 2 || lz < 2) {
			rond(g, F, Y1, cx, cz, 0.42);
			rond(g, D, Y2, cx, cz, 0.36);
			rond(g, F, Y3, cx, cz, 0.12);
			return;
		}
		int n = 24 + 4 * (lx + lz);
		double large = Math.min(1, Math.min(lx, lz) / 4.0);
		anneau(g, F, Y1, cx, cz, 0.0, 0.10 * large, n);
		anneau(g, D, Y1, cx, cz, 0.10 * large, 0.15 * large, n);
		anneau(g, D, Y1, cx, cz, 0.85 * large, 0.90 * large, n);
		anneau(g, F, Y1, cx, cz, 0.90 * large, large, n);
		int k = Math.max(8, (int) Math.round(Math.PI * (lx + lz) / 2 / large - 3));
		for (int i = 0; i < k; i++) {
			double a = 2 * Math.PI * i / k, d = Math.PI / k;
			for (int c = 0; c < 3; c++) {
				double h = (c == 0 ? 0.32 : c == 1 ? 0.255 : 0.115) * large, w = d * (c == 0 ? 0.96 : c == 1 ? 0.76 : 0.34);
				double[] p0 = el(cx, cz, 0.5 * large, a - w), p1 = el(cx, cz, 0.5 * large - h, a), p2 = el(cx, cz, 0.5 * large, a + w), p3 = el(cx, cz, 0.5 * large + h, a);
				aplat(g, c == 1 ? D : F, c == 0 ? Y1 : c == 1 ? Y2 : Y3, p0[0], p0[1], p1[0], p1[1], p2[0], p2[1], p3[0], p3[1]);
			}
		}
		double[] b = el(cx, cz, large, 0), c = el(cx, cz, large, Math.PI / 2);
		trait(g, F, J, Y1, 2 * cx - b[0], cz, b[0], cz);
		trait(g, F, J, Y1, cx, 2 * cz - c[1], cx, c[1]);
		if (Math.min(lx, lz) >= 4) anneau(g, F, Y2, cx, cz, 1.45 * large, 1.51 * large, n);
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
