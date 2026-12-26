package fr.ateliers1896.compas;

import static fr.ateliers1896.compas.Dessin.ACCENT;
import static fr.ateliers1896.compas.Dessin.CHAMP;
import static fr.ateliers1896.compas.Dessin.FILET;
import static fr.ateliers1896.compas.Dessin.FLAMME;
import static fr.ateliers1896.compas.Dessin.NERVURE;
import static fr.ateliers1896.compas.Dessin.PLOMB;
import static fr.ateliers1896.compas.Dessin.VERRE;

/** Les formes ajourees, point par point, en pixels. Tous les dessins sont originaux. Aucune dependance au jeu. */
final class Sculpture {
	private static final int VIDE = -1;
	/** Hauteur d'une porte de deux blocs. */
	private static final int PORTE = 32;

	private Sculpture() {
	}

	static int lire(Dessin d, double x, double y, double z) {
		double l = d.lx * 16, h = d.rangs * 16;
		return switch (d.forme) {
			case CHARPENTE -> charpente(d, x, y, z, h);
			case PENDENTIFS -> pendentifs(d, x, y, z, h);
			case VERRIERE_PORTE -> verriere(l, h, x, y, Math.abs(z - 8), d.lx % 2 == 1 ? 8 : 16);
			case VERRIERE -> verriere(l, h, x, y, Math.abs(z - 8), 0);
			case LANCETTES -> lancettes(l, h, x, y, Math.abs(z - 8));
			case CLOISON -> cloison(l, h, x, y, Math.abs(z - 8), d.lx % 2 == 1 ? 8 : 16);
			case PORTAIL -> portail(l, h, x, y, Math.abs(z - 8), d.lx % 2 == 1 ? 8 : 16);
			case PANNEAUX -> panneaux(l, h, x, y, z);
			case ARCATURE -> arcature(l, h, x, y, z);
			case BOISERIE -> boiserie(l, h, x, y, z);
			case APPLIQUE -> applique(x - 8, y, z);
			case RAMPE, RAMPE_PLEINE, RAMPE_LAMBRIS -> rampe(d, l, x, y, z);
			case LANTERNE -> lanterne(h, x - 8, y, z - 8);
			case LUSTRE_ROUE -> roue(h, x - 24, y, z - 24);
			case LUSTRE_BRAS -> bras(h, x - 40, y, z - 40);
			default -> VIDE;
		};
	}

	// --- charpentes

	private static int charpente(Dessin d, double a, double y, double b, double h) {
		double r = d.sx / 2, u = Math.abs(a - r), base = h - 12 - d.montee;
		double pas = d.sz / Math.max(1, Math.round(d.sz / 56)), c = Math.abs(b % pas - pas / 2);
		double rr = Math.hypot(u / r, (y - base) / d.montee);
		if (c < 3.5) {
			if (y >= h - 6 || u > r - 5) return NERVURE;
			if (y >= base && rr <= 1 && rr >= 1 - 6 / r) return NERVURE;
			if (rr > 1 && (u < 2.5 || Math.abs(u - r * 0.55) < 2)) return NERVURE;
			double cle = y - (h - 12);
			if (u < 4 && cle < 1 && cle > -9) return cle < -7 ? u < 2 ? FILET : VIDE : NERVURE;
		}
		// pannes, sabliere, et liens courbes le long des murs
		if (y >= h - 5 && (u < 2.5 || Math.abs(u - r * 0.55) < 2.5 || u > r - 5)) return NERVURE;
		if (u > r - 4) {
			double g = Dessin.bord(b / pas) * pas, rayon = Math.min(pas / 2, h - 5), q = Math.hypot(g * rayon / (pas / 2), y - (h - 5 - rayon));
			if (y > h - 5 - rayon && q <= rayon && q >= rayon - 4) return NERVURE;
		}
		return VIDE;
	}

