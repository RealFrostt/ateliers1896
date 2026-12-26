package fr.ateliers1896.compas;

import static fr.ateliers1896.compas.Dessin.ACCENT;
import static fr.ateliers1896.compas.Dessin.CHAMP;
import static fr.ateliers1896.compas.Dessin.FILET;
import static fr.ateliers1896.compas.Dessin.NERVURE;
import static fr.ateliers1896.forme.Geo.arc;
import static fr.ateliers1896.forme.Geo.ligne;
import static fr.ateliers1896.forme.Geo.px;
import static fr.ateliers1896.forme.Geo.v;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.forme.Atelier;
import fr.ateliers1896.forme.Geo;

/** Arcs, voutes et plafonds du compas, en vraies courbes. Aucune dependance au jeu. */
final class Voutes {
	private Voutes() {
	}

	/** Faces de tout l'ouvrage, une liste par bloc : i + lx * (j + rangs * k). */
	static List<Geo.Face>[] faire(Dessin d) {
		Geo g = new Geo();
		// repere : a dans la portee, b dans la profondeur
		Geo q = d.surX || d.forme.surface ? g : g.at(0, 0, d.lz, 1, false, 1);
		double sa = d.surX || d.forme.surface ? d.lx : d.lz, sb = d.surX || d.forme.surface ? d.lz : d.lx, y0 = d.bas / 16.0, h = d.rangs;
		switch (d.forme) {
			case CINTRE, BRISE, SURBAISSE, FESTONS -> arcade(q, d, sa, sb, y0, h);
			case CAISSONS -> berceau(q, sa, sb, y0, d.montee / 16, h);
			case ARETES -> travees(d, (x, z) -> aretes(g.at(x, 0, z), d.sx / 16, d.sz / 16, y0, d.montee / 16));
			case EVENTAIL -> travees(d, (x, z) -> eventail(g.at(x, 0, z), d.sx / 16, d.sz / 16, y0, d.montee / 16));
			case COUPOLE -> coupole(g, d.lx, d.lz, y0, d.montee / 16);
			case PLATS -> plats(q, sa, sb, h);
			case OCTOGONES -> octogones(q, sa, sb, h);
			default -> {
			}
		}
		return g.decouper(d.lx, d.rangs, d.lz, false);
	}

	private interface Travee {
		void faire(double x, double z);
	}

