package fr.ateliers1896.forme;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Regarde autour d'une piece pour choisir sa forme : raccords, bouts, angles, bases et chapiteaux. Aucune dependance au jeu. */
public final class Voisinage {
	/** Ce qui est pose dans un bloc. cotes et coupes sont donnes avant rotation. */
	public record Donnee(Piece piece, int tour, boolean miroir, int cotes, int coupes, int large, int i, int j, int teinte, Piece fond) {
		/** fond : pour un tapis rond, le sol dessine autour du disque, ou null. */
		public Donnee(Piece piece, int tour, boolean miroir, int cotes, int coupes, int large, int i, int j, int teinte) {
			this(piece, tour, miroir, cotes, coupes, large, i, j, teinte, null);
		}

		/** teinte : numero de la matiere principale ; deux panneaux de matieres differentes ne s'unissent pas. */
		public Donnee(Piece piece, int tour, boolean miroir, int cotes, int coupes, int large, int i, int j) {
			this(piece, tour, miroir, cotes, coupes, large, i, j, 0);
		}

		/** Mur incline : il monte vers l'est de son repere. */
		public boolean pente() {
			return piece.genre == Piece.Genre.MUR && large == 1;
		}

		/** Piece a demi engagee dans le mur qui est derriere elle. */
		public boolean applique() {
			return cotes == 2 && piece.applique();
		}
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

	/** Decalage en hauteur vers la voisine : une rangee inclinee monte d'un bloc par bloc. */
	private static int saut(Donnee d, int dir) {
		return dir == 4 ? 1 : dir == 5 ? -1 : !d.pente() ? 0 : dir == dir(d, 0) ? 1 : dir == dir(d, 2) ? -1 : 0;
	}

	/** Livres et objets partagent les memes rayonnages. */
	private static Piece famille(Piece p) {
		return p == Piece.BIBLIOTHEQUE_OBJET ? Piece.BIBLIOTHEQUE : p;
	}

	private static boolean suite(Monde m, int x, int y, int z, int dir, int cote) {
		Donnee a = m.lire(x, y, z);
		if (a == null) return false;
		Donnee b = m.lire(x + (dir < 4 ? SENS[dir][0] : 0), y + saut(a, dir), z + (dir < 4 ? SENS[dir][1] : 0));
		return b != null && famille(a.piece) == famille(b.piece) && a.teinte == b.teinte && a.pente() == b.pente() && (!a.pente() || dir(a, 0) == dir(b, 0)) && decore(b, cote) && !coupe(a, b, dir);
	}

	private static int compter(Monde m, int x, int y, int z, int dir, int cote, int max) {
		int n = 0, dx = dir < 4 ? SENS[dir][0] : 0, dz = dir < 4 ? SENS[dir][1] : 0, dy = dir == 4 ? 1 : dir == 5 ? -1 : 0;
		while (n < max && suite(m, x + dx * n, y + dy * n, z + dz * n, dir, cote)) n++;
		return n;
	}