	private static int pendentifs(Dessin d, double a, double y, double b, double h) {
		double pas = d.sz / Math.max(1, Math.round(d.sz / 64)), c = Math.abs(b % pas - pas / 2);
		if (c > 5) return VIDE;
		double arc = h - 16 - d.montee + d.segment(a), v = y - arc, u = Math.min(a, d.sx - a);
		if (v >= 0 && v < 4 || v >= 9 && v < 13) return c < 4 ? NERVURE : v >= 1 && v < 3 || v >= 10 && v < 12 ? FILET : VIDE;
		int n = Math.max(3, (int) Math.round(d.sx / 26)) | 1;
		double e = Dessin.bord(a / d.sx * (n + 1)) * d.sx / (n + 1);
		if (e < 3 && u > 6 && c < 4 && v > -5) return NERVURE;
		if (e < 1.6 && u > 6 && c < 2 && v > -8) return FILET;
		if (u < 6 - Math.max(0, 6 - y) * 0.6 && c < 4) return NERVURE;
		return VIDE;
	}

	// --- ouvertures : t est la distance au milieu de l'epaisseur

	/** Chambranle d'une porte de deux blocs de haut, posee a la main dans le vide laisse. -2 : rien a dire ici. */
	private static int chambranle(double l, double x, double y, double t, double dw) {
		double u = Math.abs(x - l / 2);
		if (u < dw && y < PORTE) return VIDE;
		if (u < dw + 4 && y < PORTE + 4) return t < 6 ? NERVURE : VIDE;
		if (u < dw + 5.5 && y < PORTE + 5.5) return t < 5 ? FILET : VIDE;
		return -2;
	}

	private static int vitre(double t, boolean plomb) {
		return plomb ? t < 2 ? PLOMB : VIDE : t < 1 ? VERRE : VIDE;
	}

	private static int verriere(double l, double h, double x, double y, double t, double dw) {
		double r = l / 2, ry = Math.min(r, h * 0.6), ys = h - ry, u = Math.abs(x - r);
		double e = (1 - (y > ys ? Math.hypot(u / r, (y - ys) / ry) : u / r)) * r;
		if (e < 0) return CHAMP;
		if (e < 4) return t < 7 ? NERVURE : VIDE;
		if (e < 5) return t < 5 ? FILET : VIDE;
		if (dw > 0) {
			int c = chambranle(l, x, y, t, dw);
			if (c != -2) return c;
			// imposte en demi-lune au-dessus de la porte
			double q = Math.hypot(u, y - PORTE - 4), ri = dw + 5.5;
			if (y > PORTE + 4 && q < ri + 3 && PORTE + 4 + ri < h - 10) {
				if (q > ri) return t < 5 ? NERVURE : VIDE;
				if (q > ri - 1) return t < 3 ? FILET : VIDE;
				double angle = Math.atan2(y - PORTE - 4, u) / Math.PI * 8;
				return q < 4 ? t < 3 ? FILET : VIDE : vitre(t, Dessin.bord(angle) / 8 * Math.PI * q < 0.6 || Math.abs(q - ri * 0.6) < 0.6);
			}
		}
		if (y < 5) return t < 6 ? NERVURE : VIDE;
		double anneau = Math.max(14, r * 0.30);
		// grande rose
		double rose = r * 0.36, cy = dw > 0 ? Math.max(ys, PORTE + 4 + dw + 8.5 + rose + 3) : ys + ry * 0.08, q = Math.hypot(u, y - cy);
		if (rose > 9 && cy + rose < h - anneau && q < rose + 3) {
			if (q > rose) return t < 4 ? NERVURE : VIDE;
			if (q > rose - 1) return t < 3 ? FILET : VIDE;
			if (q < rose * 0.32) return q > rose * 0.32 - 1.5 ? t < 3 ? FILET : VIDE : vitre(t, false);
			double angle = Math.atan2(y - cy, x - r) / Math.PI * 6;
			return vitre(t, Dessin.bord(angle) / 6 * Math.PI * q < 0.6 || Math.abs(q - rose * 0.68) < 0.7);
		}
		// demi-rosace au centre de l'arc, la ou les plombs se rejoindraient
		if (y > ys && r - e < r * 0.2) return r - e > r * 0.2 - 2 ? t < 3 ? FILET : VIDE : vitre(t, false);
		if (r > 30 && e > anneau && e < anneau + 2.5) return t < 3.5 ? NERVURE : VIDE;
		if (y > ys) {
			double ray = r - e, angle = Math.atan2((y - ys) / ry, u / r) / Math.PI;
			int n = (int) Math.round(Math.PI * r / 14);
			return vitre(t, Dessin.bord(angle * n) / n * Math.PI * ray < 0.6 || Dessin.bord((e - anneau) / 9.5) * 9.5 < 0.55);
		}
		if (y > ys - 3) return t < 4 ? NERVURE : VIDE;
		if (l > 60 && Math.abs(u - (dw > 0 ? dw + 5.5 : r * 0.36)) < 1.5) return t < 4 ? NERVURE : VIDE;
		int n = (int) Math.round(l / 9);
		return vitre(t, Dessin.bord(x / l * n) * l / n < 0.55 || Dessin.bord(y / 12) * 12 < 0.55);
	}