	private static void travees(Dessin d, Travee t) {
		int nx = (int) Math.round(d.lx * 16 / d.sx), nz = (int) Math.round(d.lz * 16 / d.sz);
		for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++) t.faire(i * d.sx / 16, k * d.sz / 16);
	}

	private static void nervure(Geo g, List<double[]> c, double l, double p, int m, Geo.Plan plan) {
		// n a gauche du chemin ; la nervure descend sous la surface
		g.balayer(c, px(1, -l / 2, -p * 0.45, -l / 2, -p, -l * 0.2, -p, l * 0.2, -p * 0.45, l / 2, 1, l / 2), new int[] {m, m, m, m, m, -1}, false, false, plan);
	}

	private static List<double[]> courbe(Dessin d, double s, double y0) {
		int n = (int) Math.max(12, 8 + s * 1.5);
		List<double[]> c = new ArrayList<>();
		double r = d.montee / 16;
		switch (d.forme) {
			case CINTRE -> c = arc(s / 2, y0, s / 2, r, Math.PI, 0, n);
			case SURBAISSE -> {
				double rayon = (s * s / 4 + r * r) / (2 * r), a = Math.asin(s / 2 / rayon);
				c = arc(s / 2, y0 + r - rayon, rayon, rayon, Math.PI / 2 + a, Math.PI / 2 - a, n);
			}
			default -> {
				int m = n / 2;
				for (int i = 0; i <= m; i++) {
					double a = Math.PI / 3 * i / m;
					c.add(new double[] {s - s * Math.cos(a), y0 + r / 0.866 * Math.sin(a)});
				}
				for (int i = m - 1; i >= 0; i--) c.add(new double[] {s - c.get(i)[0], c.get(i)[1]});
			}
		}
		return c;
	}

	private static void arcade(Geo g, Dessin d, double s, double sb, double y0, double h) {
		List<double[]> c = courbe(d, s, y0);
		for (int i = 0; i + 1 < c.size(); i++) {
			double[] a = c.get(i), b = c.get(i + 1);
			g.quad(v(a[0], a[1], 0), v(b[0], b[1], 0), v(b[0], b[1], sb), v(a[0], a[1], sb), CHAMP, v(s / 2 - (a[0] + b[0]) / 2, -Math.max(0.1, h - y0) * 0.6, 0));
			for (int e = 0; e < 2; e++) g.quad(v(a[0], a[1], e * sb), v(b[0], b[1], e * sb), v(b[0], h, e * sb), v(a[0], h, e * sb), CHAMP, v(0, 0, e == 0 ? -1 : 1));
		}
		// archivolte sur chaque face : elle deborde du mur sans gener le passage
		double[][] p = px(0.05, 0.1, 0.05, -1, 0.8, -1.7, 1.7, -1.7, 2.2, -0.8, 3, -1.4, 3.8, -2.4, 4.8, -2.4, 5.2, -1.2, 5.2, 0.1);
		int[] m = {NERVURE, NERVURE, FILET, FILET, NERVURE, NERVURE, NERVURE, NERVURE, NERVURE, -1};
		for (int e = 0; e < 2; e++) {
			double z = e * sb, k = e == 0 ? 1 : -1;
			g.balayer(c, p, m, false, true, (x, y, w) -> v(x, y, z + k * w));
		}
		if (d.forme == Dessin.Forme.FESTONS) {
			List<double[]> demi = c.subList(0, c.size() / 2 + 1);
			double k = Math.min(1, 0.45 + s * 0.08);
			for (double z = 0.5; z < sb; z += Math.max(1, sb - 1)) for (int e = 0; e < 2; e++) Atelier.dentelle(g.at(e == 0 ? 0 : s, 0, 0, 0, e == 1, 1), demi, z, k, false, NERVURE, FILET);
		}
	}

	/** Caissons en creux sur un demi-cylindre. */
	private static void berceau(Geo g, double s, double sb, double y0, double r, double h) {
		double fin = 0.2, rx = s / 2 - fin, rr = r;
		r -= fin;
		int n = Math.max(3, (int) Math.round(Math.PI * rx / 1.9)) | 1, m = Math.max(1, (int) Math.round(sb / 1.9));
		double pas = sb / m, da = Math.PI / n, bord = 0.17;
		double ab = bord / rx;
		double[][] pr = {{0, 0}, {0, 0.05}, {0.05, 0.05}, {0.05, 0.12}, {0.12, 0.12}, {0.16, 0.18}};
		int[] mt = {NERVURE, FILET, FILET, NERVURE, NERVURE};
		for (int i = 0; i < n; i++) for (int k = 0; k < m; k++) {
			double a0 = da * i, z0 = pas * k;
			// membrures autour du caisson
			patch(g, s / 2, rx, r, y0, 0, a0, a0 + da, z0, z0 + bord, 2, NERVURE);
			patch(g, s / 2, rx, r, y0, 0, a0, a0 + da, z0 + pas - bord, z0 + pas, 2, NERVURE);
			patch(g, s / 2, rx, r, y0, 0, a0, a0 + ab, z0 + bord, z0 + pas - bord, 1, NERVURE);
			patch(g, s / 2, rx, r, y0, 0, a0 + da - ab, a0 + da, z0 + bord, z0 + pas - bord, 1, NERVURE);
			for (int e = 0; e + 1 < pr.length; e++) {
				double[] p = pr[e], q = pr[e + 1];
				double[][] c0 = coins(s / 2, rx, r, y0, p[1], a0 + ab + p[0] / rx, a0 + da - ab - p[0] / rx, z0 + bord + p[0], z0 + pas - bord - p[0]), c1 = coins(s / 2, rx, r, y0, q[1], a0 + ab + q[0] / rx, a0 + da - ab - q[0] / rx, z0 + bord + q[0], z0 + pas - bord - q[0]);
				double[] mi = coins(s / 2, rx, r, y0, 0, a0 + da / 2, a0 + da / 2, z0 + pas / 2, z0 + pas / 2)[0];
				for (int j = 0; j < 4; j++) {
					int o = (j + 1) % 4;
					g.quad(c0[j], c0[o], c1[o], c1[j], mt[e], v(mi[0] - (c0[j][0] + c0[o][0]) / 2 + (s / 2 - mi[0]) * 0.5, mi[1] - (c0[j][1] + c0[o][1]) / 2 - 0.4, mi[2] - (c0[j][2] + c0[o][2]) / 2));
				}
			}
			patch(g, s / 2, rx, r, y0, 0.18, a0 + ab + 0.16 / rx, a0 + da - ab - 0.16 / rx, z0 + bord + 0.16, z0 + pas - bord - 0.16, 1, CHAMP);
		}
		// les deux bouts ouverts
		List<double[]> c = arc(s / 2, y0, s / 2, rr, Math.PI, 0, n * 2);
		for (int e = 0; e < 2; e++) for (int i = 0; i + 1 < c.size(); i++) g.quad(v(c.get(i)[0], c.get(i)[1], e * sb), v(c.get(i + 1)[0], c.get(i + 1)[1], e * sb), v(c.get(i + 1)[0], h, e * sb), v(c.get(i)[0], h, e * sb), CHAMP, v(0, 0, e == 0 ? -1 : 1));
	}

	private static double[][] coins(double cx, double rx, double r, double y0, double creux, double a0, double a1, double z0, double z1) {
		double[][] c = new double[4][];
		for (int i = 0; i < 4; i++) {
			double a = i == 0 || i == 3 ? a0 : a1;
			c[i] = v(cx - (rx + creux) * Math.cos(a), y0 + (r + creux) * Math.sin(a), i < 2 ? z0 : z1);
		}
		return c;
	}

	private static void patch(Geo g, double cx, double rx, double r, double y0, double creux, double a0, double a1, double z0, double z1, int n, int m) {
		for (int i = 0; i < n; i++) {
			double[][] c = coins(cx, rx, r, y0, creux, a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, z0, z1);
			double a = (a0 + a1) / 2;
			g.quad(c[0], c[1], c[2], c[3], m, v(Math.cos(a), -Math.sin(a), 0));
		}
	}

	private static void aretes(Geo g, double sx, double sz, double y0, double r) {
		int n = 14;
		for (int i = 0; i < n; i++) {
			double t0 = (double) i / n, t1 = (double) (i + 1) / n, h0 = y0 + r * demi(t0), h1 = y0 + r * demi(t1), d0 = Math.min(t0, 1 - t0), d1 = Math.min(t1, 1 - t1);
			for (int e = 0; e < 2; e++) {
				double z = e == 0 ? 0 : sz, k = e == 0 ? 1 : -1, x = e == 0 ? 0 : sx;
				g.quad(v(t0 * sx, h0, z), v(t1 * sx, h1, z), v(t1 * sx, h1, z + k * d1 * sz), v(t0 * sx, h0, z + k * d0 * sz), CHAMP, v(0.5 - t0, -0.6, 0));
				g.quad(v(x, h0, t0 * sz), v(x, h1, t1 * sz), v(x + k * d1 * sx, h1, t1 * sz), v(x + k * d0 * sx, h0, t0 * sz), CHAMP, v(0, -0.6, 0.5 - t0));
			}
		}
		List<double[]> demiCercle = new ArrayList<>();
		for (int i = 0; i <= 16; i++) {
			double a = Math.PI * i / 16;
			demiCercle.add(new double[] {0.5 - 0.5 * Math.cos(a), y0 + r * Math.sin(a)});
		}
		double l = Math.hypot(sx, sz), ux = sx / l, uz = sz / l;
		List<double[]> diag = echelle(demiCercle, l), lx = echelle(demiCercle, sx), lz = echelle(demiCercle, sz);
		nervure(g, diag, 4, 4, NERVURE, (u, h, w) -> v(u * ux - w * uz, h, u * uz + w * ux));
		nervure(g, diag, 4, 4, NERVURE, (u, h, w) -> v(sx - u * ux - w * uz, h, u * uz - w * ux));
		nervure(g, diag, 1.4, 4.8, FILET, (u, h, w) -> v(u * ux - w * uz, h, u * uz + w * ux));
		nervure(g, diag, 1.4, 4.8, FILET, (u, h, w) -> v(sx - u * ux - w * uz, h, u * uz - w * ux));
		for (int e = 0; e < 2; e++) {
			double x = e * sx, z = e * sz;
			nervure(g, lx, 5, 3.4, NERVURE, (u, h, w) -> v(u, h, z + w));
			nervure(g, lz, 5, 3.4, NERVURE, (u, h, w) -> v(x + w, h, u));
		}
		g.tourner(sx / 2, y0 + r - 0.62, sz / 2, 8, 1, NERVURE, 0, 0, -1, 1, 1.6, FILET, 2.4, 2.2, FILET, 3.4, 3.4, FILET, 4.4, 5.2, -1, 6, 6.4, -1, 8, 6.8, -1, 10, 6.8, -1);
	}

	private static double demi(double t) {
		double u = 2 * t - 1;
		return Math.sqrt(Math.max(0, 1 - u * u));
	}

	private static List<double[]> echelle(List<double[]> c, double s) {
		List<double[]> r = new ArrayList<>();
		for (double[] p : c) r.add(new double[] {p[0] * s, p[1]});
		return r;
	}

	/** Quatre cornets nervures par travee. */
	private static void eventail(Geo g, double sx, double sz, double y0, double r) {
		double haut = y0 + 6 / 16.0 + r, bas = y0 + 6 / 16.0, ax = sx / 2, az = sz / 2;
		int nd = 9, ns = 8;
		double[] ds = new double[nd + 1];
		for (int i = 0; i <= nd; i++) ds[i] = 0.06 + 0.94 * Math.pow((double) i / nd, 1.25);
		for (int c = 0; c < 4; c++) {
			Geo q = g.at(c == 0 || c == 3 ? 0 : sx, 0, c < 2 ? 0 : sz, 0, c == 1 || c == 2, 1);
			double k = c < 2 ? 1 : -1;
			for (int s = 0; s < ns; s++) {
				double a0 = Math.PI / 2 * s / ns, a1 = Math.PI / 2 * (s + 1) / ns, am = (a0 + a1) / 2;
				for (int i = 0; i < nd; i++) {
					double d0 = ds[i], d1 = ds[i + 1], h0 = cornet(bas, r, d0), h1 = cornet(bas, r, d1);
					boolean panneau = s % 2 == 1 && d0 > 0.42 && d1 < 0.93;
					q.quad(v(ax * d0 * Math.cos(a0), h0, k * az * d0 * Math.sin(a0)), v(ax * d1 * Math.cos(a0), h1, k * az * d1 * Math.sin(a0)), v(ax * d1 * Math.cos(a1), h1, k * az * d1 * Math.sin(a1)), v(ax * d0 * Math.cos(a1), h0, k * az * d0 * Math.sin(a1)), panneau ? ACCENT : CHAMP, v(Math.cos(am), -0.5, k * Math.sin(am)));
				}
			}
			// nervures rayonnantes
			for (int s = 0; s <= ns; s++) {
				double a = Math.PI / 2 * s / ns, co = Math.cos(a) * ax, si = Math.sin(a) * az * k, l = Math.hypot(co, si), ux = co / l, uz = si / l;
				List<double[]> p = new ArrayList<>();
				for (int i = 0; i <= nd; i++) p.add(new double[] {l * ds[i], cornet(bas, r, ds[i])});
				boolean mur = s == 0 || s == ns;
				nervure(q, p, mur ? 3 : 1.8, mur ? 2.4 : 1.8, NERVURE, (u, h, w) -> v(u * ux - w * uz, h, u * uz + w * ux));
			}
			anneau(q, ax, az * k, cornet(bas, r, 0.45), 0.45, 1.6, 1.8, FILET);
			anneau(q, ax, az * k, cornet(bas, r, 0.90), 0.90, 1.6, 2.0, FILET);
			anneau(q, ax, az * k, haut, 1.0, 3.2, 3.0, NERVURE);
			// ecoincon plat entre les cornets
			double px = ax, pz = az * k;
			for (int s = 0; s < 10; s++) {
				double a0 = Math.PI / 2 * s / 10, a1 = Math.PI / 2 * (s + 1) / 10;
				q.quad(v(ax * Math.cos(a0), haut, k * az * Math.sin(a0)), v(ax * Math.cos(a1), haut, k * az * Math.sin(a1)), v(px, haut, pz), v(px, haut, pz), CHAMP, v(0, -1, 0));
			}
			q.tourner(0, y0, 0, 8, 1, NERVURE, 0, 0, -1, 0.6, 1.4, FILET, 2, 2.4, FILET, 3, 2, -1, 3.8, 3.4, -1, 5.6, 3.8, -1, 6.4, 3, FILET, 7.4, 3, FILET, 9, 3.6, -1, 11, 4, -1, Math.max(12, (6 / 16.0 + r * 0.42) * 16), 4.2, -1);
		}
		double t = Math.min(sx, sz) * 0.10 * 16;
		g.tourner(ax, haut - 0.42, az, 8, 1, NERVURE, 0, 0, -1, 0.8, t * 0.28, FILET, 2, t * 0.42, FILET, 3, t * 0.46, ACCENT, 3.6, t * 0.75, -1, 5, t, -1, 7, t, -1);
	}

	private static double cornet(double bas, double r, double d) {
		return bas + r * Math.sqrt(Math.max(0, 1 - (1 - d) * (1 - d)));
	}

	/** Quart d'anneau moulure autour d'un angle, sous la surface. */
	private static void anneau(Geo g, double ax, double az, double y, double d, double l, double p, int m) {
		List<double[]> c = new ArrayList<>();
		for (int i = 0; i <= 8; i++) c.add(new double[] {ax * d * Math.cos(Math.PI / 2 * i / 8), az * d * Math.sin(Math.PI / 2 * i / 8)});
		g.balayer(c, px(-l / 2, 0.6, -l / 2, -p * 0.45, -l * 0.2, -p, l * 0.2, -p, l / 2, -p * 0.45, l / 2, 0.6), new int[] {m, m, m, m, m, -1}, false, false, (u, z, w) -> v(u, y + w, z));
	}

	private static void coupole(Geo g, double lx, double lz, double y0, double r) {
		double cx = lx / 2, cz = lz / 2, m = Math.min(cx, cz), pend = r * 0.45, cal = r * 0.75, c = 0.90;
		int n = 32;
		// pendentifs : de l'anneau au carre
		for (int i = 0; i < 40; i++) {
			// plus serre pres des angles, ou la courbe plonge
			double a0 = angle(i), a1 = angle(i + 1), e0 = carre(a0), e1 = carre(a1);
			for (int k = 0; k < 4; k++) {
				double u0 = k / 4.0, u1 = (k + 1) / 4.0, d00 = 1 + (e0 - 1) * u0, d01 = 1 + (e0 - 1) * u1, d10 = 1 + (e1 - 1) * u0, d11 = 1 + (e1 - 1) * u1;
				g.quad(pd(cx, cz, y0, pend, d00, a0), pd(cx, cz, y0, pend, d01, a0), pd(cx, cz, y0, pend, d11, a1), pd(cx, cz, y0, pend, d10, a1), CHAMP, v(-Math.cos(a0), -0.6, -Math.sin(a0)));
			}
		}
		// arcs contre les quatre murs
		for (int s = 0; s < 4; s++) {
			List<double[]> p = new ArrayList<>();
			double l = s % 2 == 0 ? lx : lz;
			for (int i = 0; i <= 12; i++) {
				double t = -Math.cos(Math.PI * i / 12);
				p.add(new double[] {(t + 1) / 2 * l, y0 + pend * Math.sqrt(Math.max(0, 1 - t * t))});
			}
			int f = s;
			nervure(g, p, 4, 2.6, NERVURE, (u, h, w) -> f == 0 ? v(u, h, w) : f == 1 ? v(lx + w, h, u) : f == 2 ? v(u, h, lz + w) : v(w, h, u));
		}
		// corniche ronde
		List<double[]> tour = new ArrayList<>();
		for (int i = 0; i <= 2 * n; i++) tour.add(new double[] {cx * Math.cos(Math.PI * i / n), cz * Math.sin(Math.PI * i / n)});
		double b = y0 + pend, large = m * (1 - c) * 16;
		g.balayer(tour, px(-0.5, 1, -0.5, -2.6, 0.4, -3.4, 1.4, -3.4, 1.9, -2.6, large * 0.45, -2.2, large * 0.55, -3, large * 0.75, -3, large * 0.85, -1.8, large + 0.6, -1, large + 0.6, 1), new int[] {NERVURE, NERVURE, FILET, NERVURE, NERVURE, NERVURE, FILET, NERVURE, NERVURE, NERVURE, -1}, true, false, (x, z, w) -> v(cx + x, b + w, cz + z));
		// calotte : 24 fuseaux
		int ns = 24, nt = 9;
		double[] ts = new double[nt + 1];
		for (int i = 0; i <= nt; i++) ts[i] = Math.sin(Math.PI / 2 * (1 - (double) i / nt * 0.94));
		for (int s = 0; s < ns; s++) {
			double a0 = 2 * Math.PI * s / ns, a1 = 2 * Math.PI * (s + 1) / ns;
			for (int i = 0; i < nt; i++) {
				boolean ac = s % 2 == 1 && i >= 4;
				g.quad(cl(cx, cz, b, cal, c * ts[i], a0, c), cl(cx, cz, b, cal, c * ts[i], a1, c), cl(cx, cz, b, cal, c * ts[i + 1], a1, c), cl(cx, cz, b, cal, c * ts[i + 1], a0, c), ac ? ACCENT : CHAMP, v(-Math.cos(a0), -0.7, -Math.sin(a0)));
			}
			double ux = Math.cos(a0) * cx, uz = Math.sin(a0) * cz, l = Math.hypot(ux, uz), nx = ux / l, nz = uz / l;
			List<double[]> p = new ArrayList<>();
			for (int i = nt; i >= 0; i--) p.add(new double[] {l * c * ts[i], b + cal * Math.sqrt(Math.max(0, 1 - ts[i] * ts[i]))});
			java.util.Collections.reverse(p);
			g.balayer(p, px(-1, -1.1, 1.0, -1.1, 2.0, 0, 1.0, 1.1, -1, 1.1), new int[] {NERVURE, NERVURE, NERVURE, NERVURE, -1}, false, false, (u, h, w) -> v(cx + u * nx - w * nz, h, cz + u * nz + w * nx));
		}
		for (int e = 0; e < 2; e++) {
			double t = e == 0 ? ts[4] : ts[nt] * 1.4;
			List<double[]> o = new ArrayList<>();
			for (int i = 0; i <= n; i++) o.add(new double[] {cx * c * t * Math.cos(2 * Math.PI * i / n), cz * c * t * Math.sin(2 * Math.PI * i / n)});
			double y = b + cal * Math.sqrt(1 - t * t);
			g.balayer(o, px(-1.4, 1.5, -1.4, -1.4, -0.4, -2.6, 0.4, -2.6, 1.4, -1.4, 1.4, 1.5), new int[] {FILET, FILET, FILET, FILET, FILET, -1}, true, false, (x, z, w) -> v(cx + x, y + w, cz + z));
		}
		double q = Math.max(3, m * 0.07 * 16);
		g.tourner(cx, b + cal - 0.55, cz, 12, 1, NERVURE, 0, 0, -1, 0.8, q * 0.3, FILET, 2.4, q * 0.4, FILET, 3.2, q * 0.35, FILET, 4, q * 0.7, -1, 5.4, q, -1, 8.8, q * 1.15, -1);
	}

	private static double angle(int i) {
		int c = i / 10;
		return Math.PI / 2 * c + Math.atan(Math.sin(Math.PI / 2 * (i % 10 - 5) / 5));
	}

	private static double carre(double a) {
		return 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a)));
	}

	private static double[] pd(double cx, double cz, double y0, double h, double d, double a) {
		return v(cx + cx * d * Math.cos(a), y0 + h * Math.sqrt(Math.max(0, 2 - d * d)), cz + cz * d * Math.sin(a));
	}

	private static double[] cl(double cx, double cz, double b, double h, double d, double a, double c) {
		return v(cx + cx * d * Math.cos(a), b + h * Math.sqrt(Math.max(0, 1 - d * d / c / c)), cz + cz * d * Math.sin(a));
	}

	// ---- plafonds plats ; retrait et hauteur depuis le bas des poutres

	private static final double[][] GRADINS = {{0, 0}, {0.17, 0}, {0.20, 0.06}, {0.26, 0.06}, {0.29, 0.14}, {0.42, 0.20}, {0.45, 0.30}, {0.50, 0.30}, {0.56, 0.44}};
	private static final int[] MG = {NERVURE, FILET, FILET, NERVURE, NERVURE, FILET, FILET, NERVURE};

	/** Gradins autour d'un polygone convexe vu de dessous. */
	private static void gradins(Geo g, double[][] p, double k, double y, int fond) {
		int n = p.length;
		double[][] a = p;
		for (int e = 0; e + 1 < GRADINS.length; e++) {
			double[][] b = rentrer(p, GRADINS[e + 1][0] * k);
			double y0 = y + GRADINS[e][1], y1 = y + GRADINS[e + 1][1];
			double cx = 0, cz = 0;
			for (double[] q : p) {
				cx += q[0] / n;
				cz += q[1] / n;
			}
			for (int i = 0; i < n; i++) {
				int j = (i + 1) % n;
				g.quad(v(a[i][0], y0, a[i][1]), v(a[j][0], y0, a[j][1]), v(b[j][0], y1, b[j][1]), v(b[i][0], y1, b[i][1]), MG[e], v((cx - (a[i][0] + a[j][0]) / 2) * (y1 - y0), -0.05, (cz - (a[i][1] + a[j][1]) / 2) * (y1 - y0)));
			}
			a = b;
		}
		double yf = y + GRADINS[GRADINS.length - 1][1];
		for (int i = 1; i + 1 < n; i += 2) {
			int j = Math.min(i + 2, n - 1);
			g.quad(v(a[0][0], yf, a[0][1]), v(a[i][0], yf, a[i][1]), v(a[i + 1][0], yf, a[i + 1][1]), v(a[j][0], yf, a[j][1]), fond, v(0, -1, 0));
		}
	}

	private static double[][] rentrer(double[][] p, double r) {
		int n = p.length;
		double aire = 0;
		for (int i = 0; i < n; i++) aire += p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1];
		double s = Math.signum(aire);
		double[][] q = new double[n][];
		for (int i = 0; i < n; i++) {
			double[] a = p[(i + n - 1) % n], b = p[i], c = p[(i + 1) % n];
			double ax = b[0] - a[0], az = b[1] - a[1], bx = c[0] - b[0], bz = c[1] - b[1], la = Math.hypot(ax, az), lb = Math.hypot(bx, bz);
			double k = 1 + (ax * bx + az * bz) / la / lb;
			q[i] = new double[] {b[0] + (-az / la - bz / lb) * s / k * r, b[1] + (ax / la + bx / lb) * s / k * r};
		}
		return q;
	}

	private static void plats(Geo g, double sa, double sb, double h) {
		int na = Math.max(1, (int) Math.round(sa / 2)), nb = Math.max(1, (int) Math.round(sb / 3));
		double pa = sa / na, pb = sb / nb, y = h - 0.5;
		for (int i = 0; i < na; i++) for (int k = 0; k < nb; k++) {
			double x = i * pa, z = k * pb, t = Math.min(1, Math.min(pa, pb) / 1.6);
			gradins(g, new double[][] {{x, z}, {x + pa, z}, {x + pa, z + pb}, {x, z + pb}}, t, y, ACCENT);
			g.tourner(x + pa / 2, y + 0.26, z + pb / 2, 8, t, NERVURE, 0, 0, -1, 0.6, 1.4, FILET, 1.6, 1.8, FILET, 2, 3, -1, 2.8, 3.4, -1);
		}
	}

	private static void octogones(Geo g, double sa, double sb, double h) {
		int na = Math.max(1, (int) Math.round(sa / 2.75)), nb = Math.max(1, (int) Math.round(sb / 2.75));
		double pa = sa / na, pb = sb / nb, y = h - 0.5, t = 0.2929;
		for (int i = 0; i < na; i++) for (int k = 0; k < nb; k++) {
			double x = i * pa, z = k * pb, a = pa * t, b = pb * t, e = Math.min(1, Math.min(pa, pb) / 2.4);
			gradins(g, new double[][] {{x + a, z}, {x + pa - a, z}, {x + pa, z + b}, {x + pa, z + pb - b}, {x + pa - a, z + pb}, {x + a, z + pb}, {x, z + pb - b}, {x, z + b}}, e, y, ACCENT);
			g.tourner(x + pa / 2, y + 0.16, z + pb / 2, 8, e, NERVURE, 0, 0, -1, 0.8, 2, FILET, 2, 2.6, FILET, 2.6, 4, -1, 3.6, 5, -1, 4.4, 5, -1);
			// losange a chaque angle, quart par quart
			for (int c = 0; c < 4; c++) {
				double cx = c % 2 == 0 ? x : x + pa, cz = c < 2 ? z : z + pb, u = c % 2 == 0 ? a : -a, w = c < 2 ? b : -b;
				double[][] niv = {{1, 0}, {0.72, 0}, {0.66, 0.06}, {0.56, 0.06}, {0.50, 0.16}};
				int[] m = {NERVURE, FILET, FILET, NERVURE};
				for (int q = 0; q < 4; q++) g.quad(v(cx + u * niv[q][0], y + niv[q][1], cz), v(cx, y + niv[q][1], cz + w * niv[q][0]), v(cx, y + niv[q + 1][1], cz + w * niv[q + 1][0]), v(cx + u * niv[q + 1][0], y + niv[q + 1][1], cz), m[q], v(-u * (niv[q + 1][1] - niv[q][1]), -0.02, -w * (niv[q + 1][1] - niv[q][1])));
				g.quad(v(cx + u * 0.5, y + 0.16, cz), v(cx, y + 0.16, cz + w * 0.5), v(cx, y + 0.16, cz), v(cx, y + 0.16, cz), CHAMP, v(0, -1, 0));
			}
		}
	}
}
