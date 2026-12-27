package fr.ateliers1896.forme;

import java.util.ArrayList;
import java.util.List;

/** Assemble des faces libres (inclinees, courbes) en blocs. Aucune dependance au jeu. */
public final class Geo {
	/** Une face de quatre points, tournee vers l'exterieur. uv vaut null quand la texture se projette a plat. */
	public static final class Face {
		public double[][] p;
		public double[][] uv;
		public int m;
		public float nuance = 1;

		double[] normale() {
			return croix(moins(p[2], p[0]), moins(p[3], p[1]));
		}
	}

	/** Place un point (u, v, w) d'un balayage dans l'espace : v est la hauteur, w l'epaisseur. */
	public interface Plan {
		double[] point(double u, double v, double w);
	}

	public static final Plan DROIT = (u, v, w) -> new double[] {u, v, w};
	public final List<Face> faces;
	private final double[] t;
	/** 0 : les voutes du compas. 1 : fil du bois droit. 2 : fil droit et formes a pans plats. */
	final int style;
	/** Appliquee aux faces suivantes. */
	public float nuance = 1;

	public Geo() {
		this(0);
	}

	public Geo(int style) {
		this(new ArrayList<>(), new double[] {1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0}, style);
	}

	private Geo(List<Face> faces, double[] t, int style) {
		this.faces = faces;
		this.t = t;
		this.style = style;
	}

	/** Repere local : tour quarts de tour vus de dessus, x retourne si miroir, echelle k. */
	public Geo at(double x, double y, double z, int tour, boolean miroir, double k) {
		double c = tour == 0 ? 1 : tour == 2 ? -1 : 0, q = tour == 1 ? -1 : tour == 3 ? 1 : 0, s = miroir ? -k : k;
		double[] n = new double[12], a = lin(s * c, 0, s * q), b = lin(0, k, 0), d = lin(-k * q, 0, k * c), o = pt(new double[] {x, y, z});
		for (int i = 0; i < 3; i++) {
			n[i] = a[i];
			n[3 + i] = b[i];
			n[6 + i] = d[i];
			n[9 + i] = o[i];
		}
		return new Geo(faces, n, style);
	}

	public Geo at(double x, double y, double z) {
		return at(x, y, z, 0, false, 1);
	}

	/** Repere du dessous d'un bloc : la face avant regarde vers le bas. */
	public Geo dessous() {
		double[] n = t.clone(), b = lin(0, 0, 1), d = lin(0, -1, 0);
		for (int i = 0; i < 3; i++) {
			n[3 + i] = b[i];
			n[6 + i] = d[i];
		}
		return new Geo(faces, n, style);
	}

	/** Repere incline : y monte de k par bloc vers la droite. */
	public Geo pente(double k) {
		double[] n = t.clone(), a = lin(1, k, 0), o = pt(new double[] {0, k < 0 ? -k : 0, 0});
		for (int i = 0; i < 3; i++) {
			n[i] = a[i];
			n[9 + i] = o[i];
		}
		return new Geo(faces, n, style);
	}

	private double[] lin(double x, double y, double z) {
		return new double[] {t[0] * x + t[3] * y + t[6] * z, t[1] * x + t[4] * y + t[7] * z, t[2] * x + t[5] * y + t[8] * z};
	}

	private double[] pt(double[] p) {
		double[] r = lin(p[0], p[1], p[2]);
		for (int i = 0; i < 3; i++) r[i] += t[9 + i];
		return r;
	}

	public static double[] v(double x, double y, double z) {
		return new double[] {x, y, z};
	}

	static double[] moins(double[] a, double[] b) {
		return new double[] {a[0] - b[0], a[1] - b[1], a[2] - b[2]};
	}