	/** Distance a l'interieur d'un arc brise de largeur w qui nait a ys. */
	private static double ogive(double u, double y, double w, double ys, double fleche) {
		return y <= ys ? u : w - Math.hypot(w - u, (y - ys) * 0.866 * w / fleche);
	}

	private static int lancettes(double l, double h, double x, double y, double t) {
		double fleche = Math.min(0.866 * l, h * 0.55), ys = h - fleche, e = ogive(Math.min(x, l - x), y, l, ys, fleche);
		if (e < 0) return CHAMP;
		if (e < 4) return t < 7 ? NERVURE : VIDE;
		if (e < 5) return t < 5 ? FILET : VIDE;
		if (y < 5) return t < 6 ? NERVURE : VIDE;
		int n = Math.max(1, (int) Math.round(l / 40));
		double w = l / n, u = Math.min(x % w, w - x % w);
		if (n > 1) {
			double yl = ys - 0.3 * w, g = ogive(u, y, w, yl, 0.866 * w), rc = Math.min(w * 0.42, fleche * 0.3), cy = ys + fleche * 0.40 + (n > 2 ? rc * 0.3 : 0), q = Math.hypot(x - l / 2, y - cy);
			if (g > -1.5 && g < 2) return t < 4 ? NERVURE : VIDE;
			if (g < 0 && q < rc + 1.5) {
				if (q > rc - 1.5) return t < 4 ? NERVURE : VIDE;
				// quatre lobes
				double px = Math.abs(x - l / 2), py = Math.abs(y - cy), lobe = Math.hypot(Math.max(px, py) - rc * 0.46, Math.min(px, py));
				return Math.abs(lobe - rc * 0.44) < 1 && lobe < q + 3 ? t < 3 ? NERVURE : VIDE : vitre(t, false);
			}
		}
		return vitre(t, Dessin.bord((x + y * 0.7) / 11) * 11 < 0.7 || Dessin.bord((x - y * 0.7 - l) / 11) * 11 < 0.7);
	}