	/** Cases d'un cote decore : raccords, hauteur au-dessus et au-dessous, angles. */
	private static void cases(Monde m, Donnee d, int x, int y, int z, int s, int[] a, int o) {
		int c = cote(d, s), droite = dir(d, new int[] {0, 3, 2, 1}[s]), gauche = (droite + 2) % 4;
		// un miroir echange la gauche et la droite du dessin
		boolean g = suite(m, x, y, z, gauche, c), r = suite(m, x, y, z, droite, c);
		if (d.piece == Piece.DEMI_LUNE) {
			int q = compter(m, x, y, z, gauche, c, 15), b = compter(m, x, y, z, 5, c, 15);
			a[o + 8] = q;
			a[o + 9] = b;
			a[o + 10] = q + 1 + compter(m, x, y, z, droite, c, 15);
			a[o + 11] = b + 1 + compter(m, x, y, z, 4, c, 15);
			return;
		}
		a[o] = g ? 1 : 0;
		a[o + 1] = r ? 1 : 0;
		if (d.piece.ordinal() > Piece.MEDAILLON.ordinal()) {
			a[o + 2] = suite(m, x, y, z, 4, c) ? 1 : 0;
			a[o + 3] = suite(m, x, y, z, 5, c) ? 1 : 0;
			if (d.piece == Piece.NICHE) a[o + 8] = compter(m, x, y, z, gauche, c, 15) % 2;
			// les livres changent d'un bloc a l'autre, toujours de la meme facon au meme endroit
			if (d.piece == Piece.BIBLIOTHEQUE) a[o + 9] = Math.floorMod((x * 73 + y * 179 + z * 283) ^ (x * 7 + y * 3 + z * 5), 6);
			a[o + 10] = Math.floorMod(d.i, d.piece.variantes());
			return;
		}
		boolean panneau = d.piece == Piece.PANNEAU || d.piece == Piece.INCRUSTE || d.piece == Piece.LAMBRIS || d.piece == Piece.ENCADRE;
		if (panneau || d.piece == Piece.PILASTRE || d.piece == Piece.GOTHIQUE) {
			a[o + 4] = compter(m, x, y, z, 4, c, 2);
			a[o + 5] = compter(m, x, y, z, 5, c, 2);
			a[o + 2] = Math.min(1, a[o + 4]);
			a[o + 3] = Math.min(1, a[o + 5]);
			if (panneau) a[o + 4] = a[o + 5] = 0;
			if (d.piece == Piece.PILASTRE || d.piece == Piece.LAMBRIS) a[o] = a[o + 1] = 0;
			if (d.piece == Piece.LAMBRIS) {
				// la plinthe et la cimaise, elles, filent d'un panneau a l'autre et tournent aux angles
				a[o + 8] = g ? 1 : 0;
				a[o + 9] = r ? 1 : 0;
				if (!d.pente()) {
					a[o + 6] = !g && (d.cotes >> (s + 3) % 4 & 1) == 1 ? 1 : 0;
					a[o + 7] = !r && (d.cotes >> (s + 1) % 4 & 1) == 1 ? 1 : 0;
				}
			}
			if (d.piece == Piece.PILASTRE) {
				a[o + 4] = Math.min(1, a[o + 4]);
				a[o + 5] = Math.min(1, a[o + 5]);
			}
		}
		if (!panneau && d.piece != Piece.PILASTRE && !d.pente()) {
			a[o + 6] = !g && (d.cotes >> (s + 3) % 4 & 1) == 1 ? 1 : 0;
			a[o + 7] = !r && (d.cotes >> (s + 1) % 4 & 1) == 1 ? 1 : 0;
		}
	}

	/** Cotes decores et visibles : contre un bloc plein, le relief n'est pas dessine. */
	private static int visibles(Monde m, Donnee d, int x, int y, int z) {
		int r = d.cotes;
		for (int s = 0; s < 4; s++) {
			int[] v = SENS[new int[] {1, 0, 3, 2}[cote(d, s)]];
			if (m.plein(x + v[0], y, z + v[1])) r &= ~(1 << s);
		}
		return r;
	}

	/** Colonne logee dans le mur : au milieu de la face, ou dans l'angle si le mur tourne juste a cote. */
	private static Site colonneMurale(Monde m, Donnee d, int x, int y, int z) {
		int[] a = new int[6];
		for (int s = 0; s < 4; s++) {
			int[] v = SENS[new int[] {1, 0, 3, 2}[s]], r = SENS[new int[] {0, 3, 2, 1}[s]];
			if (m.plein(x + v[0], y, z + v[1])) continue;
			a[s] = m.plein(x + v[0] - r[0], y, z + v[1] - r[1]) ? 2 : m.plein(x + v[0] + r[0], y, z + v[1] + r[1]) ? 3 : 1;
		}
		int h = 0, b = 0;
		while (h < 15 && colonne(m, d, x, y + h + 1, z)) h++;
		while (b < 15 && colonne(m, d, x, y - b - 1, z)) b++;
		boolean bague = h > 0 && b > 0 && (h == b || h == b + 1) && h + b >= 4;
		a[4] = h == 0 ? 0 : bague ? 2 : 5;
		a[5] = b == 0 ? 0 : bague ? 2 : 1;
		return new Site(d.piece, a, 0, false);
	}

	private static boolean colonne(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece == d.piece;
	}