	static double[] croix(double[] a, double[] b) {
		return new double[] {a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]};
	}

	static double scal(double[] a, double[] b) {
		return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
	}

	/** ref indique grossierement l'exterieur ; m negatif : face jamais vue, non dessinee. */
	public void quad(double[] a, double[] b, double[] c, double[] d, int m, double[][] uv, double[] ref) {
		if (m < 0) return;
		boolean ombre = m == Atelier.S;
		if (ombre) m = Atelier.P;
		Face f = new Face();
		f.p = new double[][] {pt(a), pt(b), pt(c), pt(d)};
		f.uv = uv;
		f.m = m;
		f.nuance = ombre ? nuance * 0.5f : nuance;
		double[] n = f.normale();
		if (scal(n, n) < 1e-12) return;
		if (scal(n, lin(ref[0], ref[1], ref[2])) < 0) {
			f.p = new double[][] {f.p[0], f.p[3], f.p[2], f.p[1]};
			if (uv != null) f.uv = new double[][] {uv[0], uv[3], uv[2], uv[1]};
		}
		faces.add(f);
	}

	public void quad(double[] a, double[] b, double[] c, double[] d, int m, double[] ref) {
		quad(a, b, c, d, m, null, ref);
	}

	/** Rectangle vertical face a z croissant. */
	public void plan(double x0, double y0, double x1, double y1, double z, int m) {
		quad(v(x0, y0, z), v(x1, y0, z), v(x1, y1, z), v(x0, y1, z), m, v(0, 0, 1));
	}

	/** Rectangle horizontal, vers le haut ou le bas. */
	public void sol(double x0, double z0, double x1, double z1, double y, int m, boolean haut) {
		quad(v(x0, y, z0), v(x1, y, z0), v(x1, y, z1), v(x0, y, z1), m, v(0, haut ? 1 : -1, 0));
	}

	public void boite(double x0, double y0, double z0, double x1, double y1, double z1, int m) {
		plan(x0, y0, x1, y1, z1, m);
		quad(v(x0, y0, z0), v(x1, y0, z0), v(x1, y1, z0), v(x0, y1, z0), m, v(0, 0, -1));
		sol(x0, z0, x1, z1, y1, m, true);
		sol(x0, z0, x1, z1, y0, m, false);
		quad(v(x0, y0, z0), v(x0, y0, z1), v(x0, y1, z1), v(x0, y1, z0), m, v(-1, 0, 0));
		quad(v(x1, y0, z0), v(x1, y0, z1), v(x1, y1, z1), v(x1, y1, z0), m, v(1, 0, 0));
	}

	/** Convertit des pixels en blocs. */
	public static double[][] px(double... l) {
		double[][] r = new double[l.length / 2][];
		for (int i = 0; i < r.length; i++) r[i] = new double[] {l[2 * i] / 16, l[2 * i + 1] / 16};
		return r;
	}

	public static int[] uni(int m, int n) {
		int[] r = new int[n];
		java.util.Arrays.fill(r, m);
		return r;
	}

	/**
	 * Fait glisser un profil ferme le long d'un chemin plan. Le profil est donne en (n, w) : n a gauche du sens de marche, w en epaisseur.
	 * mats : une matiere par arete du profil. La texture suit le chemin.
	 */
	public void balayer(List<double[]> chemin, double[][] profil, int[] mats, boolean ferme, boolean bouts, Plan plan) {
		int n = chemin.size(), k = profil.length;
		double[][] ecart = new double[n][];
		double[][][] r = new double[n][k][], dehors = new double[n][k][];
		double[] longueur = new double[n], per = new double[k + 1];
		double aire = 0;
		for (int j = 0; j < k; j++) {
			double[] a = profil[j], b = profil[(j + 1) % k];
			aire += a[0] * b[1] - b[0] * a[1];
			per[j + 1] = per[j] + Math.hypot(a[0] - b[0], a[1] - b[1]);
		}
		double sens = aire > 0 ? 1 : -1;
		boolean double_ = ferme && dist(chemin.get(0), chemin.get(n - 1)) < 1e-9;
		for (int i = 0; i < n; i++) {
			if (i > 0) longueur[i] = longueur[i - 1] + dist(chemin.get(i), chemin.get(i - 1));
			double[] p = chemin.get(i), av = i > 0 ? chemin.get(i - 1) : ferme ? chemin.get(double_ ? n - 2 : n - 1) : null, ap = i < n - 1 ? chemin.get(i + 1) : ferme ? chemin.get(double_ ? 1 : 0) : null;
			if (av == null) av = new double[] {2 * p[0] - ap[0], 2 * p[1] - ap[1]};
			if (ap == null) ap = new double[] {2 * p[0] - av[0], 2 * p[1] - av[1]};
			double la = Math.max(1e-12, dist(p, av)), lb = Math.max(1e-12, dist(ap, p));
			double nax = -(p[1] - av[1]) / la, nay = (p[0] - av[0]) / la, nbx = -(ap[1] - p[1]) / lb, nby = (ap[0] - p[0]) / lb, q = Math.max(0.35, 1 + nax * nbx + nay * nby);
			double vx = (nax + nbx) / q, vy = (nay + nby) / q;
			ecart[i] = new double[] {vx, vy};
			for (int j = 0; j < k; j++) {
				double[] a = profil[j], b = profil[(j + 1) % k];
				r[i][j] = plan.point(p[0] + vx * a[0], p[1] + vy * a[0], a[1]);
				double en = (b[1] - a[1]) * sens, ew = -(b[0] - a[0]) * sens, l = Math.max(1e-9, Math.hypot(en, ew)) * 1000;
				dehors[i][j] = moins(plan.point(p[0] + vx * (a[0] + en / l), p[1] + vy * (a[0] + en / l), a[1] + ew / l), r[i][j]);
			}
		}
		int tours = ferme && !double_ ? n : n - 1;
		for (int i = 0; i < tours; i++) {
			int s = (i + 1) % n;
			double l0 = longueur[i], l1 = s == 0 ? l0 + dist(chemin.get(i), chemin.get(0)) : longueur[s];
			double pas = Math.max(1e-6, l1 - l0), base = l0 - Math.floor(l0);
			if (base + pas > 1) base = Math.max(0, 1 - pas);
			for (int j = 0; j < k; j++) {
				double u0 = per[j] % 1, u1 = u0 + per[j + 1] - per[j];
				if (u1 > 1) {
					u0 = Math.max(0, u0 - (u1 - 1));
					u1 = 1;
				}
				// au-dela d'un bloc, la decoupe repartit la texture
				double[][] uv = pas > 1.001 ? null : new double[][] {{u0, base}, {u0, base + pas}, {u1, base + pas}, {u1, base}};
				if (style > 0 && uv != null) {
					// le fil reste droit : chaque coin prend sa vraie position le long du chemin
					double[] A = chemin.get(i), B = chemin.get(s);
					double tx = (B[0] - A[0]) / pas, ty = (B[1] - A[1]) / pas;
					int[] q = {i, s, s, i}, w = {j, j, (j + 1) % k, (j + 1) % k};
					for (int e = 0; e < 4; e++) {
						double[] V = ecart[q[e]];
						uv[e][1] += (V[0] * tx + V[1] * ty) * profil[w[e]][0];
					}
				}
				quad(r[i][j], r[s][j], r[s][(j + 1) % k], r[i][(j + 1) % k], mats[j], uv, dehors[i][j]);
			}
		}
		if (bouts && !ferme) for (int e = 0; e < 2; e++) {
			int i = e == 0 ? 0 : n - 1;
			double[] a = chemin.get(e == 0 ? 0 : n - 1), b = chemin.get(e == 0 ? 1 : n - 2), c = plan.point(a[0], a[1], 0), ref = moins(c, plan.point(b[0], b[1], 0)), milieu = new double[3];
			for (double[] z : r[i]) for (int q = 0; q < 3; q++) milieu[q] += z[q] / k;
			for (int j = 0; j < k; j++) quad(milieu, r[i][j], r[i][(j + 1) % k], r[i][(j + 1) % k], mats[0] < 0 ? mats[1] : mats[0], ref);
		}
	}

	public void balayer(List<double[]> chemin, double[][] profil, int m, boolean ferme, boolean bouts, Plan plan) {
		balayer(chemin, profil, uni(m, profil.length), ferme, bouts, plan);
	}

	static double dist(double[] a, double[] b) {
		return Math.hypot(a[0] - b[0], a[1] - b[1]);
	}

	/** Solide tourne a pans. l : hauteur, rayon, matiere (-1 : celle par defaut), en pixels, de bas en haut. */
	/** Section carree a angles abattus : les grandes faces suivent la grille, la texture y tombe droit. */
	private void pansPlats(double x, double y, double z, double k, int defaut, double... l) {
		double v0 = 0;
		for (int e = 0; e + 5 < l.length; e += 3) {
			double y0 = y + l[e] * k / 16, y1 = y + l[e + 3] * k / 16, r0 = l[e + 1] * k / 16 * 0.94, r1 = l[e + 4] * k / 16 * 0.94;
			int m = l[e + 5] < 0 ? defaut : (int) l[e + 5];
			for (int i = 0; i < 4; i++) {
				Geo q = at(x, 0, z, i, false, 1);
				double a = 0.62, h = Math.hypot(y1 - y0, r1 - r0), b0 = Math.max(0, 1 - y0 + Math.floor(y0)), b1 = b0 - h;
				if (b1 < 0) {
					b0 -= b1;
					b1 = 0;
				}
				boolean droit = h < 1.001;
				q.quad(v(-a * r0, y0, r0), v(a * r0, y0, r0), v(a * r1, y1, r1), v(-a * r1, y1, r1), m, droit ? new double[][] {{0.5 - a * r0, b0}, {0.5 + a * r0, b0}, {0.5 + a * r1, b1}, {0.5 - a * r1, b1}} : null, v(0, r0 - r1, y1 - y0 + 1e-9));
				double c0 = r0 * (1 - a) / Math.sqrt(2), c1 = r1 * (1 - a) / Math.sqrt(2);
				q.quad(v(a * r0, y0, r0), v(r0, y0, a * r0), v(r1, y1, a * r1), v(a * r1, y1, r1), m, droit ? new double[][] {{0.2 - c0, b0}, {0.2 + c0, b0}, {0.2 + c1, b1}, {0.2 - c1, b1}} : null, v(y1 - y0 + 1e-9, 2 * (r0 - r1), y1 - y0 + 1e-9));
			}
		}
	}


	public void tourner(double x, double y, double z, int pans, double k, int defaut, double... l) {
		if (style == 2 && pans >= 6) {
			pansPlats(x, y, z, k, defaut, l);
			return;
		}
		double rot = Math.PI / pans, f = k / 16 / Math.cos(Math.PI / pans);
		for (int e = 0; e + 5 < l.length; e += 3) {
			double y0 = y + l[e] * k / 16, y1 = y + l[e + 3] * k / 16, r0 = l[e + 1] * f, r1 = l[e + 4] * f;
			int m = l[e + 5] < 0 ? defaut : (int) l[e + 5];
			double haut = Math.hypot(y1 - y0, (r1 - r0) * Math.cos(Math.PI / pans)), large = Math.min(1, 2 * Math.max(r0, r1) * Math.sin(Math.PI / pans)), v0 = ((-y1 % 1) + 1) % 1;
			if (v0 + haut > 1) v0 = Math.max(0, 1 - haut);
			boolean plat = haut > 1 || Math.abs(y1 - y0) < 0.3 * Math.abs(r1 - r0);
			for (int i = 0; i < pans; i++) {
				double a = 2 * Math.PI * i / pans + rot, b = a + 2 * Math.PI / pans, c0 = Math.cos(a), s0 = Math.sin(a), c1 = Math.cos(b), s1 = Math.sin(b), u0 = (i * 0.37) % 1 * (1 - large);
				if (style > 0 && !plat) {
					double h0 = r0 * Math.sin(Math.PI / pans), h1 = r1 * Math.sin(Math.PI / pans);
					quad(v(x + c0 * r0, y0, z + s0 * r0), v(x + c0 * r1, y1, z + s0 * r1), v(x + c1 * r1, y1, z + s1 * r1), v(x + c1 * r0, y0, z + s1 * r0), m, new double[][] {{0.5 - h0, v0 + haut}, {0.5 - h1, v0}, {0.5 + h1, v0}, {0.5 + h0, v0 + haut}}, v((c0 + c1) * (y1 - y0), 2 * (r0 - r1), (s0 + s1) * (y1 - y0)));
					continue;
				}
				quad(v(x + c0 * r0, y0, z + s0 * r0), v(x + c0 * r1, y1, z + s0 * r1), v(x + c1 * r1, y1, z + s1 * r1), v(x + c1 * r0, y0, z + s1 * r0), m,
						plat ? null : new double[][] {{u0, v0 + haut}, {u0, v0}, {u0 + large, v0}, {u0 + large, v0 + haut}}, v((c0 + c1) * (y1 - y0), 2 * (r0 - r1), (s0 + s1) * (y1 - y0)));
			}
		}
	}

	/** Cadre a onglets autour d'un rectangle. l : retrait, saillie, matiere, en pixels. Les cotes qui continuent n'ont pas de retrait. */
	public void cadre(double x0, double y0, double x1, double y1, double z, boolean g, boolean d, boolean h, boolean b, int centre, double... l) {
		double[] s = {b ? 0 : 1, d ? 0 : 1, h ? 0 : 1, g ? 0 : 1};
		double[][] a = null;
		double za = 0;
		for (int e = 0; e < l.length; e += 3) {
			double r = l[e] / 16, zz = z + l[e + 1] / 16;
			double[][] q = {v(x0 + r * s[3], y0 + r * s[0], zz), v(x1 - r * s[1], y0 + r * s[0], zz), v(x1 - r * s[1], y1 - r * s[2], zz), v(x0 + r * s[3], y1 - r * s[2], zz)};
			if (a != null) for (int i = 0; i < 4; i++) {
				if (s[i] == 0) continue;
				int j = (i + 1) % 4;
				double dr = (l[e] - l[e - 3]) / 16, dz = zz - za;
				double[] ref = v(i == 1 ? dz : i == 3 ? -dz : 0, i == 0 ? -dz : i == 2 ? dz : 0, dr);
				double w = Math.hypot(dr, dz), u0 = Math.min(1 - w, l[e - 3] / 16);
				// le fil du bois suit le montant ou la traverse
				double[] p0 = a[i], p1 = a[j], p2 = q[j], p3 = q[i];
				int axe = i % 2 == 0 ? 0 : 1;
				double org = Math.floor(Math.min(p0[axe], p1[axe]) + 1e-6);
				double[][] uv = Math.abs(p0[axe] - p1[axe]) > 1.001 ? null : new double[][] {{u0, c01(p0[axe] - org)}, {u0, c01(p1[axe] - org)}, {u0 + w, c01(p2[axe] - org)}, {u0 + w, c01(p3[axe] - org)}};
				quad(p0, p1, p2, p3, (int) l[e + 2], uv, ref);
			}
			a = q;
			za = zz;
		}
		if (centre >= 0) quad(a[0], a[1], a[2], a[3], centre, v(0, 0, 1));
	}

	private static double c01(double x) {
		return Math.max(0, Math.min(1, x));
	}

	// --- courbes

	public static List<double[]> arc(double cx, double cy, double rx, double ry, double a0, double a1, int n) {
		List<double[]> r = new ArrayList<>();
		for (int i = 0; i <= n; i++) {
			double a = a0 + (a1 - a0) * i / n;
			r.add(new double[] {cx + rx * Math.cos(a), cy + ry * Math.sin(a)});
		}
		return r;
	}

	public static List<double[]> bezier(int n, double... p) {
		List<double[]> r = new ArrayList<>();
		for (int i = 0; i <= n; i++) {
			double t = (double) i / n, s = 1 - t, a = s * s * s, b = 3 * s * s * t, c = 3 * s * t * t, d = t * t * t;
			r.add(new double[] {a * p[0] + b * p[2] + c * p[4] + d * p[6], a * p[1] + b * p[3] + c * p[5] + d * p[7]});
		}
		return r;
	}

	/** Arc brise de x0 a x1 ; f : rayon en part de la largeur. */
	public static List<double[]> ogive(double x0, double x1, double y, double f, int n) {
		double w = x1 - x0, r = w * f, a = Math.acos((r - w / 2) / r);
		List<double[]> l = new ArrayList<>();
		for (int i = 0; i <= n; i++) l.add(new double[] {x0 + r - r * Math.cos(a * i / n), y + r * Math.sin(a * i / n)});
		for (int i = n - 1; i >= 0; i--) l.add(new double[] {x0 + x1 - l.get(i)[0], l.get(i)[1]});
		return l;
	}

	public static List<double[]> ligne(double... p) {
		List<double[]> r = new ArrayList<>();
		for (int i = 0; i < p.length; i += 2) r.add(new double[] {p[i], p[i + 1]});
		return r;
	}

	// --- decoupe en blocs

	/** Repartit les faces dans lx x ly x lz blocs. Ce qui depasse reste au bloc du bord ; si strict, on le jette en largeur et en profondeur. */
	@SuppressWarnings("unchecked")
	public List<Face>[] decouper(int lx, int ly, int lz, boolean strict) {
		List<Face>[] r = new List[lx * ly * lz];
		for (int i = 0; i < r.length; i++) r[i] = new ArrayList<>();
		int[] dim = {lx, ly, lz};
		for (Face f : faces) {
			List<double[][]> polys = new ArrayList<>();
			double[][] p = new double[4][5];
			for (int i = 0; i < 4; i++) {
				System.arraycopy(f.p[i], 0, p[i], 0, 3);
				if (f.uv != null) System.arraycopy(f.uv[i], 0, p[i], 3, 2);
			}
			polys.add(p);
			for (int axe = 0; axe < 3; axe++) {
				boolean net = strict && axe != 1;
				List<double[][]> suite = new ArrayList<>();
				for (double[][] q : polys) {
					double lo = 1e9, hi = -1e9;
					for (double[] z : q) {
						lo = Math.min(lo, z[axe]);
						hi = Math.max(hi, z[axe]);
					}
					int de = Math.max(net ? 0 : 1, (int) Math.floor(lo + 1e-7) + 1), a = Math.min(net ? dim[axe] : dim[axe] - 1, (int) Math.ceil(hi - 1e-7) - 1);
					if (net && lo < -1e-7) de = 0;
					double[][] reste = q;
					for (int c = de; c <= a && reste != null; c++) {
						double[][] bas = couper(reste, axe, c, false);
						reste = couper(reste, axe, c, true);
						if (bas != null) suite.add(bas);
					}
					if (reste != null) suite.add(reste);
				}
				polys = suite;
			}
			double[] n = f.normale();
			double l = Math.sqrt(scal(n, n));
			for (double[][] q : polys) {
				int[] c = new int[3];
				boolean dehors = false;
				for (int axe = 0; axe < 3; axe++) {
					double m = 0;
					for (double[] z : q) m += z[axe] / q.length;
					c[axe] = (int) Math.floor(m - n[axe] / l * 1e-4);
					if (c[axe] < 0 || c[axe] >= dim[axe]) {
						dehors |= axe != 1;
						c[axe] = Math.max(0, Math.min(dim[axe] - 1, c[axe]));
					}
				}
				if (strict && dehors) continue;
				for (int i = 1; i + 1 < q.length; i += 2) {
					double[][] s = {q[0], q[i], q[i + 1], q[Math.min(i + 2, q.length - 1)]};
					Face g = new Face();
					g.p = new double[4][3];
					if (f.uv != null) g.uv = new double[4][2];
					for (int z = 0; z < 4; z++) {
						for (int axe = 0; axe < 3; axe++) g.p[z][axe] = s[z][axe] - c[axe];
						if (f.uv != null) System.arraycopy(s[z], 3, g.uv[z], 0, 2);
					}
					g.m = f.m;
					g.nuance = f.nuance;
					double[] h = g.normale();
					if (scal(h, h) > 1e-12) r[c[0] + lx * (c[1] + ly * c[2])].add(g);
				}
			}
		}
		return r;
	}

	private static double[][] couper(double[][] p, int axe, double c, boolean dessus) {
		List<double[]> r = new ArrayList<>();
		double s = dessus ? 1 : -1;
		for (int i = 0; i < p.length; i++) {
			double[] a = p[i], b = p[(i + 1) % p.length];
			double da = (a[axe] - c) * s, db = (b[axe] - c) * s;
			if (da >= -1e-9) r.add(a);
			if (da > 1e-9 && db < -1e-9 || da < -1e-9 && db > 1e-9) {
				double t = da / (da - db);
				double[] m = new double[5];
				for (int k = 0; k < 5; k++) m[k] = a[k] + (b[k] - a[k]) * t;
				r.add(m);
			}
		}
		double max = 0;
		for (double[] z : r) max = Math.max(max, (z[axe] - c) * s);
		return r.size() < 3 || max < 1e-7 ? null : r.toArray(new double[0][]);
	}

	/** Recopie des faces deja faites dans ce repere. */
	public void ajouter(List<Face> l) {
		for (Face f : l) {
			double n0 = nuance;
			double[] n = f.normale();
			nuance = f.nuance;
			quad(f.p[0], f.p[1], f.p[2], f.p[3], f.m, f.uv, n);
			nuance = (float) n0;
		}
	}
}