	private static int cloison(double l, double h, double x, double y, double t, double dw) {
		double u = Math.abs(x - l / 2), e = Math.min(l / 2 - u, h - y);
		int c = chambranle(l, x, y, t, dw);
		if (c != -2) return c;
		if (e < 4) return t < 6 ? NERVURE : VIDE;
		if (e < 5) return t < 4 ? FILET : VIDE;
		double x0 = dw + 5.5, large = l / 2 - 5 - x0, bas = Math.min(18, h / 4), haut = PORTE + 4;
		if (y >= haut && y < haut + 4) return t < 5 ? NERVURE : VIDE;
		if (y > haut) {
			// impostes a cercles de plomb
			double hh = h - 5 - haut - 4;
			int n = Math.max(1, (int) Math.round((l - 10) / Math.max(16, hh)));
			double w = (l - 10) / n, v = Math.min((x - 5) % w, w - (x - 5) % w), q = Math.hypot(w / 2 - v, y - haut - 4 - hh / 2), rc = Math.min(w, hh) / 2 - 2;
			if (v < 1.5 && n > 1) return t < 4 ? NERVURE : VIDE;
			return vitre(t, Math.abs(q - rc) < 0.8 || Math.abs(q - rc * 0.45) < 0.7 || q > rc && (w / 2 - v < 0.6 || Math.abs(y - haut - 4 - hh / 2) < 0.6));
		}
		int n = Math.max(1, (int) Math.round(large / 18));
		double w = large / n, v = (u - x0) % w, m = Math.min(v, w - v);
		if (y < bas) {
			double g = Math.min(m, Math.min(y - 4, bas - 3 - y));
			return g < 2 ? t < 4 ? NERVURE : VIDE : g < 3 ? t < 3 ? FILET : VIDE : t < 2 ? CHAMP : VIDE;
		}
		if (y < bas + 2) return t < 5 ? NERVURE : VIDE;
		if (n > 1 && m < 1.5 && v < w) return t < 3 ? NERVURE : VIDE;
		return vitre(t, w / 2 - m < 0.6 || Dessin.bord((y - bas - 2) / 9) * 9 < 0.6);
	}

	private static int portail(double l, double h, double x, double y, double t, double dw) {
		int c = chambranle(l, x, y, t, dw);
		if (c != -2) return c;
		double u = Math.abs(x - l / 2), top = h - y;
		if (top < 3) return t < 8 ? NERVURE : VIDE;
		if (top < 5) return t < 7 ? FILET : VIDE;
		if (top < 8) return t < 6 ? NERVURE : VIDE;
		double x0 = dw + 5.5, bord = l / 2 - u;
		if (y < 7) return t < 6 ? NERVURE : VIDE;
		if (y > PORTE + 5.5) {
			// fronton : un grand panneau au-dessus de la porte
			double g = Math.min(bord, Math.min(y - PORTE - 5.5, top - 8));
			return g < 3 ? t < 5 ? NERVURE : VIDE : g < 4 ? t < 4.6 ? FILET : VIDE : t < 3 ? CHAMP : VIDE;
		}
		double g = Math.min(Math.min(bord, u - x0), Math.min(y - 7, PORTE + 5.5 - y));
		return g < 3 ? t < 5 ? NERVURE : VIDE : g < 4 ? t < 4.6 ? FILET : VIDE : t < 3 ? CHAMP : VIDE;
	}

	// --- murs : z est la distance au mur

	private static int relief(double z, double epaisseur, int matiere) {
		return z < epaisseur ? matiere : VIDE;
	}

	/** Plinthe et corniche communes ; -2 au milieu. */
	private static int lisieres(double h, double x, double y, double z) {
		if (y < 8) return relief(z, 4, NERVURE);
		if (y < 10) return relief(z, 3, FILET);
		double top = h - y;
		if (top < 3) return relief(z, 8, NERVURE);
		if (top < 4) return relief(z, 7, FILET);
		if (top < 7) return relief(z, x % 5 < 3 ? 6 : 4, NERVURE);
		if (top < 10) return relief(z, 4, NERVURE);
		return -2;
	}

	private static int panneau(double g, double z) {
		return g < 4 ? relief(z, 2, NERVURE) : g < 5 ? relief(z, 3, FILET) : g < 6 ? relief(z, 2, NERVURE) : relief(z, 1, CHAMP);
	}

	private static int panneaux(double l, double h, double x, double y, double z) {
		int c = lisieres(h, x, y, z);
		if (c != -2) return c;
		double w = l / Math.max(1, Math.round(l / 44)), v = Math.min(x % w, w - x % w);
		return panneau(Math.min(v, Math.min(y - 10, h - 10 - y)), z);
	}

