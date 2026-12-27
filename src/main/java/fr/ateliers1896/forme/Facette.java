package fr.ateliers1896.forme;

import java.util.ArrayList;
import java.util.List;

/** Une face prete a dessiner dans un bloc tel qu'il est pose. cote : ordre de Direction (bas, haut, nord, sud, ouest, est), ou -1 si elle n'est pas au bord. */
public record Facette(float[] p, float[] uv, float nx, float ny, float nz, int m, float nuance, int bord) {
	/** Tourne les faces d'un bloc autour de son axe : meme sens que Voute.TOUR, miroir d'abord. */
	public static List<Facette> poser(List<Geo.Face> faces, int tour, boolean miroir) {
		List<Facette> r = new ArrayList<>(faces.size());
		for (Geo.Face f : faces) {
			double[][] p = new double[4][];
			for (int i = 0; i < 4; i++) {
				int s = miroir ? 3 - i : i;
				double x = miroir ? 1 - f.p[s][0] : f.p[s][0], z = f.p[s][2];
				for (int t = 0; t < tour; t++) {
					double c = x;
					x = 1 - z;
					z = c;
				}
				p[i] = new double[] {x, f.p[s][1], z};
			}
			double[] n = Geo.croix(Geo.moins(p[2], p[0]), Geo.moins(p[3], p[1]));
			double l = Math.sqrt(Geo.scal(n, n));
			for (int i = 0; i < 3; i++) n[i] /= l;
			int axe = Math.abs(n[1]) >= Math.abs(n[0]) - 1e-6 && Math.abs(n[1]) >= Math.abs(n[2]) - 1e-6 ? 1 : Math.abs(n[2]) >= Math.abs(n[0]) - 1e-6 ? 2 : 0;
			boolean plus = n[axe] > 0;
			float[] uv = new float[8], q = new float[12];
			for (int i = 0; i < 4; i++) {
				for (int a = 0; a < 3; a++) q[3 * i + a] = (float) p[i][a];
				if (f.uv != null) {
					double[] w = f.uv[miroir ? 3 - i : i];
					uv[2 * i] = (float) w[0];
					uv[2 * i + 1] = (float) w[1];
				} else {
					double x = p[i][0], y = p[i][1], z = p[i][2];
					uv[2 * i] = (float) (axe == 1 ? x : axe == 2 ? plus ? x : 1 - x : plus ? 1 - z : z);
					uv[2 * i + 1] = (float) (axe == 1 ? plus ? z : 1 - z : 1 - y);
				}
			}
			for (int a = 0; a < 2; a++) {
				float lo = 9, hi = -9;
				for (int i = 0; i < 4; i++) {
					lo = Math.min(lo, uv[2 * i + a]);
					hi = Math.max(hi, uv[2 * i + a]);
				}
				float d = hi - lo > 1 ? -lo : lo < 0 ? -lo : hi > 1 ? 1 - hi : 0, k = hi - lo > 1 ? 1 / (hi - lo) : 1;
				for (int i = 0; i < 4; i++) uv[2 * i + a] = Math.max(0, Math.min(1, (uv[2 * i + a] + d) * k));
			}
			int bord = -1;
			for (int a = 0; a < 3 && bord < 0; a++) for (int v = 0; v < 2; v++) {
				boolean tous = Math.abs(n[a]) > 0.999 && (n[a] > 0) == (v == 1);
				for (int i = 0; i < 4 && tous; i++) tous = Math.abs(p[i][a] - v) < 1e-4;
				if (tous) for (int i = 0; i < 4 && tous; i++) for (int b = 0; b < 3; b++) tous &= p[i][b] > -1e-4 && p[i][b] < 1.0001;
				if (tous) bord = (a == 1 ? 0 : a == 2 ? 2 : 4) + v;
			}
			r.add(new Facette(q, uv, (float) n[0], (float) n[1], (float) n[2], f.m, f.nuance, bord));
		}
		return List.copyOf(r);
	}

	/** Place du point touche dans l'image de la face, pour un rectangle : {u, v}. k vient de {@link #toucher}. */
	public double[] placer(double[] o, double[] d, double k) {
		double[] h = {o[0] + d[0] * k - p[0], o[1] + d[1] * k - p[1], o[2] + d[2] * k - p[2]}, a = {p[3] - p[0], p[4] - p[1], p[5] - p[2]}, b = {p[9] - p[0], p[10] - p[1], p[11] - p[2]};
		double s = Geo.scal(h, a) / Geo.scal(a, a), t = Geo.scal(h, b) / Geo.scal(b, b);
		return new double[] {uv[0] + s * (uv[2] - uv[0]) + t * (uv[6] - uv[0]), uv[1] + s * (uv[3] - uv[1]) + t * (uv[7] - uv[1])};
	}

	/** Distance a laquelle un rayon touche la face, ou l'infini. Coordonnees du bloc. */
	public double toucher(double[] o, double[] d) {
		double best = Double.POSITIVE_INFINITY;
		for (int t = 0; t < 2; t++) {
			int b = t + 1, c = t + 2;
			double[] a = {p[0], p[1], p[2]}, e = {p[3 * b] - a[0], p[3 * b + 1] - a[1], p[3 * b + 2] - a[2]}, f = {p[3 * c] - a[0], p[3 * c + 1] - a[1], p[3 * c + 2] - a[2]}, h = Geo.croix(d, f);
			double det = Geo.scal(e, h);
			if (Math.abs(det) < 1e-12) continue;
			double[] s = Geo.moins(o, a), q = Geo.croix(s, e);
			double u = Geo.scal(s, h) / det, v = Geo.scal(d, q) / det, k = Geo.scal(f, q) / det;
			if (u >= -1e-6 && v >= -1e-6 && u + v <= 1.000001 && k > 1e-6) best = Math.min(best, k);
		}
		return best;
	}
}
