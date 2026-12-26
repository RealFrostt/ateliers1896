package fr.ateliers1896.forme;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Regarde autour d'une piece pour choisir sa forme : raccords, bouts, angles, bases et chapiteaux. Aucune dependance au jeu. */
public final class Voisinage {
	/** Ce qui est pose dans un bloc. cotes et coupes sont donnes avant rotation. */
	public record Donnee(Piece piece, int tour, boolean miroir, int cotes, int coupes, int large, int i, int j) {
	}

	public interface Monde {
		/** Null s'il n'y a pas de piece. */
		Donnee lire(int x, int y, int z);

		/** Sens de montee d'un escalier a l'endroit : 0 est, 1 sud, 2 ouest, 3 nord ; -1 sinon. */
		int marche(int x, int y, int z);

		boolean plein(int x, int y, int z);
	}

	/** Voisinage pret pour {@link Atelier}, et rotation a appliquer. */
	public record Site(Piece piece, int[] a, int tour, boolean miroir) {
		private static final Map<String, List<Facette>> CACHE = new ConcurrentHashMap<>();

		public List<Facette> facettes() {
			if (CACHE.size() > 20000) CACHE.clear();
			return CACHE.computeIfAbsent(Atelier.cle(piece, a) + tour + miroir, k -> Facette.poser(Atelier.faire(piece, a), tour, miroir));
		}
	}

