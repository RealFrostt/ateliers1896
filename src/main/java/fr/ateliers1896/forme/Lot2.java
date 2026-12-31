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
		SOL, PLAFOND, CORNICHE, ARCHE, CADRE, ENTIER, MIROIR, BIBLIO, CHEMINEE, RIDEAU, TAPIS, BALUSTRADE, POTEAU, TETE, COLONNE, ECHELLE, ATRE, RAMPANT, PLAT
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
		if (id.startsWith("cheminee_k_")) return Famille.ATRE;
		if (id.startsWith("rampant_")) return Famille.RAMPANT;
		if (id.startsWith("plat_")) return Famille.PLAT;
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
		return f == Famille.ENTIER || f == Famille.MIROIR || f == Famille.BIBLIO || f == Famille.RIDEAU || f == Famille.ECHELLE || f == Famille.RAMPANT || f == Famille.PLAT;
	}

	/** Contre un mur. */
	public static boolean mur(Donnee d) {
		return (d.cotes() & 2) != 0;
	}

	/** Rideau tire. */
	public static boolean ferme(Donnee d) {
		return (d.cotes() & 4) != 0;
	}

	/** Sol ou plafond ordinaire : son etat de bloc suffit, il ne garde des donnees que s'il est repeint. */
	public static boolean leger(Piece p) {
		return p == Piece.SOL_HONGRIE || famille(p) == Famille.SOL || famille(p) == Famille.PLAFOND;
	}

	/** Peut continuer autour d'un tapis rond. */
	public static boolean sousTapis(Piece p) {
		return p == Piece.SOL_HONGRIE || famille(p) == Famille.SOL;
	}

	public static boolean rond(Piece p) {
		return p.id.startsWith("tapis_rond_");
	}

	/** Le miroir de l'etat de bloc dit : contre un mur. */
	public static boolean murale(Piece p) {
		Famille f = famille(p);
		return f == Famille.RIDEAU || f == Famille.COLONNE || f == Famille.PLAT;
	}

	/** Deux pieces qui ne forment qu'un seul ensemble. */
	public static boolean ensemble(Piece a, Piece b) {
		return a == b || famille(a) == Famille.BIBLIO && famille(b) == Famille.BIBLIO || famille(a) == Famille.ATRE && famille(b) == Famille.ATRE || famille(a) == Famille.RAMPANT && famille(b) == Famille.RAMPANT;
	}

	private static boolean meme(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		if (b != null && b.fond() == d.piece()) return true;
		// un panneau plat au milieu de son bloc se raccorde dans tous les sens
		if (b != null && b.piece() == d.piece() && famille(d.piece()) == Famille.PLAT && !mur(b) && !mur(d)) return true;
		return b != null && ensemble(b.piece(), d.piece()) && (d.piece().genre.plein() || famille(d.piece()) == Famille.TAPIS || famille(d.piece()) == Famille.CORNICHE || b.tour() == d.tour() && mur(b) == mur(d));
	}

	private static int suite(Monde m, Donnee d, int x, int y, int z, int dx, int dy, int dz) {
		int n = 0;
		while (n < Toiles.LOIN && meme(m, d, x + dx * (n + 1), y + dy * (n + 1), z + dz * (n + 1))) n++;
		return n;
	}

	public static int[] mesurer(Monde m, Donnee d, int x, int y, int z) {
		if (famille(d.piece()) == Famille.PLAT) {
			// i garde la longueur du prolongement
			int b = suite(m, d, x, y, z, 0, -1, 0);
			return new int[] {1, d.i(), Math.min(63, b + 1 + suite(m, d, x, y, z, 0, 1, 0)), Math.min(62, b)};
		}
		if (famille(d.piece()) == Famille.RAMPANT) {
			int b = 0, h = 0;
			while (b < 40 && rampe(m, d, x, y - b - 1, z)) b++;
			while (h < 40 && rampe(m, d, x, y + h + 1, z)) h++;
			int[] q = profil(m, d.tour(), x, y - b, z, n -> n != null && famille(n.piece()) == Famille.RAMPANT);
			return new int[] {1 + (q[0] + 1) + 3 * (q[1] + 1), 0, b + 1 + h, b};
		}
		int dx = SENS[d.tour()][0], dz = SENS[d.tour()][1], g = suite(m, d, x, y, z, -dx, 0, -dz), j = suite(m, d, x, y, z, 0, -1, 0);
		return new int[] {Math.min(63, g + 1 + suite(m, d, x, y, z, dx, 0, dz)), Math.min(62, g), Math.min(63, j + 1 + suite(m, d, x, y, z, 0, 1, 0)), Math.min(62, j)};
	}

	private static boolean rampe(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece() == d.piece() && b.tour() == d.tour();
	}

	/**
	 * Hauteur du pied aux deux bouts du bloc, en demi-blocs, dans le repere de la piece ; au milieu il est toujours a zero.
	 * Sur un escalier il suit les nez de marche ; il redevient plat au milieu de la derniere marche si la piece continue sur le palier.
	 */
	private static int[] profil(Monde m, int tour, int x, int y, int z, java.util.function.Predicate<Donnee> suite) {
		int f = m.marche(x, y - 1, z), a = (f - tour + 4) % 4;
		int[] r = new int[2];
		if (f >= 0 && a % 2 == 0) {
			int nx = x + SENS[f][0], nz = z + SENS[f][1];
			boolean palier = suite.test(m.lire(nx, y, nz));
			r[a == 0 ? 0 : 1] = -1;
			r[a == 0 ? 1 : 0] = palier ? 0 : 1;
			return r;
		}
		if (f < 0) for (int s = 0; s < 2; s++) {
			int q = (tour + 2 * (1 - s)) % 4, nx = x + SENS[q][0], nz = z + SENS[q][1];
			if (suite.test(m.lire(nx, y + 1, nz)) && m.marche(nx, y, nz) == q) r[s] = 1;
		}
		return r;
	}

	static boolean colonne(Monde m, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && famille(b.piece()) == Famille.COLONNE;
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
				return new Site(p, new int[] {w, g, hh, t, mur(d) ? 1 : 0, Math.floorMod(x + z, 4), h > d.j() + 1 ? 1 : 0, ferme(d) ? 1 : 0}, d.tour(), false);
			}
			case CHEMINEE -> {
				int l = Math.clamp(d.large(), 3, 7), i = Math.clamp(d.i(), 0, l - 1), dx = SENS[(d.tour() + 3) % 4][0], dz = SENS[(d.tour() + 3) % 4][1];
				return new Site(p, new int[] {l, i, Math.clamp(d.j(), 0, 2), m.plein(x + dx, y, z + dz) ? 1 : 0}, d.tour(), false);
			}
			case TAPIS -> {
				int l = d.large(), h = d.coupes(), v = voisins(m, d, x, y, z);
				// sans bordure, seulement le champ, comme un papier peint
				int b = ferme(d) && !p.id.startsWith("tapis_rond_") ? 1 : 0;
				if ((l < 2 || h < 2) && !p.id.startsWith("tapis_rond_") || b == 1) l = 0;
				int[] a = {v, l, l == 0 ? 0 : Math.min(d.i(), l - 1), l == 0 ? 0 : h, l == 0 ? 0 : Math.min(d.j(), h - 1), Math.floorMod(x, 6), Math.floorMod(z, 6), b, Math.floorMod(-y, 6), 0, 0, 0, 0};
				if (p.id.startsWith("tapis_rond_")) {
					// autour du disque, le sol voisin continue, motif et bordure compris
					Piece s = d.fond();
					int[] r = {v, l, a[2], a[3], a[4], 0, 0, 0, 0};
					if (s != null) {
						int[] q = s == Piece.SOL_HONGRIE ? new int[] {2, 4} : Toiles.PERIODES.get(sol(s));
						Donnee e = new Donnee(s, 0, false, 1, 0, 0, 0, 0, d.teinte(), null);
						r[5] = s.ordinal() + 1;
						r[6] = s == Piece.SOL_HONGRIE ? Toiles.bords(m, e, x, y, z) : voisins(m, e, x, y, z);
						r[7] = Math.floorMod(x, q[0]);
						r[8] = Math.floorMod(z, q[1]);
					}
					return new Site(p, r, 0, false);
				}
				if (p.genre.plein()) for (int k = 0; k < 4; k++) a[9 + k] = voisinsPan(m, d, x, y, z, k);
				return new Site(p, a, 0, false);
			}
			case BALUSTRADE -> {
				int f = m.marche(x, y - 1, z), s = suites(m, x, y, z);
				if (coude(m, x, y, z)) return new Site(p, new int[] {2, s, montees(m, x, y, z), 0}, 0, false);
				int l = 0;
				for (int k = 0; k < 4; k++) if (colonne(m, x + SENS[k][0], y, z + SENS[k][1])) l |= 1 << k;
				int o = s != 0 ? s : l, t = f >= 0 ? f : (o & 5) != 0 ? 0 : (o & 10) != 0 ? 1 : d.tour() % 2;
				int[] q = profil(m, t, x, y, z, Lot2::garde);
				return new Site(p, new int[] {0, 0, (l >> t & 1) == 1 ? 2 : (s >> t & 1) == 0 ? 1 : 0, (l >> (t + 2) % 4 & 1) == 1 ? 2 : (s >> (t + 2) % 4 & 1) == 0 ? 1 : 0, q[0], q[1]}, t, false);
			}
			case POTEAU -> {
				return new Site(p, new int[] {2, suites(m, x, y, z), montees(m, x, y, z), 0}, 0, false);
			}
			case TETE -> {
				return new Site(p, new int[] {coude(m, x, y - 1, z) ? montees(m, x, y - 1, z) != 0 ? 2 : 1 : 0}, 0, false);
			}
			case COLONNE -> {
				Donnee a = m.lire(x, y - 1, z), b = m.lire(x, y + 1, z);
				boolean bas = a == null || a.piece() != p || mur(a) != mur(d) || a.large() != d.large(), haut = b == null || b.piece() != p || mur(b) != mur(d) || b.large() != d.large();
				int mode = 0;
				if (d.large() > 0) mode = 3 + Math.min(4, d.large());
				else if (mur(d)) {
					int e = d.tour(), o = (d.tour() + 2) % 4;
					mode = m.plein(x + SENS[o][0], y, z + SENS[o][1]) ? 2 : m.plein(x + SENS[e][0], y, z + SENS[e][1]) ? 3 : 1;
				}
				return new Site(p, new int[] {bas ? 1 : 0, haut && !bas ? 1 : 0, mode, Math.floorMod(d.i(), CORBEILLES.length)}, d.large() > 0 ? 0 : d.tour(), false);
			}
			case ATRE -> {
				int dx = SENS[d.tour()][0], dz = SENS[d.tour()][1], o = (d.tour() + 3) % 4;
				Donnee b = m.lire(x, y - 1, z);
				return new Site(p, new int[] {pareil(m, d, x - dx, y, z - dz) ? 1 : 0, pareil(m, d, x + dx, y, z + dz) ? 1 : 0, m.plein(x + SENS[o][0], y, z + SENS[o][1]) ? 1 : 0, b != null && b.piece() == p ? 1 : 0, jambe(m, d, x - dx, y, z - dz) ? 1 : 0, jambe(m, d, x + dx, y, z + dz) ? 1 : 0, pareil(m, d, x, y + 1, z) ? 1 : 0}, d.tour(), false);
			}
			case RAMPANT -> {
				int c = Math.max(0, d.large() - 1), h = Math.max(1, d.coupes()), j = Math.min(d.j(), h - 1), dx = SENS[d.tour()][0], dz = SENS[d.tour()][1];
				int[] q = d.large() == 0 ? new int[2] : new int[] {c % 3 - 1, c / 3 - 1};
				return new Site(p, new int[] {(j == 0 ? 1 : 0) + (j == h - 1 ? 2 : 0), q[0], q[1], colonne(m, x - dx, y, z - dz) ? 2 : voisin(m, d, x - dx, y, z - dz) ? 1 : 0, colonne(m, x + dx, y, z + dz) ? 2 : voisin(m, d, x + dx, y, z + dz) ? 1 : 0, m.plein(x + SENS[(d.tour() + 3) % 4][0], y, z + SENS[(d.tour() + 3) % 4][1]) ? 1 : 0}, d.tour(), false);
			}
			case PLAT -> {
				int h = Math.max(1, d.coupes()), j = Math.min(d.j(), h - 1), max = Math.min(h, 6), t = h - 1 - j, dx = SENS[d.tour()][0], dz = SENS[d.tour()][1];
				if (p != Piece.PLAT_CLAIRE) {
					max = 1;
					t = 0;
				} else if (h > 6) t = t < 3 ? t : j < 3 ? 5 - j : 3;
				int bas = j == 0 ? Math.min(8, d.i()) : 0;
				if (mur(d)) return new Site(p, new int[] {max, t, bas, 1, colonne(m, x - dx, y, z - dz) ? 1 : 0, colonne(m, x + dx, y, z + dz) ? 1 : 0, 0}, d.tour(), false);
				int bras = 0, col = 0;
				for (int s = 0; s < 4; s++) {
					Donnee b = m.lire(x + SENS[s][0], y, z + SENS[s][1]);
					if (b != null && famille(b.piece()) == Famille.PLAT && !mur(b)) bras |= 1 << s;
					if (colonne(m, x + SENS[s][0], y, z + SENS[s][1])) col |= 1 << s;
				}
				int tous = bras | col;
				if ((tous & 5) != 0 && (tous & 10) != 0) return new Site(p, new int[] {max, t, bas, 0, col, 0, tous}, 0, false);
				int u = (tous & 5) != 0 ? 0 : (tous & 10) != 0 ? 1 : d.tour() % 2;
				return new Site(p, new int[] {max, t, bas, 0, col >> (u + 2) % 4 & 1, col >> u & 1, 0}, u, false);
			}
			default -> {
				int h = Math.max(1, d.coupes());
				return new Site(p, new int[] {h, Math.min(d.j(), h - 1)}, d.tour(), false);
			}
		}
	}

	/** Cotes d'un poteau d'ou part une rampe qui monte. */
	private static int montees(Monde m, int x, int y, int z) {
		int r = 0;
		if (m.marche(x, y - 1, z) < 0) for (int s = 0; s < 4; s++) if (garde(m.lire(x + SENS[s][0], y + 1, z + SENS[s][1])) && m.marche(x + SENS[s][0], y, z + SENS[s][1]) == s) r |= 1 << s;
		return r;
	}

	/** Voisins dans le plan du cote k (nord, est, sud, ouest) : droite, bas, gauche, haut, puis les coins. */
	private static int voisinsPan(Monde m, Donnee d, int x, int y, int z, int k) {
		int dx = SENS[k][0], dz = SENS[k][1], q = 0;
		int[][] s = {{1, 0}, {0, -1}, {-1, 0}, {0, 1}};
		for (int i = 0; i < 4; i++) if (meme(m, d, x + dx * s[i][0], y + s[i][1], z + dz * s[i][0])) q |= 1 << i;
		for (int i = 0; i < 4; i++) {
			int[] a = s[i], b = s[(i + 1) % 4];
			if ((q >> i & 1) == 1 && (q >> (i + 1) % 4 & 1) == 1 && meme(m, d, x + dx * (a[0] + b[0]), y + a[1] + b[1], z + dz * (a[0] + b[0]))) q |= 16 << i;
		}
		return q;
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

	private static boolean pareil(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece() == d.piece() && b.tour() == d.tour();
	}

	/** Un montant de cheminee, plus etroit que son bloc : la piece voisine va jusqu'a lui. */
	private static boolean jambe(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.tour() == d.tour() && (b.piece() == Piece.CHEMINEE_K_PIED || b.piece() == Piece.CHEMINEE_K_JAMBAGE || b.piece() == Piece.CHEMINEE_K_TETE);
	}

	/** Une boiserie continue a cote, au meme niveau ou d'une marche. */
	private static boolean voisin(Monde m, Donnee d, int x, int y, int z) {
		for (int h = -1; h < 2; h++) if (pareil(m, d, x, y + h, z)) return true;
		return false;
	}

	static String sol(Piece p) {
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
				Toiles.sol(g, Toiles.base(sol(p)), a[0], a[2] * q[0] + a[1], q[0] * q[1]);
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
				if (a[0] == 2) poteau(g, a[1], a[2]);
				else travee(g, a, p.id);
			}
			case TETE -> tete(g, a[0] == 2 ? 0.53 : a[0] * 0.18, p.id);
			case COLONNE -> colonne(g, a, p.id);
			case ATRE -> atre(g, a, p);
			case RAMPANT -> rampant(g, a, p);
			case PLAT -> plat(g, a, p);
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
			// la tablette deborde des joues : dans le meme plan, les deux scintillent
			corps(g, a[1] == 0 ? -1 / 32.0 : 0, 28 / 32.0, a[1] == a[0] - 1 ? 33 / 32.0 : 1, 1, 30.5 / 32, TAILLOIR);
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
				for (int r = 0; r < (haut ? 1 : 2); r++) livres(g, l, r, a[1] == 0);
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
		// l'interieur des joues : sans lui, on voit le mur a travers le meuble en regardant de biais
		if (!bas) {
			g.nuance = 0.4f;
			if (a[1] == 0) g.quad(v(0.005, 0, 0.24), v(0.005, 0, zf), v(0.005, 1, zf), v(0.005, 1, 0.24), P, v(1, 0, 0));
			if (a[1] == a[0] - 1) g.quad(v(0.995, 0, 0.24), v(0.995, 0, zf), v(0.995, 1, zf), v(0.995, 1, 0.24), P, v(-1, 0, 0));
			g.nuance = 1;
		}
		if (haut) {
			double g0 = a[1] == 0 ? 1 / 16.0 : 0, d0 = a[1] == a[0] - 1 ? 1 / 16.0 : 0;
			corps(g, -g0 / 2, 27 / 32.0, 1 + d0 / 2, 30 / 32.0, 28.5 / 32, LISTEL);
			corps(g, -g0, 30 / 32.0, 1 + d0, 34 / 32.0, 31 / 32.0, TAILLOIR);
		}
	}

	/** Epaisseur des livres d'un rayon : le dessus des pages et les cotes, d'apres la silhouette du dessin. Deux lignes cachees sous les livres donnent leurs couleurs. */
	private static void livres(Geo g, int l, int rayon, boolean bord) {
		int large = Toiles.toile(l).colonnes() * 32, c = Toiles.carreau(l), x0 = c % (large / 32) * 32, sol = c / (large / 32) * 32 + 32 - rayon * 16;
		int[] p = Toiles.pixels(l), h = new int[33];
		for (int i = -1; i < 32; i++) for (int j = 0; j < 14; j++) if (p[(sol - 3 - j) * large + Math.floorMod(x0 + i, large)] >>> 24 > 127) h[i + 1] = j + 1;
		double av = 0.66, ar = 0.32, y = rayon * 0.5 + 2 / 32.0, d = 1 - rayon * 0.5;
		g.nuance = 0.86f;
		for (int i = 0; i < 32; i++) {
			int j = i;
			while (j < 32 && h[j + 1] == h[i + 1]) j++;
			if (h[i + 1] > 0) {
				double a = i / 32.0, b = j / 32.0, t = y + h[i + 1] / 32.0, v0 = d - 1.9 / 32, v1 = d - 1.1 / 32;
				g.quad(v(a, t, av), v(b, t, av), v(b, t, ar), v(a, t, ar), l, new double[][] {{a, v1}, {b, v1}, {b, v0}, {a, v0}}, v(0, 1, 0));
			}
			i = j - 1;
		}
		g.nuance = 0.62f;
		for (int i = bord ? 1 : 0; i < 32; i++) {
			int a = h[i], b = h[i + 1];
			if (a == b) continue;
			// le cote du plus haut des deux, au-dessus du plus bas
			boolean droite = a > b;
			double x = i / 32.0, y0 = y + Math.min(a, b) / 32.0, y1 = y + Math.max(a, b) / 32.0, u0 = droite ? Math.max(0, i - 0.9) / 32 : (i + 0.1) / 32, u1 = u0 + 0.8 / 32, v0 = d - 0.9 / 32, v1 = d - 0.1 / 32;
			g.quad(v(x, y0, ar), v(x, y0, av), v(x, y1, av), v(x, y1, ar), l, new double[][] {{u0, v1}, {u1, v1}, {u1, v0}, {u0, v0}}, v(droite ? 1 : -1, 0, 0));
		}
		g.nuance = 1;
	}

	/** Boite dont l'avant et les cotes portent une moulure, fil couche. */
	private static void corps(Geo g, double x0, double y0, double x1, double y1, double z, int l) {
		int m = Toiles.base("moulures");
		double[][] uv = moulure(l, 0, 1, 1, 0);
		g.quad(v(x0, y0, z), v(x1, y0, z), v(x1, y1, z), v(x0, y1, z), m, uv, v(0, 0, 1));
		g.quad(v(x0, y0, 0), v(x0, y0, z), v(x0, y1, z), v(x0, y1, 0), m, uv, v(-1, 0, 0));
		g.quad(v(x1, y0, z), v(x1, y0, 0), v(x1, y1, 0), v(x1, y1, z), m, uv, v(1, 0, 0));
		g.sol(x0, 0, x1, z, y1, P, true);
		g.sol(x0, 0, x1, z, y0, P, false);
		g.quad(v(x0, y0, 0), v(x1, y0, 0), v(x1, y1, 0), v(x0, y1, 0), P, v(0, 0, -1));
	}

	private static double borne(double x, double lo, double hi) {
		return Math.max(lo, Math.min(hi, x));
	}

	/** Boite de la cheminee, en pixels de l'ensemble, coupee au bloc. peint : la face avant prend le dessin ; sinon, dessin est la matiere. */
	private static void pave(Geo g, int[] a, int dessin, double x0, double x1, double y0, double y1, double z, boolean peint) {
		int l = a[0] * 32;
		double g0 = a[1] == 0 ? -8 : 0, d0 = a[1] == a[0] - 1 ? 40 : 32, h0 = a[2] == 2 ? 48 : 32, X = a[1] * 32, Y = a[2] * 32;
		double p = borne(x0 - X, g0, d0), q = borne(x1 - X, g0, d0), r = borne(y0 - Y, 0, h0), s = borne(y1 - Y, 0, h0);
		int mat = peint ? P : dessin;
		if (q - p < 1e-6 || s - r < 1e-6) return;
		p /= 32;
		q /= 32;
		r /= 32;
		s /= 32;
		if (peint) Toiles.face(g, p, r, q, s, z / 32, false, dessin, p, 1 - s, q, 1 - r);
		else g.plan(p, r, q, s, z / 32, mat);
		if (x0 - X >= g0) g.quad(v(p, r, 0), v(p, r, z / 32), v(p, s, z / 32), v(p, s, 0), mat, v(-1, 0, 0));
		if (x1 - X <= d0) g.quad(v(q, r, 0), v(q, r, z / 32), v(q, s, z / 32), v(q, s, 0), mat, v(1, 0, 0));
		if (y1 - Y <= h0) g.sol(p, 0, q, z / 32, s, mat, true);
		if (y0 - Y >= 0 && y0 > 0) {
			g.nuance = 0.6f;
			g.sol(p, 0, q, z / 32, r, mat, false);
			g.nuance = 1;
		}
	}

	/** Console qui se recourbe sous la tablette : une courbe en biais, pas de marches. x0 : bord gauche ; vingt pixels de large, dans le bloc du haut. */
	private static void console(Geo g, int m, double x0) {
		double x1 = x0 + 20 / 32.0;
		double[][] c = {{2, 7}, {3, 8.6}, {5, 8.6}, {9, 8.2}, {14, 9}, {19, 11}, {23, 13.6}, {25.5, 14.4}, {28, 14.4}};
		for (int i = 0; i + 1 < c.length; i++) {
			double y0 = c[i][0] / 32, z0 = c[i][1] / 32, y1 = c[i + 1][0] / 32, z1 = c[i + 1][1] / 32;
			g.quad(v(x0, y0, z0), v(x1, y0, z0), v(x1, y1, z1), v(x0, y1, z1), m, new double[][] {{x0, 1 - y0}, {x1, 1 - y0}, {x1, 1 - y1}, {x0, 1 - y1}}, v(0, z0 - z1, y1 - y0));
			g.quad(v(x0, y0, 7 / 32.0), v(x0, y0, z0), v(x0, y1, z1), v(x0, y1, 7 / 32.0), P, v(-1, 0, 0));
			g.quad(v(x1, y0, z0), v(x1, y0, 7 / 32.0), v(x1, y1, 7 / 32.0), v(x1, y1, z1), P, v(1, 0, 0));
		}
	}

	/** Tablette : un listel, une doucine en biais, un filet, un tailloir. y : hauteur du dessous dans ce bloc. */
	private static void tablette(Geo g, double y, boolean gauche, boolean droite) {
		// bas, haut, saillie en bas, saillie en haut, debord en bas, debord en haut, moulure ; en pixels
		double[][] b = {{0, 2, 15, 15, 0, 0, LISTEL}, {2, 6, 15, 18.5, 0, 3, DOUCINE}, {6, 7.5, 19, 19, 3.5, 3.5, LISTEL}, {7.5, 12, 22, 22, 6, 6, TAILLOIR}};
		int m = Toiles.base("moulures");
		for (double[] q : b) {
			double y0 = y + q[0] / 32, y1 = y + q[1] / 32, z0 = q[2] / 32, z1 = q[3] / 32, a0 = gauche ? -q[4] / 32 : 0, a1 = gauche ? -q[5] / 32 : 0, d0 = droite ? 1 + q[4] / 32 : 1, d1 = droite ? 1 + q[5] / 32 : 1;
			double[][] uv = moulure((int) q[6], 0, 1, 1, 0);
			g.quad(v(a0, y0, z0), v(d0, y0, z0), v(d1, y1, z1), v(a1, y1, z1), m, uv, v(0, z0 - z1, y1 - y0));
			if (gauche) g.quad(v(a0, y0, 0), v(a0, y0, z0), v(a1, y1, z1), v(a1, y1, 0), m, uv, v(y0 - y1, a1 - a0, 0));
			if (droite) g.quad(v(d0, y0, z0), v(d0, y0, 0), v(d1, y1, 0), v(d1, y1, z1), m, uv, v(y1 - y0, d0 - d1, 0));
			g.nuance = 0.6f;
			g.sol(a0, 0, d0, z0, y0, P, false);
			g.nuance = 1;
		}
		double[] q = b[b.length - 1];
		g.sol(gauche ? -q[5] / 32 : 0, 0, droite ? 1 + q[5] / 32 : 1, q[3] / 32, y + q[1] / 32, P, true);
	}

	private static void cheminee(Geo g, int[] a) {
		int l = a[0] * 32, m = Toiles.carreau("cheminee_" + a[0], (2 - a[2]) * a[0] + a[1]);
		for (int x : new int[] {0, l - 32}) {
			pave(g, a, m, x, x + 32, 0, 12, 10, true);
			pave(g, a, m, x + 3, x + 29, 12, 96, 7, true);
		}
		pave(g, a, m, 32, l - 32, 64, 96, 4, true);
		if (a[2] == 2) {
			if (a[1] == 0) console(g, m, 6 / 32.0);
			if (a[1] == a[0] - 1) console(g, m, 6 / 32.0);
			tablette(g, 1, a[1] == 0, a[1] == a[0] - 1);
		}
		// un cadre de pierre autour du feu
		if (a[2] < 2) {
			pave(g, a, F, 32, 38, 2, 64, 2.6, false);
			pave(g, a, F, l - 38, l - 32, 2, 64, 2.6, false);
			pave(g, a, F, 38, l - 38, 58, 64, 2.6, false);
		}
		if (a[1] > 0 && a[1] < a[0] - 1 && a[2] < 2 && a[3] == 1) {
			// fond noirci tant que le mur est la ; sans lui, le foyer s'ouvre sur ce qu'on batit derriere
			g.nuance = 0.2f;
			g.plan(0, 0, 1, 1, 0.01, F);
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
			if (a[7] == 1) pan(g, 0, z, Toiles.carreau("rideau_ferme_" + a[0] + "_" + a[2], k));
			else pan(g, 0, z, Toiles.carreau(id + "_" + a[0] + "_" + a[2], k));
			if (a[7] == 0 && id.endsWith("portiere") && !mur) pan(g, 0, z - 0.14, Toiles.carreau(id + "_doublure_" + a[0] + "_" + a[2], k));
		}
		if (a[3] == 0 && a[6] == 0) {
			double e = 0.045;
			g.boite(0, 0.93, z - e, 1, 0.93 + 2 * e, z + e, F);
		}
	}

	// ---------------------------------------------------------------- tapis

	/** Carreau d'un tapis de forme libre : {numero, retourne en largeur, en hauteur, transpose}. q : droite, bas, gauche, haut, puis les coins. */
	private static int[] carreauTapis(int q, int u, int w) {
		int[] bord = Toiles.index("tapis_bord");
		int haut = 1 - (q >> 3 & 1), droite = 1 - (q & 1), bas = 1 - (q >> 1 & 1), gauche = 1 - (q >> 2 & 1), n = haut + droite + bas + gauche;
		if (n >= 2 && haut + bas > 0 && droite + gauche > 0) return new int[] {bord[1], droite == 1 && gauche == 0 ? 1 : 0, bas == 1 && haut == 0 ? 1 : 0, 0};
		if (n >= 1) return new int[] {bord[0], haut + bas + gauche == 0 ? 1 : 0, haut == 0 && bas == 1 ? 1 : 0, haut + bas == 0 ? 1 : 0};
		for (int s = 0; s < 4; s++) if ((q >> 4 + s & 1) == 0) return new int[] {bord[2], s == 0 || s == 3 ? 1 : 0, s < 2 ? 1 : 0, 0};
		return new int[] {Toiles.index("tapis_champ_0_0")[w * 6 + u], 0, 0, 0};
	}

	private static void cote(Geo g, int k, int base, int[] c) {
		double[][] p = {{0, 1}, {1, 1}, {1, 0}, {0, 0}}, uv = new double[4][];
		for (int i = 0; i < 4; i++) {
			double u = c[1] == 1 ? 1 - p[i][0] : p[i][0], w = c[2] == 1 ? 1 - p[i][1] : p[i][1];
			uv[i] = c[3] == 1 ? new double[] {w, u} : new double[] {u, w};
		}
		g.quad(Toiles.t(k, 0, 0, 0), Toiles.t(k, 1, 0, 0), Toiles.t(k, 1, 1, 0), Toiles.t(k, 0, 1, 0), base + c[0], uv, Toiles.n(k, 0, 0, -1));
	}

	/** Plus grand tapis rond d'un seul dessin. */
	private static final int ROND = 11;

	/** Un disque au milieu du rectangle pose ; autour, le bloc garde sa matiere, celle du sol. */
	private static void rond(Geo g, int[] a, Piece p) {
		bloc(g, a[5] == 0);
		if (a[5] == 0) g.sol(0, 0, 1, 1, 0, P, false);
		else {
			Piece s = Piece.values()[a[5] - 1];
			int[] q = s == Piece.SOL_HONGRIE ? Toiles.HONGRIE : Toiles.PERIODES.get(sol(s));
			Toiles.sol(g, Toiles.base(s == Piece.SOL_HONGRIE ? "sol_hongrie" : sol(s)), Toiles.MASQUES[a[6]], a[8] * q[0] + a[7], q[0] * q[1]);
		}
		int l = Math.max(1, a[1]), h = Math.max(1, a[3]), d = Math.min(ROND, Math.min(l, h)), i = a[1] == 0 ? 0 : a[2] - (l - d) / 2, j = a[1] == 0 ? 0 : a[4] - (h - d) / 2;
		if (i < 0 || j < 0 || i >= d || j >= d) return;
		int m = Toiles.index("tapis_rond_" + d)[j * d + i];
		if (m >= 0) dessus(g, 1 + 1 / 400.0, Toiles.base("tapis_" + p.id.split("_")[2]) + m, false, false, false);
	}

	private static void tapis(Geo g, int[] a, Piece p) {
		if (p.id.startsWith("tapis_rond_")) {
			rond(g, a, p);
			return;
		}
		boolean plein = p.genre.plein();
		double y = plein ? 1 : 1 / 16.0;
		int base = Toiles.base("tapis_" + p.id.split("_")[1]), q = a[0];
		int[] bord = Toiles.index("tapis_bord");
		boolean nord = (q >> 3 & 1) == 0, est = (q & 1) == 0, sud = (q >> 1 & 1) == 0, ouest = (q >> 2 & 1) == 0;
		int vides = (nord ? 1 : 0) + (est ? 1 : 0) + (sud ? 1 : 0) + (ouest ? 1 : 0);
		if (plein) {
			// les quatre cotes portent aussi le tapis : on peut en faire un mur
			for (int k = 0; k < 4; k++) {
				int[] c = k == 0 ? new int[] {a[5], 1} : k == 1 ? new int[] {a[6], 1} : k == 2 ? new int[] {-a[5], 1} : new int[] {-a[6], 1};
				cote(g, k, base, carreauTapis(a[7] == 1 ? 255 : a[9 + k], Math.floorMod(c[0], 6), a[8]));
			}
			g.sol(0, 0, 1, 1, 0, P, false);
		} else for (int k = 0; k < 4; k++) if ((q >> (k + 3) % 4 & 1) == 0) g.quad(Toiles.t(k, 0, 0, 0), Toiles.t(k, 1, 0, 0), Toiles.t(k, 1, y, 0), Toiles.t(k, 0, y, 0), base + bord[0], new double[][] {{0, 0.06}, {1, 0.06}, {1, 0}, {0, 0}}, Toiles.n(k, 0, 0, -1));
		if (a[7] == 1) {
			dessus(g, y, base + Toiles.index("tapis_champ_0_0")[a[6] * 6 + a[5]], false, false, false);
			return;
		}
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

	/** Hauteur du pied a l'abscisse x : a au bord ouest, zero au milieu, b au bord est, en demi-blocs. */
	private static double pied(int a, int b, double x) {
		return x < 0.5 ? a * (0.5 - x) : b * (x - 0.5);
	}

	/** Boite qui suit la pente ; pliee au milieu si les deux moities n'ont pas la meme. */
	private static void barre(Geo g, int a, int b, double x0, double y0, double z0, double x1, double y1, double z1, int m, boolean ouest, boolean est) {
		if (a != -b && x0 < 0.5 && x1 > 0.5) {
			barre(g, a, b, x0, y0, z0, 0.5, y1, z1, m, ouest, false);
			barre(g, a, b, 0.5, y0, z0, x1, y1, z1, m, false, est);
			return;
		}
		double p = pied(a, b, x0), q = pied(a, b, x1);
		g.quad(v(x0, y0 + p, z1), v(x1, y0 + q, z1), v(x1, y1 + q, z1), v(x0, y1 + p, z1), m, v(0, 0, 1));
		g.quad(v(x0, y0 + p, z0), v(x1, y0 + q, z0), v(x1, y1 + q, z0), v(x0, y1 + p, z0), m, v(0, 0, -1));
		g.quad(v(x0, y1 + p, z0), v(x1, y1 + q, z0), v(x1, y1 + q, z1), v(x0, y1 + p, z1), m, v(0, 1, 0));
		if (y0 > 0.01 || p != 0 || q != 0) g.quad(v(x0, y0 + p, z0), v(x1, y0 + q, z0), v(x1, y0 + q, z1), v(x0, y0 + p, z1), m, v(0, -1, 0));
		if (ouest) g.quad(v(x0, y0 + p, z0), v(x0, y0 + p, z1), v(x0, y1 + p, z1), v(x0, y1 + p, z0), m, v(-1, 0, 0));
		if (est) g.quad(v(x1, y0 + q, z0), v(x1, y0 + q, z1), v(x1, y1 + q, z1), v(x1, y1 + q, z0), m, v(1, 0, 0));
	}

	private static void travee(Geo g, int[] a, String id) {
		int e = a[4], f = a[5];
		boolean ouest = a[3] == 1, est = a[2] == 1;
		String n = "balustre_" + id.substring(11);
		int m = Toiles.base(n);
		barre(g, e, f, 0, 0, 0.3, 1, 2 / 16.0, 0.7, P, ouest, est);
		barre(g, e, f, 0, 13 / 16.0, 0.33, 1, 14 / 16.0, 0.67, F, ouest, est);
		barre(g, e, f, 0, 14 / 16.0, 0.24, 1, 1, 0.76, P, ouest, est);
		// contre une colonne, les lisses entrent dedans
		for (int k = 0; k < 2; k++) if (a[3 - k] == 2) {
			double x0 = k == 0 ? -0.5 : 1, x1 = x0 + 0.5, y = pied(e, f, k);
			barre(g, 0, 0, x0, y, 0.3, x1, y + 2 / 16.0, 0.7, P, false, false);
			barre(g, 0, 0, x0, y + 13 / 16.0, 0.33, x1, y + 14 / 16.0, 0.67, F, false, false);
			barre(g, 0, 0, x0, y + 14 / 16.0, 0.24, x1, y + 1, 0.76, P, false, false);
		}
		if (n.endsWith("arcades") || n.endsWith("fer_forge") || n.endsWith("entrelacs")) {
			if (e == -f) ajoure(g, v(0, pied(e, f, 0), 0.5), v(1, f, 0), v(0, 1, 0), m, 0, 1);
			else for (int k = 0; k < 2; k++) {
				double x = k * 0.5, y = pied(e, f, x);
				ajoure(g, v(x, y, 0.5), v(0.5, pied(e, f, x + 0.5) - y, 0), v(0, 1, 0), m, x, x + 0.5);
			}
			return;
		}
		for (int i = 0; i < 3; i++) {
			double c = (i + 0.5) / 3, y = pied(e, f, c), k = i == 1 && e != -f ? 0 : c < 0.5 || i == 1 && e == -f && f == 0 ? -e : f;
			// le balustre reste droit ; seul son pied suit la pente
			ajoure(g, v(c - 0.166, y - k * 0.166, 0.5), v(0.332, k * 0.332, 0), v(0, 1, 0), m, 0.334, 0.666);
			ajoure(g, v(c, y, 0.334), v(0, 0, 0.332), v(0, 1, 0), m, 0.334, 0.666);
		}
	}

	/** montees : cotes d'ou part une rampe ; le poteau est alors plus haut, pour la recevoir. */
	private static void poteau(Geo g, int suites, int montees) {
		double q = 0.33, e = montees != 0 ? 0.35 : 0, h = 1.06 + e;
		int m = Toiles.base("poteau");
		g.boite(0.10, 0, 0.10, 0.90, 0.18 + e, 0.90, P);
		for (int k = 0; k < 4; k++) g.quad(Toiles.t(k, 0.5 - q, 0.18 + e, 0.5 + q), Toiles.t(k, 0.5 + q, 0.18 + e, 0.5 + q), Toiles.t(k, 0.5 + q, h, 0.5 + q), Toiles.t(k, 0.5 - q, h, 0.5 + q), m, new double[][] {{0, 1}, {1, 1}, {1, 0}, {0, 0}}, Toiles.n(k, 0, 0, 1));
		g.boite(0.08, h, 0.08, 0.92, h + 0.12, 0.92, P);
		// la lisse voisine vient mourir contre le poteau, droite ou montante
		for (int s = 0; s < 4; s++) if ((suites >> s & 1) == 1) {
			int b = montees >> s & 1;
			Geo o = new Geo();
			barre(o, 0, b, 0.83, 0, 0.3, 1, 2 / 16.0, 0.7, P, false, false);
			barre(o, 0, b, 0.83, 13 / 16.0, 0.33, 1, 14 / 16.0, 0.67, F, false, false);
			barre(o, 0, b, 0.83, 14 / 16.0, 0.24, 1, 1, 0.76, P, false, false);
			for (Geo.Face c : o.faces) {
				double[] n = c.normale();
				for (int i = 0; i < 4; i++) for (int t = 0; t < s; t++) c.p[i] = v(1 - c.p[i][2], c.p[i][1], c.p[i][0]);
				for (int t = 0; t < s; t++) n = v(-n[2], n[1], n[0]);
				g.quad(c.p[0], c.p[1], c.p[2], c.p[3], c.m, n);
			}
		}
	}

	// ---------------------------------------------------------------- cheminee en kit, boiseries d'escalier, panneaux plats

	private static void atre(Geo g, int[] a, Piece p) {
		// repere de la cheminee entiere : cinq blocs de large ; a[1] = 1 pour ne pas deborder
		int[] c = {5, 1, 0};
		switch (p) {
			case CHEMINEE_K_PIED -> {
				int m = Toiles.carreau("cheminee_5", 10);
				pave(g, c, m, 32, 64, 0, 12, 10, true);
				pave(g, c, m, 35, 61, 12, 32, 7, true);
			}
			case CHEMINEE_K_JAMBAGE -> pave(g, c, a[6] == 1 ? Toiles.carreau("cheminee_milieu", 0) : Toiles.carreau("cheminee_5", 5), 35, 61, -1, 33, 7, true);
			case CHEMINEE_K_TETE -> {
				pave(g, c, Toiles.carreau("cheminee_5", 0), 35, 61, 0, 32, 7, true);
				console(g, Toiles.carreau("cheminee_5", 0), 6 / 32.0);
				g.nuance = 0.6f;
				g.sol(3 / 32.0, 0, 29 / 32.0, 7 / 32.0, 0, P, false);
				g.nuance = 1;
			}
			case CHEMINEE_K_LINTEAU, CHEMINEE_K_MILIEU -> {
				pave(g, c, Toiles.carreau("cheminee_5", p == Piece.CHEMINEE_K_LINTEAU ? 1 : 2), 32, 64, 0, 32, 4, true);
				double x0 = a[4] == 1 ? -0.25 : 0, x1 = a[5] == 1 ? 1.25 : 1;
				if (a[4] == 1) g.plan(x0, 0, 0, 1, 3.9 / 32, P);
				if (a[5] == 1) g.plan(1, 0, x1, 1, 3.9 / 32, P);
				g.nuance = 0.6f;
				g.sol(x0, 0, x1, 4 / 32.0, 0, P, false);
				g.nuance = 1;
			}
			case CHEMINEE_K_TABLETTE -> {
				tablette(g, 0, a[0] == 0, a[1] == 0);
			}
			default -> {
				if (a[2] == 1) {
					g.nuance = 0.2f;
					g.plan(a[4] == 1 ? -0.25 : 0, 0, a[5] == 1 ? 1.25 : 1, 1, 0.01, F);
					g.nuance = 1;
				}
				if (a[3] == 0) g.boite(0, 0, 0, 1, 0.07, 1, F);
				// un cadre de pierre autour du feu, contre les jambages et sous le linteau
				double z = 2.6 / 32, h = a[6] == 1 ? 1 : 26 / 32.0;
				if (a[4] == 1) g.boite(-3 / 32.0, 0, 0, 3 / 32.0, h, z, F);
				if (a[5] == 1) g.boite(29 / 32.0, 0, 0, 35 / 32.0, h, z, F);
				if (a[6] == 0) g.boite(a[4] == 1 ? -3 / 32.0 : 0, h, 0, a[5] == 1 ? 35 / 32.0 : 1, 1, z, F);
			}
		}
	}

	private static void rampant(Geo g, int[] a, Piece p) {
		boolean plinthe = p == Piece.RAMPANT_PLINTHE, cimaise = p == Piece.RAMPANT_CIMAISE;
		int m = plinthe || cimaise ? Toiles.base(p.id) : Toiles.carreau(p.id, a[0]), e = a[1], f = a[2];
		double z = plinthe || cimaise ? 0.11 : 0.09, bas = cimaise ? 10 / 32.0 : 0, haut = plinthe ? 12 / 32.0 : cimaise ? 22 / 32.0 : 1;
		boolean dessus = plinthe || cimaise || a[0] >= 2, dessous = cimaise || a[0] % 2 == 1 && (e < 0 || f < 0);
		int n = e == -f ? 1 : 2;
		for (int k = 0; k < n; k++) {
			double x0 = k / 2.0, x1 = n == 1 ? 1 : x0 + 0.5, s = pied(e, f, x0), t = pied(e, f, x1);
			g.quad(v(x0, bas + s, z), v(x1, bas + t, z), v(x1, haut + t, z), v(x0, haut + s, z), m, new double[][] {{x0, 1 - bas}, {x1, 1 - bas}, {x1, 1 - haut}, {x0, 1 - haut}}, v(0, 0, 1));
			// derriere, si rien ne le cache
			if (a[5] == 0) g.quad(v(x0, bas + s, 0), v(x1, bas + t, 0), v(x1, haut + t, 0), v(x0, haut + s, 0), P, v(0, 0, -1));
			// le pied descend jusqu'au creux des marches
			if (a[0] % 2 == 1 && !cimaise && Math.abs(t - s) > 1e-6) for (int q = 0; q < (a[5] == 0 ? 2 : 1); q++) g.quad(v(x0, s - 0.5, q == 0 ? z : 0), v(x1, t - 0.5, q == 0 ? z : 0), v(x1, t, q == 0 ? z : 0), v(x0, s, q == 0 ? z : 0), P, v(0, 0, q == 0 ? 1 : -1));
			if (dessus) g.quad(v(x0, haut + s, 0), v(x1, haut + t, 0), v(x1, haut + t, z), v(x0, haut + s, z), P, v(0, 1, 0));
			if (dessous) g.quad(v(x0, bas + s, 0), v(x1, bas + t, 0), v(x1, bas + t, z), v(x0, bas + s, z), P, v(0, -1, 0));
		}
		double s = pied(e, f, 0), t = pied(e, f, 1);
		for (int k = 0; k < 2; k++) if (a[3 + k] == 2) {
			double x0 = k == 0 ? -0.5 : 1, x1 = x0 + 0.5, y = k == 0 ? s : t, u = k == 0 ? 0.5 : 0;
			g.quad(v(x0, bas + y, z), v(x1, bas + y, z), v(x1, haut + y, z), v(x0, haut + y, z), m, new double[][] {{u, 1 - bas}, {u + 0.5, 1 - bas}, {u + 0.5, 1 - haut}, {u, 1 - haut}}, v(0, 0, 1));
			if (dessus) g.sol(x0, 0, x1, z, haut + y, P, true);
		}
		if (a[3] == 0) g.quad(v(0, bas + s, 0), v(0, bas + s, z), v(0, haut + s, z), v(0, haut + s, 0), P, v(-1, 0, 0));
		if (a[4] == 0) g.quad(v(1, bas + t, 0), v(1, bas + t, z), v(1, haut + t, z), v(1, haut + t, 0), P, v(1, 0, 0));
	}

	private static void plat(Geo g, int[] a, Piece p) {
		double z = a[3] == 1 ? 0.06 : 0.5;
		int m = Toiles.carreau(p.id + "_1_" + a[0], a[1]), suite = p == Piece.PLAT_CLAIRE || p == Piece.PLAT_PICS ? Toiles.carreau(p.id + "_suite", 0) : -1;
		if (a[6] == 0) {
			pan(g, 0, z, m);
			if (a[4] == 1) ajoure(g, v(-0.5, 0, z), v(0.5, 0, 0), v(0, 1, 0), m, 0.5, 1);
			if (a[5] == 1) ajoure(g, v(1, 0, z), v(0.5, 0, 0), v(0, 1, 0), m, 0, 0.5);
			if (suite >= 0) for (int i = 1; i <= a[2]; i++) pan(g, -i, z, suite);
			return;
		}
		// angle ou croisement : un demi-panneau vers chaque voisin, un montant au milieu
		for (int s = 0; s < 4; s++) if ((a[6] >> s & 1) == 1) {
			double u = s == 0 || s == 1 ? 0.5 : 0, l = (a[4] >> s & 1) == 1 ? 1 : 0.5;
			double[] d = v(SENS[s][0], 0, SENS[s][1]);
			for (double k = 0; k < l; k += 0.5) {
				double c = k == 0 ? u : 0.5 - u, x = 0.5 + d[0] * k, y = 0.5 + d[2] * k;
				// l'image court toujours vers l'est ou vers le sud
				if (s < 2) ajoure(g, v(x, 0, y), v(d[0] / 2, 0, d[2] / 2), v(0, 1, 0), m, c, c + 0.5);
				else ajoure(g, v(x + d[0] / 2, 0, y + d[2] / 2), v(-d[0] / 2, 0, -d[2] / 2), v(0, 1, 0), m, c, c + 0.5);
			}
		}
		double e = 0.08, h = p == Piece.PLAT_PICS ? 0.36 : p == Piece.PLAT_CRETE ? 0.40 : 1;
		g.boite(0.5 - e, suite >= 0 ? -a[2] : 0, 0.5 - e, 0.5 + e, h, 0.5 + e, P);
		if (h < 1) {
			g.boite(0.5 - 1.5 * e, h, 0.5 - 1.5 * e, 0.5 + 1.5 * e, h + 0.08, 0.5 + 1.5 * e, F);
			pans(g, 0, 0.5, 0.5, h + 0.08, h + 0.42, 0.10, 0.01, F);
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
	/** Rangees de l'image « moulures » (outils/toiles/lot2.py) : socle, tailloir, bague, filet, doucine, petite moulure. */
	private static final int SOCLE = 0, TAILLOIR = 1, BAGUE = 2, FILET = 3, DOUCINE = 4, LISTEL = 5;
	private static final double[][] MOULURES = {{0, 10}, {10, 15}, {15, 19}, {19, 22}, {22, 29}, {29, 32}};

	private static double[][] moulure(int l, double u0, double u1, double u2, double u3) {
		double w0 = (MOULURES[l][0] + 0.02) / 32, w1 = (MOULURES[l][1] - 0.02) / 32;
		return new double[][] {{u0, w1}, {u1, w1}, {u2, w0}, {u3, w0}};
	}

	private static double borne01(double x) {
		return Math.max(0, Math.min(1, x));
	}

	/** Tronc a huit pans dont la face porte une rangee de moulures. */
	private static void tore(Geo g, int mode, double x, double z, double y0, double y1, double r0, double r1, int l) {
		pans(g, mode, x, z, y0, y1, r0, r1, Toiles.base("moulures"), l);
	}

	private static void pans(Geo g, int mode, double x, double z, double y0, double y1, double r0, double r1, int m) {
		pans(g, mode, x, z, y0, y1, r0, r1, m, -1);
	}

	private static void pans(Geo g, int mode, double x, double z, double y0, double y1, double r0, double r1, int m, int moule) {
		double a = 0.62, h = Math.min(1, Math.hypot(y1 - y0, r1 - r0));
		double[][] o = {{-a, 1}, {a, 1}, {1, a}, {1, -a}, {a, -1}, {-a, -1}, {-1, -a}, {-1, a}};
		for (int i = 0; i < 8; i++) {
			double[] p = o[i], q = o[(i + 1) % 8];
			double[][] c = {v(x + p[0] * r0, y0, z + p[1] * r0), v(x + q[0] * r0, y0, z + q[1] * r0), v(x + q[0] * r1, y1, z + q[1] * r1), v(x + p[0] * r1, y1, z + p[1] * r1)};
			if (cache(mode, c)) continue;
			double l0 = Geo.dist(new double[] {c[0][0], c[0][2]}, new double[] {c[1][0], c[1][2]}) / 2, l1 = Geo.dist(new double[] {c[3][0], c[3][2]}, new double[] {c[2][0], c[2][2]}) / 2;
			double[][] uv = m < Toiles.CODE && h < 0.06 ? null : new double[][] {{0.5 - l0, 1}, {0.5 + l0, 1}, {0.5 + l1, 1 - h}, {0.5 - l1, 1 - h}};
			if (moule >= 0) uv = moulure(moule, 0.5 - l0, 0.5 + l0, 0.5 + l1, 0.5 - l1);
			g.quad(c[0], c[1], c[2], c[3], m, uv, v((p[0] + q[0]) * (y1 - y0), 2 * (r0 - r1), (p[1] + q[1]) * (y1 - y0)));
		}
	}

	/** Dessus ou dessous d'un tronc a huit pans. */
	private static void disque(Geo g, int mode, double x, double z, double y, double r, int m, boolean haut) {
		double a = 0.62 * r;
		double[][] o = {{-a, r}, {a, r}, {r, a}, {r, -a}, {a, -r}, {-a, -r}, {-r, -a}, {-r, a}};
		for (int[] q : new int[][] {{0, 1, 2, 7}, {7, 2, 3, 6}, {6, 3, 4, 5}}) {
			double[][] c = new double[4][];
			for (int i = 0; i < 4; i++) c[i] = v(x + o[q[i]][0], y, z + o[q[i]][1]);
			if (!cache(mode, c)) g.quad(c[0], c[1], c[2], c[3], m, v(0, haut ? 1 : -1, 0));
		}
	}

	private static void dalle(Geo g, int mode, double x, double z, double q, double y0, double y1, int m, int moule, boolean dessous, boolean dessus) {
		double[][] c = {{-q, q, q, q, 0, 1}, {q, q, q, -q, 1, 0}, {q, -q, -q, -q, 0, -1}, {-q, -q, -q, q, -1, 0}};
		for (double[] f : c) {
			double[][] p = {v(x + f[0], y0, z + f[1]), v(x + f[2], y0, z + f[3]), v(x + f[2], y1, z + f[3]), v(x + f[0], y1, z + f[1])};
			if (!cache(mode, p)) g.quad(p[0], p[1], p[2], p[3], Toiles.base("moulures"), moulure(moule, 0, 1, 1, 0), v(f[4], 0, f[5]));
		}
		double a = mode == 0 ? z - q : 0, b = mode == 2 ? 0 : x - q, d = mode == 3 ? 1 : x + q;
		if (dessous) g.sol(b, a, d, z + q, y0, m, false);
		if (dessus) g.sol(b, a, d, z + q, y1, m, true);
	}

	/** La meme colonne pour un bloc : base, chapiteau, mode (0 au centre, 1 contre le mur nord, 2 dans l'angle nord-ouest, 4 a 7 quart d'une grosse). */
	public static List<Geo.Face> colonne(boolean base, boolean chapiteau, int mode) {
		Geo g = new Geo();
		colonne(g, new int[] {base ? 1 : 0, chapiteau ? 1 : 0, mode, 3}, "colonne_legere_cannele");
		return g.faces;
	}

	private static void colonne(Geo g, int[] a, String id) {
		if (a[2] > 3) {
			grosse(g, a, id);
			return;
		}
		int mode = a[2], fut = Toiles.base("fut_" + id.substring(15));
		double x = mode == 2 ? 0 : mode == 3 ? 1 : 0.5, z = mode == 0 ? 0.5 : 0, r = id.endsWith("faisceau") ? 0.33 : 0.30;
		if (a[0] == 1) {
			dalle(g, mode, x, z, 0.5, 0, 0.30, P, SOCLE, false, true);
			tore(g, mode, x, z, 0.30, 0.46, 0.47, 0.47, TAILLOIR);
			tore(g, mode, x, z, 0.46, 0.58, 0.47, 0.39, BAGUE);
			tore(g, mode, x, z, 0.58, 0.80, 0.39, r, DOUCINE);
			pans(g, mode, x, z, 0.80, 1, r, r, fut);
			return;
		}
		if (a[1] == 0) {
			pans(g, mode, x, z, 0, 1, r, r, fut);
			return;
		}
		tore(g, mode, x, z, 0, 0.12, r + 0.07, r + 0.07, BAGUE);
		disque(g, mode, x, z, 0, r + 0.07, F, false);
		disque(g, mode, x, z, 0.12, r + 0.07, F, true);
		switch (CORBEILLES[a[3]]) {
			case "cloches" -> {
				pans(g, mode, x, z, 0.12, 0.40, r, 0.36, D);
				pans(g, mode, x, z, 0.40, 0.76, 0.36, 0.50, Toiles.base("corbeille_cloches"));
			}
			case "menuise" -> {
				pans(g, mode, x, z, 0.12, 0.56, 0.36, 0.36, Toiles.base("panneau_socle"));
				pans(g, mode, x, z, 0.56, 0.76, 0.36, 0.50, P);
			}
			default -> {
				pans(g, mode, x, z, 0.12, 0.76, r + 0.01, 0.42, Toiles.base("corbeille_" + CORBEILLES[a[3]]));
				for (int q = 0; q < 4; q++) {
					double b = q * Math.PI / 2 + Math.PI / 4, c = Math.cos(b), s = Math.sin(b);
					double[] bout = v(x + c * 0.74, 0, z + s * 0.74);
					if (!cache(mode, new double[][] {bout})) ajoure(g, v(x + c * 0.14, 0.13, z + s * 0.14), v(c * 0.60, 0, s * 0.60), v(0, 0.68, 0), Toiles.base("volute"), 0, 1);
				}
			}
		}
		dalle(g, mode, x, z, 0.55, 0.76, 0.84, F, FILET, true, false);
		dalle(g, mode, x, z, 0.55, 0.84, 1, P, TAILLOIR, false, true);
	}

	/** Un quart d'une grosse colonne de deux blocs ; son centre est au coin du bloc. a[2] - 4 : bit 0, le centre est a l'est ; bit 1, au sud. */
	private static void grosse(Geo g, int[] a, String id) {
		int q = a[2] - 4, fut = Toiles.base((id.endsWith("torse") ? "fut_" : "fut_gros_") + id.substring(15));
		double r = id.endsWith("faisceau") ? 0.76 : 0.72;
		if (a[0] == 1) {
			quartDalle(g, q, 0.94, 0, 0.30, P, SOCLE, false, true);
			quart(g, q, 0.30, 0.46, 0.90, 0.90, Toiles.base("moulures"), TAILLOIR);
			quart(g, q, 0.46, 0.58, 0.90, 0.80, Toiles.base("moulures"), BAGUE);
			quart(g, q, 0.58, 0.80, 0.80, r, Toiles.base("moulures"), DOUCINE);
			quart(g, q, 0.80, 1, r, r, fut);
			return;
		}
		if (a[1] == 0) {
			quart(g, q, 0, 1, r, r, fut);
			return;
		}
		String c = CORBEILLES[a[3]];
		quart(g, q, 0, 0.12, r + 0.08, r + 0.08, Toiles.base("moulures"), BAGUE);
		quartDisque(g, q, 0, r + 0.08, F, false);
		quartDisque(g, q, 0.12, r + 0.08, F, true);
		quart(g, q, 0.12, 0.76, r + 0.01, 0.92, c.equals("menuise") ? Toiles.base("panneau_socle") : Toiles.base("corbeille_" + c));
		double x = q % 2, z = q / 2, dx = x == 0 ? 1 : -1, dz = z == 0 ? 1 : -1, k = Math.sqrt(0.5);
		if (!c.equals("menuise") && !c.equals("cloches")) ajoure(g, v(x + dx * k * 0.62, 0.13, z + dz * k * 0.62), v(dx * k * 0.66, 0, dz * k * 0.66), v(0, 0.64, 0), Toiles.base("volute"), 0, 1);
		quartDalle(g, q, 0.98, 0.76, 0.84, F, FILET, true, false);
		quartDalle(g, q, 1, 0.84, 1, P, TAILLOIR, false, true);
	}

	private static double[] coin(int q, double x, double y, double z) {
		return v(q % 2 == 0 ? x : 1 - x, y, q / 2 == 0 ? z : 1 - z);
	}

	private static double[] dehors(int q, double x, double y, double z) {
		return v(q % 2 == 0 ? x : -x, y, q / 2 == 0 ? z : -z);
	}

	private static void quart(Geo g, int q, double y0, double y1, double r0, double r1, int m) {
		quart(g, q, y0, y1, r0, r1, m, -1);
	}

	private static void quart(Geo g, int q, double y0, double y1, double r0, double r1, int m, int moule) {
		double a = 0.62, h = Math.min(1, Math.hypot(y1 - y0, r1 - r0)), pente = (r0 - r1) / (y1 - y0);
		double[][] o = {{0, 1}, {a, 1}, {1, a}, {1, 0}};
		for (int i = 0; i < 3; i++) {
			double[] p = o[i], s = o[i + 1];
			double l = Math.hypot(p[0] - s[0], p[1] - s[1]), l0 = l * r0, l1 = l * r1, u0 = i == 1 ? 0.5 - l0 / 2 : i == 0 ? 0.5 : 0.5 - l0, u1 = i == 1 ? 0.5 - l1 / 2 : i == 0 ? 0.5 : 0.5 - l1;
			double[][] uv = m < Toiles.CODE && h < 0.06 ? null : new double[][] {{u0, 1}, {u0 + l0, 1}, {u1 + l1, 1 - h}, {u1, 1 - h}};
			if (moule >= 0) uv = moulure(moule, borne01(u0), borne01(u0 + l0), borne01(u1 + l1), borne01(u1));
			g.quad(coin(q, p[0] * r0, y0, p[1] * r0), coin(q, s[0] * r0, y0, s[1] * r0), coin(q, s[0] * r1, y1, s[1] * r1), coin(q, p[0] * r1, y1, p[1] * r1), m, uv, dehors(q, p[0] + s[0], 2 * pente, p[1] + s[1]));
		}
	}

	private static void quartDisque(Geo g, int q, double y, double r, int m, boolean haut) {
		double a = 0.62 * r;
		g.quad(coin(q, 0, y, 0), coin(q, 0, y, r), coin(q, a, y, r), coin(q, r, y, a), m, v(0, haut ? 1 : -1, 0));
		g.quad(coin(q, 0, y, 0), coin(q, r, y, a), coin(q, r, y, 0), coin(q, r, y, 0), m, v(0, haut ? 1 : -1, 0));
	}

	private static void quartDalle(Geo g, int q, double r, double y0, double y1, int m, int moule, boolean dessous, boolean dessus) {
		g.quad(coin(q, 0, y0, r), coin(q, r, y0, r), coin(q, r, y1, r), coin(q, 0, y1, r), Toiles.base("moulures"), moulure(moule, 0, 1, 1, 0), dehors(q, 0, 0, 1));
		g.quad(coin(q, r, y0, 0), coin(q, r, y0, r), coin(q, r, y1, r), coin(q, r, y1, 0), Toiles.base("moulures"), moulure(moule, 0, 1, 1, 0), dehors(q, 1, 0, 0));
		for (int i = 0; i < 2; i++) if (i == 0 ? dessous : dessus) g.quad(coin(q, 0, i == 0 ? y0 : y1, 0), coin(q, r, i == 0 ? y0 : y1, 0), coin(q, r, i == 0 ? y0 : y1, r), coin(q, 0, i == 0 ? y0 : y1, r), m, v(0, i == 0 ? -1 : 1, 0));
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
				else r.add(new double[] {0, 0, 0.3, 1, 1, 0.7});
			}
			case TETE -> r.add(new double[] {0.2, 0, 0.2, 0.8, 0.9, 0.8});
			case COLONNE -> {
				if (a[2] > 3) {
					double w = a[0] == 1 || a[1] == 1 ? 0.95 : 0.72;
					double[] c = coin(a[2] - 4, w, 0, w), k = coin(a[2] - 4, 0, 0, 0);
					r.add(new double[] {Math.min(c[0], k[0]), 0, Math.min(c[2], k[2]), Math.max(c[0], k[0]), 1, Math.max(c[2], k[2])});
					break;
				}
				double q = a[0] == 1 || a[1] == 1 ? 0.5 : 0.31, x = a[2] == 2 ? 0 : a[2] == 3 ? 1 : 0.5;
				r.add(new double[] {Math.max(0, x - q), 0, a[2] == 0 ? 0.5 - q : 0, Math.min(1, x + q), 1, a[2] == 0 ? 0.5 + q : q});
			}
			case ATRE -> r.add(p == Piece.CHEMINEE_K_FOYER ? new double[] {0, 0, 0, 1, a[3] == 1 ? 1 : 0.07, a[3] == 1 ? 0.04 : 1} : p == Piece.CHEMINEE_K_TABLETTE ? new double[] {0, 0, 0, 1, 0.375, 0.69} : new double[] {0, 0, 0, 1, 1, 0.33});
			case RAMPANT -> r.add(p == Piece.RAMPANT_PLINTHE ? new double[] {0, 0, 0, 1, 0.4, 0.1} : new double[] {0, 0, 0, 1, 1, 0.1});
			case PLAT -> r.add(a[3] == 1 ? new double[] {0, 0, 0, 1, 1, 0.12} : new double[] {0, 0, 0.42, 1, 1, 0.58});
			case ECHELLE -> r.add(new double[] {0.05, 0, 0, 0.95, 1, 0.2});
			default -> {
				return null;
			}
		}
		return r;
	}
}