	private static Site mur(Monde m, Donnee brut, int x, int y, int z) {
		if (brut.piece == Piece.COLONNE_MURALE || brut.piece == Piece.COLONNE_MURALE_CARREE) return colonneMurale(m, brut, x, y, z);
		Donnee d = new Donnee(brut.piece, brut.tour, brut.miroir, visibles(m, brut, x, y, z), brut.coupes, brut.large, brut.i, brut.j, brut.teinte);
		if (!d.pente()) {
			int[] a = new int[1 + 4 * Atelier.COTE];
			a[0] = d.cotes;
			for (int s = 0; s < 4; s++) if ((d.cotes >> s & 1) == 1) cases(m, d, x, y, z, s, a, 1 + s * Atelier.COTE);
			return new Site(d.piece, a, d.tour, d.miroir);
		}
		int[] a = new int[5 + 4 * Atelier.COTE];
		a[0] = 16 + (d.cotes & 5);
		Donnee h = m.lire(x, y + 1, z), b = m.lire(x, y - 1, z);
		int e = dir(d, 0);
		a[1] = h != null && h.pente() && dir(h, 0) == e ? 2 : h != null ? 0 : m.plein(x, y + 1, z) ? 3 : 1;
		a[2] = -1;
		a[4] = m.plein(x + SENS[e][0], y + 1, z + SENS[e][1]) ? 0 : 1;
		if (b != null && b.pente() && dir(b, 0) == e) {
			a[2] = b.piece.ordinal();
			for (int s = 0; s < 4; s += 2) for (int q = 0; q < 4; q += 2) if ((b.cotes >> q & 1) == 1 && cote(b, q) == cote(d, s)) {
				a[3] |= 1 << s;
				cases(m, b, x, y - 1, z, q, a, 5 + s * Atelier.COTE + Atelier.COTE);
			}
		}
		for (int s = 0; s < 4; s += 2) if ((d.cotes >> s & 1) == 1) cases(m, d, x, y, z, s, a, 5 + s * Atelier.COTE);
		return new Site(d.piece, a, d.tour, d.miroir);
	}

	/** Niveau du bandeau dans un bloc de mur : 0 aucun, 3 bandeau, 4 cimaise en haut d'un lambris. */
	private static int bandeau(Monde m, int x, int y, int z) {
		Donnee b = m.lire(x, y, z), h = m.lire(x, y + 1, z);
		return b == null ? 0 : b.piece == Piece.CIMAISE ? 3 : b.piece == Piece.LAMBRIS && (h == null || h.piece != Piece.LAMBRIS) ? 4 : 0;
	}

	/** Une colonne au mur porte sa bague a la hauteur du bandeau de ce mur. */
	private static void baguer(Monde m, Donnee d, int x, int y, int z, int haut, int bas, int[] a) {
		int[] v = SENS[dir(d, 3)];
		int trouve = 0;
		for (int i = -bas; i <= haut; i++) trouve = Math.max(trouve, bandeau(m, x + v[0], y + i, z + v[1]));
		if (trouve == 0 || haut == 0 || bas == 0) return;
		int ici = bandeau(m, x + v[0], y, z + v[1]);
		a[4] = ici > 0 ? 2 : 5;
		a[5] = ici > 0 ? ici : 1;
	}

	private static boolean ronde(Piece p) {
		return p == Piece.COLONNE || p == Piece.COLONNE_CARREE;
	}

	private static boolean pareil(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		if (b == null || b.applique() != d.applique() || d.applique() && b.tour != d.tour) return false;
		return b.piece == d.piece && (ronde(d.piece) || d.piece.genre == Piece.Genre.MURAL ? ronde(d.piece) || b.tour == d.tour : b.tour % 2 == d.tour % 2);
	}