	/** Est, sud, ouest, nord. */
	private static final int[][] SENS = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};

	private Voisinage() {
	}

	/** Direction du monde pour une direction locale (0 est, 1 sud, 2 ouest, 3 nord). */
	private static int dir(Donnee d, int local) {
		return ((d.miroir && local % 2 == 0 ? local + 2 : local) + d.tour) % 4;
	}

	/** Cote du monde (0 sud, 1 est, 2 nord, 3 ouest) d'un cote local. */
	public static int cote(Donnee d, int local) {
		return Math.floorMod((d.miroir ? -local : local) - d.tour, 4);
	}

	private static boolean decore(Donnee d, int coteMonde) {
		for (int s = 0; s < 4; s++) if ((d.cotes >> s & 1) == 1 && cote(d, s) == coteMonde) return true;
		return false;
	}

	/** Bit de coupe : 0 a 3 horizontal local, 4 haut, 5 bas. */
	public static int bitCoupe(Donnee d, int dirMonde) {
		if (dirMonde > 3) return dirMonde;
		for (int l = 0; l < 4; l++) if (dir(d, l) == dirMonde) return l;
		return 0;
	}

	private static boolean coupe(Donnee a, Donnee b, int dirMonde) {
		int inverse = dirMonde == 4 ? 5 : dirMonde == 5 ? 4 : (dirMonde + 2) % 4;
		return (a.coupes >> bitCoupe(a, dirMonde) & 1) == 1 || (b.coupes >> bitCoupe(b, inverse) & 1) == 1;
	}

	private static boolean suite(Monde m, int x, int y, int z, int dir, int cote) {
		Donnee a = m.lire(x, y, z), b = m.lire(x + (dir < 4 ? SENS[dir][0] : 0), y + (dir == 4 ? 1 : dir == 5 ? -1 : 0), z + (dir < 4 ? SENS[dir][1] : 0));
		return a != null && b != null && a.piece == b.piece && decore(b, cote) && !coupe(a, b, dir);
	}

	private static int compter(Monde m, int x, int y, int z, int dir, int cote, int max) {
		int n = 0, dx = dir < 4 ? SENS[dir][0] : 0, dz = dir < 4 ? SENS[dir][1] : 0, dy = dir == 4 ? 1 : dir == 5 ? -1 : 0;
		while (n < max && suite(m, x + dx * n, y + dy * n, z + dz * n, dir, cote)) n++;
		return n;
	}

	private static boolean pareil(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece == d.piece && (d.piece == Piece.COLONNE || d.piece.genre == Piece.Genre.MURAL ? d.piece == Piece.COLONNE || b.tour == d.tour : b.tour % 2 == d.tour % 2);
	}

	public static Site lire(Monde m, int x, int y, int z) {
		Donnee d = m.lire(x, y, z);
		if (d == null) return null;
		switch (d.piece.genre) {
			case MUR -> {
				int[] a = new int[1 + 4 * Atelier.COTE];
				a[0] = d.cotes;
				for (int s = 0; s < 4; s++) {
					if ((d.cotes >> s & 1) == 0) continue;
					int o = 1 + s * Atelier.COTE, c = cote(d, s), droite = dir(d, new int[] {0, 3, 2, 1}[s]), gauche = (droite + 2) % 4;
					boolean g = suite(m, x, y, z, gauche, c), r = suite(m, x, y, z, droite, c);
					if (d.piece == Piece.DEMI_LUNE) {
						int q = compter(m, x, y, z, gauche, c, 15), b = compter(m, x, y, z, 5, c, 15);
						a[o + 8] = q;
						a[o + 9] = b;
						a[o + 10] = q + 1 + compter(m, x, y, z, droite, c, 15);
						a[o + 11] = b + 1 + compter(m, x, y, z, 4, c, 15);
						continue;
					}
					a[o] = g ? 1 : 0;
					a[o + 1] = r ? 1 : 0;
					if (d.piece == Piece.PANNEAU || d.piece == Piece.PILASTRE || d.piece == Piece.GOTHIQUE) {
						a[o + 4] = compter(m, x, y, z, 4, c, 2);
						a[o + 5] = compter(m, x, y, z, 5, c, 2);
						a[o + 2] = Math.min(1, a[o + 4]);
						a[o + 3] = Math.min(1, a[o + 5]);
						if (d.piece == Piece.PANNEAU) a[o + 4] = a[o + 5] = 0;
						if (d.piece == Piece.PILASTRE) a[o] = a[o + 1] = 0;
					}
					if (d.piece != Piece.PANNEAU && d.piece != Piece.PILASTRE) {
						a[o + 6] = !g && (d.cotes >> (s + 3) % 4 & 1) == 1 ? 1 : 0;
						a[o + 7] = !r && (d.cotes >> (s + 1) % 4 & 1) == 1 ? 1 : 0;
					}
				}
				return new Site(d.piece, a, d.tour, d.miroir);
			}
			case ARC -> {
				return new Site(d.piece, new int[] {Math.max(1, d.large), Math.max(0, Math.min(d.large - 1, d.i)), Math.max(0, Math.min(d.piece.rangs(d.large) - 1, d.j))}, d.tour, d.miroir);
			}
			case RAMPE -> {
				int f = m.marche(x, y - 1, z);
				if (f >= 0) return new Site(d.piece, new int[] {0, 0, 0, 0, 1, pente(m, d, x - SENS[f][0], y - 1, z - SENS[f][1], f) ? 0 : 1, pente(m, d, x + SENS[f][0], y + 1, z + SENS[f][1], f) ? 0 : 1}, f, false);
				int[] a = new int[7];
				int n = 0;
				for (int s = 0; s < 4; s++) {
					int nx = x + SENS[s][0], nz = z + SENS[s][1];
					Donnee b = m.lire(nx, y, nz);
					boolean plat = b != null && b.piece == d.piece && m.marche(nx, y - 1, nz) < 0;
					if (plat || pente(m, d, nx, y, nz, (s + 2) % 4) || pente(m, d, nx, y + 1, nz, s)) {
						a[s] = 1;
						n++;
					}
				}
				// une rampe qui arrive contre un mur va jusqu'a lui
				if (n == 1) for (int s = 0; s < 4; s++) if (a[s] == 1 && a[(s + 2) % 4] == 0 && m.plein(x - SENS[s][0], y, z - SENS[s][1])) {
					a[(s + 2) % 4] = 1;
					break;
				}
				return new Site(d.piece, a, 0, false);
			}
			case SOL -> {
				if (d.piece == Piece.PLANCHER) return new Site(d.piece, new int[] {0, 0}, d.tour % 2, false);
				return new Site(d.piece, new int[] {Math.floorMod(x, 8), Math.floorMod(z, 8)}, 0, false);
			}
			case FRISE -> {
				int[] a = new int[8];
				for (int s = 0; s < 4; s++) {
					Donnee b = m.lire(x + SENS[s][0], y, z + SENS[s][1]);
					a[s] = b != null && b.piece == d.piece ? 1 : 0;
				}
				if (d.piece == Piece.MEDAILLON) {
					int o = rang(m, d, x, y, z, 2), n = rang(m, d, x, y, z, 3);
					a = new int[] {0, 0, 0, 0, o, n, o + 1 + rang(m, d, x, y, z, 0), n + 1 + rang(m, d, x, y, z, 1)};
				} else if (a[0] + a[1] + a[2] + a[3] == 0) a[d.tour % 2] = 1;
				return new Site(d.piece, a, 0, false);
			}
			default -> {
				int[] a = new int[6];
				int e = dir(d, 0);
				a[0] = pareil(m, d, x - SENS[e][0], y, z - SENS[e][1]) ? 1 : 0;
				a[1] = pareil(m, d, x + SENS[e][0], y, z + SENS[e][1]) ? 1 : 0;
				int max = d.piece == Piece.COLONNE ? 15 : 1;
				while (a[4] < max && pareil(m, d, x, y + a[4] + 1, z)) a[4]++;
				while (a[5] < max && pareil(m, d, x, y - a[5] - 1, z)) a[5]++;
				a[2] = Math.min(1, a[4]);
				a[3] = Math.min(1, a[5]);
				if (d.piece == Piece.COLONNE) {
					// seuls le bas, le haut et la bague du milieu changent
					boolean bague = a[4] > 0 && a[5] > 0 && (a[4] == a[5] || a[4] == a[5] + 1) && a[4] + a[5] >= 4;
					int h = a[4], b = a[5];
					a = new int[] {0, 0, 0, 0, h == 0 ? 0 : bague ? 2 : 5, b == 0 ? 0 : bague ? 2 : 1};
				}
				return new Site(d.piece, a, d.tour, d.miroir);
			}
		}
	}

	private static int rang(Monde m, Donnee d, int x, int y, int z, int s) {
		int n = 0;
		while (n < 15) {
			Donnee b = m.lire(x + SENS[s][0] * (n + 1), y, z + SENS[s][1] * (n + 1));
			if (b == null || b.piece != d.piece) break;
			n++;
		}
		return n;
	}

	private static boolean pente(Monde m, Donnee d, int x, int y, int z, int f) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece == d.piece && m.marche(x, y - 1, z) == f;
	}
}