	private static int arcature(double l, double h, double x, double y, double z) {
		int c = lisieres(h, x, y, z);
		if (c != -2) return c;
		double w = l / Math.max(1, Math.round(l / 60)), v = Math.min(x % w, w - x % w), r = w / 2 - 5, ry = Math.min(r, (h - 24) * 0.5), ys = h - 14 - ry;
		if (y <= ys) {
			if (v < 5) return y > ys - 5 ? relief(z, y > ys - 2 ? 6 : 5, FILET) : relief(z, v > 1.5 && v < 2.5 ? 3 : 4, NERVURE);
			if (y > ys - 3) return relief(z, 3, NERVURE);
			return panneau(Math.min(v - 3, Math.min(y - 10, ys - 3 - y)), z);
		}
		double px = (w / 2 - v) / r, py = (y - ys) / ry, q = Math.hypot(px, py) * r;
		if (q > r && q < r + 4) return relief(z, 4, NERVURE);
		if (q > r) return relief(z, v < 1 ? 2 : 1, v < 1 ? NERVURE : CHAMP);
		if (q > r - 1) return relief(z, 3, FILET);
		double angle = Math.atan2(py, px) / Math.PI * 10;
		if (q < r * 0.28) return relief(z, q > r * 0.28 - 1.5 ? 3 : 2, q > r * 0.28 - 1.5 ? FILET : ACCENT);
		return Dessin.bord(angle) / 10 * Math.PI * q < 0.9 ? relief(z, 2, NERVURE) : relief(z, 1, CHAMP);
	}

	private static int boiserie(double l, double h, double x, double y, double z) {
		int c = lisieres(h, x, y, z);
		if (c != -2) return c;
		double haut = h - 20, cimaise = haut > 50 ? 24 : 0;
		double w = l / Math.max(1, Math.round(l / 20)), v = Math.min(x % w, w - x % w), yy = y - 10;
		if (cimaise > 0 && yy > cimaise && yy < cimaise + 4) return relief(z, yy > cimaise + 1 && yy < cimaise + 3 ? 5 : 4, NERVURE);
		double y0 = yy < cimaise ? 0 : cimaise > 0 ? cimaise + 4 : 0, y1 = yy < cimaise ? cimaise : haut;
		double p = (y1 - y0) / Math.max(1, Math.round((y1 - y0) / 34)), q = (yy - y0) % p, g = Math.min(v, Math.min(q, p - q));
		return g < 2.5 ? relief(z, 3, NERVURE) : g < 3.5 ? relief(z, 2, FILET) : g < 5 ? relief(z, 1, NERVURE) : relief(z, 2, NERVURE);
	}

	// --- escaliers : la marche i va de 16i a 16i + 16, la ligne des nez est y = x + 8