	public static Site lire(Monde m, int x, int y, int z) {
		Donnee d = m.lire(x, y, z);
		if (d == null) return null;
		if (Toiles.est(d.piece)) return Toiles.lire(m, d, x, y, z);
		switch (d.piece.genre) {
			case MUR -> {
				return mur(m, d, x, y, z);
			}
			case ARC -> {
				return new Site(d.piece, new int[] {Math.max(1, d.large), Math.max(0, Math.min(d.large - 1, d.i)), Math.max(0, Math.min(d.piece.rangs(d.large) - 1, d.j)), d.applique() ? 1 : 0}, d.tour, d.miroir);
			}
			case KIT -> {
				return new Site(d.piece, new int[] {Math.max(0, Math.min(d.piece.large - 1, d.i)), Math.max(0, Math.min(d.piece.haut - 1, d.j)), d.applique() ? 1 : 0}, d.tour, d.miroir);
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
				if (d.piece == Piece.PLAFOND_CAISSONS) return new Site(d.piece, new int[] {Math.floorMod(x, 3), Math.floorMod(z, 3)}, 0, false);
				if (d.piece == Piece.PLAFOND_SOLIVES || d.piece == Piece.PLAFOND_VOLIGES) return d.tour % 2 == 0 ? new Site(d.piece, new int[] {Math.floorMod(x, 3), Math.floorMod(z, 3)}, 0, false) : new Site(d.piece, new int[] {Math.floorMod(z, 3), Math.floorMod(-x, 3)}, 1, false);
				if (d.piece.id.startsWith("plafond_")) return new Site(d.piece, new int[] {Math.floorMod(x, 6), Math.floorMod(z, 6)}, 0, false);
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
				if (d.piece == Piece.TAPIS || d.piece == Piece.TAPIS_MOTIF) return tapis(m, d, x, y, z);
				int[] a = new int[10];
				int e = dir(d, 0);
				a[0] = pareil(m, d, x - SENS[e][0], y, z - SENS[e][1]) ? 1 : 0;
				a[1] = pareil(m, d, x + SENS[e][0], y, z + SENS[e][1]) ? 1 : 0;
				int max = ronde(d.piece) || d.piece == Piece.VITRAIL_ROSACE ? 15 : d.piece == Piece.RIDEAU_RETENU ? 2 : 1;
				while (a[4] < max && pareil(m, d, x, y + a[4] + 1, z)) a[4]++;
				while (a[5] < max && pareil(m, d, x, y - a[5] - 1, z)) a[5]++;
				a[2] = Math.min(1, a[4]);
				a[3] = Math.min(1, a[5]);
				if (ronde(d.piece)) {
					// seuls le bas, le haut et la bague du milieu changent
					boolean bague = a[4] > 0 && a[5] > 0 && (a[4] == a[5] || a[4] == a[5] + 1) && a[4] + a[5] >= 4;
					int h = a[4], b = a[5];
					a = new int[] {0, 0, 0, 0, h == 0 ? 0 : bague ? 2 : 5, b == 0 ? 0 : bague ? 2 : 1, 0};
					if (d.applique()) baguer(m, d, x, y, z, h, b, a);
				}
				if (d.piece == Piece.VITRAIL_ROSACE) {
					while (a[8] < 15 && pareil(m, d, x - SENS[e][0] * (a[8] + 1), y, z - SENS[e][1] * (a[8] + 1))) a[8]++;
					a[8] %= 2;
					a[9] = a[5] % 2;
					a[4] = a[5] = 0;
				}
				if (a.length > 7) a[7] = Math.floorMod(d.i, d.piece.variantes());
				if (d.applique()) a[6] = 1;
				return new Site(d.piece, a, d.tour, d.miroir);
			}
		}
	}

	/** Meme tapis : meme couleur, champ ou motif. */
	private static boolean tisse(Monde m, Donnee d, int x, int y, int z, boolean motif) {
		Donnee b = m.lire(x, y, z);
		return b != null && (b.piece == Piece.TAPIS_MOTIF || !motif && b.piece == Piece.TAPIS) && Math.floorMod(b.i, 4) == Math.floorMod(d.i, 4);
	}

	private static Site tapis(Monde m, Donnee d, int x, int y, int z) {
		int[] a = new int[13];
		for (int s = 0; s < 4; s++) {
			int[] u = SENS[s], v = SENS[(s + 1) % 4];
			a[s] = tisse(m, d, x + u[0], y, z + u[1], false) ? 1 : 0;
			a[4 + s] = tisse(m, d, x + u[0] + v[0], y, z + u[1] + v[1], false) ? 1 : 0;
		}
		a[8] = Math.floorMod(d.i, 4);
		if (d.piece == Piece.TAPIS_MOTIF) {
			while (a[9] < 15 && tisse(m, d, x - a[9] - 1, y, z, true)) a[9]++;
			while (a[10] < 15 && tisse(m, d, x, y, z - a[10] - 1, true)) a[10]++;
			a[9] %= 2;
			a[10] %= 2;
			a[11] = tisse(m, d, x + 1, y, z, true) ? 1 : 0;
			a[12] = tisse(m, d, x, y, z + 1, true) ? 1 : 0;
			for (int s = 0; s < 8; s++) a[s] = 1;
			for (int s = 0; s < 4; s++) a[s] = tisse(m, d, x + SENS[s][0], y, z + SENS[s][1], false) ? 1 : 0;
		}
		return new Site(d.piece, a, 0, false);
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