	private static int rampe(Dessin d, double l, double x, double y, double z) {
		boolean cote = d.variante == 1;
		double t = Math.abs(z - (cote ? 3 : 8)), p = y - x;
		// poteaux de depart et d'arrivee
		double u = Math.min(x, l - x);
		if (u < 9) {
			double cx = x < l / 2 ? 4.5 : l - 4.5, w = Math.max(Math.abs(x - cx), t), yy = y - cx;
			if (yy < 31 && w < 3.5 && (yy > -20 || d.forme == Dessin.Forme.RAMPE_LAMBRIS)) return yy > 26 && yy < 28 ? FILET : NERVURE;
			if (yy >= 31 && yy < 33 && w < 4.5) return NERVURE;
			double boule = Math.sqrt((x - cx) * (x - cx) + t * t + (yy - 36) * (yy - 36));
			if (boule < 3.2) return FILET;
			if (w < 3.5) return VIDE;
		}
		boolean lambris = d.forme == Dessin.Forme.RAMPE_LAMBRIS && cote;
		if (p >= 26 && p < 28 && t < 3) return NERVURE;
		if (p >= 28 && p < 29.5 && t < 2) return NERVURE;
		if (p >= 14 && p < 17) return t < 3 ? NERVURE : VIDE;
		if (p < 14) {
			if (!cote) return p > 11 && t < 2 ? NERVURE : VIDE;
			if (lambris) {
				if (y < 6 || p > 8) return relief(z, 5, NERVURE);
				double v = Math.min(x % 24, 24 - x % 24), g = Math.min(v, Math.min(y - 6, 8 - p));
				return g < 3 ? relief(z, 4, NERVURE) : g < 4 ? relief(z, 3, FILET) : relief(z, 2, NERVURE);
			}
			if (p < -16) return VIDE;
			double v = Math.min(x % 32, 32 - x % 32), g = Math.min(v, Math.min(p + 16, 14 - p) * 0.8);
			return g < 3 ? relief(z, 5, NERVURE) : g < 4 ? relief(z, 5, FILET) : relief(z, 4, NERVURE);
		}
		if (p >= 26) return VIDE;
		if (d.forme == Dessin.Forme.RAMPE) {
			double e = Math.abs(x % 8 - 4), m = Math.hypot(e, t), s = (p - 17) / 9, r = s < 0.15 || s > 0.85 ? 2 : s < 0.5 ? 1.9 : 1.2;
			return m < r ? NERVURE : VIDE;
		}
		double v = Math.min(x % 16, 16 - x % 16), g = Math.min(v, Math.min(p - 17, 26 - p));
		return g < 1.5 ? t < 2 ? NERVURE : VIDE : t < 1 ? CHAMP : VIDE;
	}

	// --- lumieres

	/** Lampe a verre rond ; y part du dessous de la coupelle. */
	private static int lampe(double x, double y, double z) {
		double r = Math.hypot(x, z);
		if (y < 0 || y > 9) return VIDE;
		if (y < 1) return r < 1.3 ? NERVURE : VIDE;
		if (y < 2) return r < 2.9 ? FILET : VIDE;
		if (r < 1.3 && y < 6) return FLAMME;
		double ballon = y < 6 ? 3.1 : y < 7 ? 2.4 : 1.7;
		return r < ballon && r > ballon - 1.2 ? VERRE : VIDE;
	}

	private static int chaine(double h, double x, double y, double z) {
		double r = Math.hypot(x, z);
		if (h - y < 1) return r < 4 ? NERVURE : VIDE;
		if (h - y < 2.5) return r < 2.6 ? FILET : VIDE;
		double m = y % 6, a = m < 3 ? Math.abs(x) : Math.abs(z), b = m < 3 ? Math.abs(z) : Math.abs(x);
		return b < 0.6 && a < 1.6 && (a > 0.6 || m % 3 < 1) ? NERVURE : VIDE;
	}

	private static int cage(double x, double y, double z) {
		double r = Math.hypot(x, z), a = Math.abs(x), b = Math.abs(z);
		if (y < 2) return r < 1.2 ? FILET : VIDE;
		if (y < 3) return r < 4.4 ? NERVURE : VIDE;
		if (y < 10) {
			if (r < 1.6 && y < 8) return FLAMME;
			if (r > 4 && r < 5.4 && Math.min(a, b) < 0.6) return NERVURE;
			return r < 4.4 && r > 3.2 ? VERRE : VIDE;
		}
		if (y < 14) return r < 5.6 - (y - 10) * 1.1 ? y < 11 ? FILET : NERVURE : VIDE;
		return y < 16 ? r > 0.6 && r < 2 && b < 0.6 ? NERVURE : VIDE : -2;
	}

	private static int lanterne(double h, double x, double y, double z) {
		int c = cage(x, y, z);
		return c == -2 || y > h - 2.5 ? chaine(h, x, y, z) : c;
	}

	private static int applique(double x, double y, double z) {
		if (z < 1.5 && Math.abs(x) < 2.6 && Math.abs(y - 11) < 4) return NERVURE;
		if (z < 1 && Math.abs(x) < 1.6 && Math.abs(y - 11) < 5.4) return FILET;
		if (Math.abs(x) < 0.8 && z < 9.6 && Math.abs(y - 14.5) < 0.8) return NERVURE;
		if (Math.abs(x) < 0.8 && z < 5 && Math.abs(Math.hypot(z - 0.5, y - 14.5) - 4) < 0.8 && y < 14.5) return FILET;
		int c = cage(x, y, z - 9);
		return c == -2 ? VIDE : c;
	}

	private static int roue(double h, double x, double y, double z) {
		double r = Math.hypot(x, z), angle = Math.atan2(z, x) / (2 * Math.PI) * 8, k = Math.rint(angle), ecart = Math.abs(angle - k) / 8 * 2 * Math.PI * r;
		if (r > 16 && r < 19) {
			if (y >= 5 && y < 8) return NERVURE;
			if (y >= 4 && y < 5 && r > 17) return FILET;
		}
		if (y >= 6 && y < 7 && (r > 10 && r < 11.3 || r < 17 && ecart < 0.7)) return r > 10 && r < 11.3 ? FILET : NERVURE;
		double a = k / 8 * 2 * Math.PI;
		int lampe = lampe(x - 17.6 * Math.cos(a), y - 7.5, z - 17.6 * Math.sin(a));
		if (lampe != VIDE) return lampe;
		if (y < 13 && r < (y < 2 ? 1 : y < 4 ? 2.2 : y < 9 ? 3.4 : 2.2)) return y >= 4 && y < 5 ? FILET : NERVURE;
		// tirants, de la couronne au moyeu haut
		double b = Dessin.bord(angle / 2 + 0.25) * 2 / 8 * 2 * Math.PI * r;
		if (y >= 8 && y < 26 && Math.abs(r - 17.5 * (1 - (y - 8) / 19)) < 0.9 && b < 0.7) return NERVURE;
		if (y >= 23 && y < 27) return r < 3 ? y < 24 ? FILET : NERVURE : VIDE;
		return y >= 27 ? chaine(h, x, y, z) : VIDE;
	}

	private static int etage(double x, double y, double z, double portee, int n, double decalage) {
		double r = Math.hypot(x, z), angle = Math.atan2(z, x) / (2 * Math.PI) * n + decalage, k = Math.rint(angle), ecart = Math.abs(angle - k) / n * 2 * Math.PI * r;
		double s = r / portee, courbe = 6 - 5.5 * Math.sin(Math.PI * Math.min(1, s * 1.15)) + (s > 0.85 ? (s - 0.85) * 20 : 0);
		if (s <= 1.02 && ecart < 0.9 && Math.abs(y - courbe) < 1.1) return NERVURE;
		// volute sous le bras
		if (ecart < 0.7 && Math.abs(Math.hypot(r - portee * 0.62, y - 4.5) - 2.4) < 0.7) return FILET;
		double a = (k - decalage) / n * 2 * Math.PI;
		return lampe(x - portee * Math.cos(a), y - 8.5, z - portee * Math.sin(a));
	}

	private static int bras(double h, double x, double y, double z) {
		double r = Math.hypot(x, z);
		int c = etage(x, y - 5, z, 32, 10, 0);
		if (c == VIDE) c = etage(x, y - 21, z, 19, 6, 0.5);
		if (c != VIDE) return c;
		if (y < 40) {
			double g = y < 2 ? 1 : y < 5 ? 2.4 : y < 9 ? 4.2 : y < 12 ? 3 : y < 20 ? 1.9 : y < 25 ? 3.6 : y < 28 ? 2.4 : y < 36 ? 1.6 : 2.8;
			return r < g ? y >= 8 && y < 9 || y >= 24 && y < 25 || y >= 36 && y < 37 ? FILET : NERVURE : VIDE;
		}
		return chaine(h, x, y, z);
	}
}
