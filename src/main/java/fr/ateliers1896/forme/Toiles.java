package fr.ateliers1896.forme;

import java.awt.image.BufferedImage;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import javax.imageio.ImageIO;

import fr.ateliers1896.forme.Voisinage.Donnee;
import fr.ateliers1896.forme.Voisinage.Monde;
import fr.ateliers1896.forme.Voisinage.Site;

import static fr.ateliers1896.forme.Geo.v;

/**
 * Pieces dessinees par outils/toiles/faire.py : une seule image par face, qui s'adapte a la taille posee. Aucune dependance au jeu.
 * Matiere d'une face : CODE + numero de toile + numero de carreau. Le client compose l'image avec les blocs choisis.
 */
public final class Toiles {
	public static final int CODE = 1 << 30, SOMBRE = 1 << 29;
	/** Longueur maximale regardee autour d'une fenetre. */
	public static final int LOIN = 62;
	/** Plus grande fenetre d'un seul dessin ; au-dela, plusieurs cote a cote. */
	public static final int FENETRE_MAX = 12;
	/** Largeurs possibles d'une arche. */
	public static final int ARCHE_MIN = 2, ARCHE_MAX = 16;

	/** couleur : l'image porte ses propres couleurs. moyenne : la matiere n'apporte que sa teinte. */
	public record Toile(String nom, int colonnes, int rangees, boolean couleur, boolean moyenne) {
	}

	private static final List<Toile> TOUTES = new ArrayList<>();
	private static final Map<String, Integer> NUMEROS = new HashMap<>();
	private static final Map<String, double[][]> SEGMENTS = new HashMap<>();
	private static final Map<String, Long> GRILLES = new HashMap<>();
	/** Fenetres : planche, et numero de chaque carreau. */
	private static final Map<String, String> PLANCHES = new HashMap<>();
	private static final Map<String, int[]> INDEX = new HashMap<>();
	private static final Map<Integer, int[]> IMAGES = new ConcurrentHashMap<>();
	/** Par largeur : hauteur minimale, rangees de la tete. */
	private static final int[][] FENETRES = new int[FENETRE_MAX + 1][];
	/** Bandes de la corniche : bas, haut, saillie, en pixels sur 32. */
	private static double[][] bandes;
	private static final int[] MASQUES = new int[256];
	private static final int[][] SENS = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};

	static {
		try (InputStream flux = Toiles.class.getResourceAsStream("/ateliers1896/toiles.txt")) {
			if (flux == null) throw new IllegalStateException("toiles.txt manque");
			for (String l : new BufferedReader(new InputStreamReader(flux, StandardCharsets.UTF_8)).lines().toList()) {
				String[] m = l.split(" ");
				switch (m[0]) {
					case "t" -> {
						NUMEROS.put(m[1], TOUTES.size());
						TOUTES.add(new Toile(m[1], Integer.parseInt(m[2]), Integer.parseInt(m[3]), m[4].equals("c"), m[5].equals("1")));
					}
					case "s" -> SEGMENTS.put(m[1] + " " + m[2], nombres(m, 3));
					case "b" -> GRILLES.put(m[1] + " " + m[2], Long.parseUnsignedLong(m[3], 16));
					case "n" -> {
						PLANCHES.put(m[1], m[2]);
						INDEX.put(m[1], Arrays.stream(m[3].split(",")).mapToInt(Integer::parseInt).toArray());
					}
					case "p" -> bandes = nombres(m, 2);
					case "h" -> FENETRES[Integer.parseInt(m[2])] = new int[] {Integer.parseInt(m[3]), Integer.parseInt(m[4])};
					default -> throw new IllegalStateException(l);
				}
			}
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
		int n = 0;
		for (int q = 0; q < 256; q++) {
			boolean bon = true;
			for (int d = 0; d < 4; d++) bon &= (q >> 4 + d & 1) == 0 || (q >> d & 1) == 1 && (q >> (d + 1) % 4 & 1) == 1;
			MASQUES[q] = bon ? n++ : -1;
		}
	}

	private Toiles() {
	}

	private static double[][] nombres(String[] m, int de) {
		double[][] r = new double[m.length - de][];
		for (int i = 0; i < r.length; i++) {
			String[] n = m[i + de].split(",");
			r[i] = new double[n.length];
			for (int k = 0; k < n.length; k++) r[i][k] = Double.parseDouble(n[k]);
		}
		return r;
	}

	public static boolean est(Piece p) {
		return p.ordinal() >= Piece.SOL_HONGRIE.ordinal();
	}

	public static Toile toile(int m) {
		return TOUTES.get(m >> 16 & 0x1FFF);
	}

	public static int carreau(int m) {
		return m & 0xFFFF;
	}

	private static int code(String nom, int colonne, int rangee) {
		Integer n = NUMEROS.get(nom);
		if (n == null) throw new IllegalArgumentException("Toile inconnue : " + nom);
		return CODE | n << 16 | rangee * TOUTES.get(n).colonnes + colonne;
	}

	private static int carreau(String fenetre, int n) {
		return code(PLANCHES.get(fenetre), 0, 0) + INDEX.get(fenetre)[n];
	}

	/** Pixels de la toile entiere, 32 par bloc : alpha, rouge, vert, bleu. */
	public static int[] pixels(int m) {
		return IMAGES.computeIfAbsent(m >> 16 & 0x1FFF, n -> {
			try (InputStream flux = Toiles.class.getResourceAsStream("/assets/ateliers1896/toiles/" + TOUTES.get(n).nom + ".png")) {
				BufferedImage i = ImageIO.read(flux);
				return i.getRGB(0, 0, i.getWidth(), i.getHeight(), null, 0, i.getWidth());
			} catch (IOException e) {
				throw new UncheckedIOException(e);
			}
		});
	}

	/** Partie de la toile a cet endroit : 0 principale, 1 fond, 2 filet, 3 vitre. */
	public static int partie(int m, double u, double w) {
		Toile t = toile(m);
		int c = carreau(m), l = t.colonnes * 32, x = c % t.colonnes * 32 + Math.clamp((int) (u * 32), 0, 31), y = c / t.colonnes * 32 + Math.clamp((int) (w * 32), 0, 31), p = pixels(m)[y * l + x];
		return t.couleur ? 3 : p >> 8 & 15;
	}

	// ---------------------------------------------------------------- voisinage

	private static boolean meme(Monde m, Donnee d, int x, int y, int z) {
		Donnee b = m.lire(x, y, z);
		return b != null && b.piece() == d.piece() && (d.piece() == Piece.CADRE_PERLES ? b.tour() == d.tour() : d.piece() != Piece.FENETRE_GOTHIQUE || b.tour() % 2 == d.tour() % 2);
	}

	private static int suite(Monde m, Donnee d, int x, int y, int z, int dx, int dy, int dz) {
		int n = 0;
		while (n < LOIN && meme(m, d, x + dx * (n + 1), y + dy * (n + 1), z + dz * (n + 1))) n++;
		return n;
	}

	/**
	 * Taille de la fenetre autour de ce bloc : {largeur, blocs a gauche, hauteur, blocs dessous}. Garde dans le bloc :
	 * au moment de dessiner, le jeu ne montre que les voisins immediats.
	 */
	public static int[] mesurer(Monde m, Donnee d, int x, int y, int z) {
		int t = d.tour() % 2, dx = SENS[t][0], dz = SENS[t][1], g = suite(m, d, x, y, z, -dx, 0, -dz), j = suite(m, d, x, y, z, 0, -1, 0);
		return new int[] {Math.min(63, g + 1 + suite(m, d, x, y, z, dx, 0, dz)), Math.min(62, g), Math.min(63, j + 1 + suite(m, d, x, y, z, 0, 1, 0)), Math.min(62, j)};
	}

	static Site lire(Monde m, Donnee d, int x, int y, int z) {
		switch (d.piece()) {
			case SOL_HONGRIE -> {
				int q = 0;
				for (int s = 0; s < 4; s++) if (meme(m, d, x + SENS[s][0], y, z + SENS[s][1])) q |= 1 << s;
				for (int s = 0; s < 4; s++) {
					int[] a = SENS[s], b = SENS[(s + 1) % 4];
					if ((q >> s & 1) == 1 && (q >> (s + 1) % 4 & 1) == 1 && meme(m, d, x + a[0] + b[0], y, z + a[1] + b[1])) q |= 16 << s;
				}
				return new Site(d.piece(), new int[] {MASQUES[q], Math.floorMod(x, 3), Math.floorMod(z, 4)}, 0, false);
			}
			case FENETRE_GOTHIQUE -> {
				int t = d.tour() % 2, l = Math.max(1, d.large()), g = Math.min(d.i(), l - 1), h = Math.max(1, d.coupes()), j = Math.min(d.j(), h - 1);
				// une seule grande baie si la hauteur le permet, sinon plusieurs fenetres cote a cote
				int n = (l + FENETRE_MAX - 1) / FENETRE_MAX, w = 0;
				while ((l + n - 1) / n > 5 && FENETRES[(l + n - 1) / n][0] > h) n++;
				for (int k = 0; k < n; k++) {
					w = l / n + (k < l % n ? 1 : 0);
					if (g < w) break;
					g -= w;
				}
				int mini = FENETRES[w][0], tete = FENETRES[w][1], hh = h, jj = j;
				if (h < mini) {
					hh = mini;
					jj = mini - h + j;
				} else if (h > tete + 23) {
					hh = tete + 16 + Math.floorMod(h - tete - 16, 8);
					jj = h - j <= tete ? hh - (h - j) : j < 8 ? j : 8 + j % 8;
				}
				return new Site(d.piece(), new int[] {w, g, hh, jj}, t, false);
			}
			case CORNICHE_LEGERE -> {
				int c = 0, v = 0, o = 0;
				for (int s = 0; s < 4; s++) {
					if (m.plein(x + SENS[s][0], y, z + SENS[s][1])) c |= 1 << s;
					if (meme(m, d, x + SENS[s][0], y, z + SENS[s][1])) v |= 1 << s;
				}
				for (int s = 0; s < 4; s++) {
					int[] a = SENS[s], b = SENS[(s + 1) % 4];
					if ((c >> s & 1) == 0 && (c >> (s + 1) % 4 & 1) == 0 && m.plein(x + a[0] + b[0], y, z + a[1] + b[1]) && m.lire(x + a[0] + b[0], y, z + a[1] + b[1]) == null) o |= 1 << s;
				}
				if (c == 0 && o == 0) c = 1 << (3 + d.tour()) % 4;
				return new Site(d.piece(), new int[] {c, o, v}, 0, false);
			}
			case CADRE_PERLES -> {
				int dx = SENS[d.tour()][0], dz = SENS[d.tour()][1];
				return new Site(d.piece(), new int[] {meme(m, d, x - dx, y, z - dz) ? 1 : 0, meme(m, d, x + dx, y, z + dz) ? 1 : 0, meme(m, d, x, y + 1, z) ? 1 : 0, meme(m, d, x, y - 1, z) ? 1 : 0}, d.tour(), false);
			}
			default -> {
				int l = Math.clamp(d.large(), ARCHE_MIN, ARCHE_MAX);
				return new Site(d.piece(), new int[] {l, Math.clamp(d.i(), 0, l - 1), Math.clamp(d.j(), 0, rangs(l))}, d.tour(), d.miroir());
			}
		}
	}

	/** Rangees de l'arche au-dessus du jambage qui se repete. */
	public static int rangs(int l) {
		return (l * 16 + 2 + 31) / 32;
	}

	// ---------------------------------------------------------------- dessin

	/** Rectangle face au sud (ou au nord si dos). u, w : place dans le carreau, w vers le bas. */
	private static void face(Geo g, double x0, double y0, double x1, double y1, double z, boolean dos, int m, double u0, double w0, double u1, double w1) {
		g.quad(v(x0, y0, z), v(x1, y0, z), v(x1, y1, z), v(x0, y1, z), m, new double[][] {{u0, w1}, {u1, w1}, {u1, w0}, {u0, w0}}, v(0, 0, dos ? -1 : 1));
	}

	/** Tourne un point : la paroi nord passe a l'est, au sud, puis a l'ouest. */
	private static double[] t(int k, double x, double y, double z) {
		for (int i = 0; i < k; i++) {
			double c = x;
			x = 1 - z;
			z = c;
		}
		return v(x, y, z);
	}

	private static double[] n(int k, double x, double y, double z) {
		double[] a = t(k, x + 0.5, y, z + 0.5);
		return v(a[0] - 0.5, a[1], a[2] - 0.5);
	}

	/** Boite collee a la paroi nord du repere k, de x0 a x1 : devant, dessous, et les bouts demandes. */
	private static void latte(Geo g, int k, double x0, double x1, double y0, double y1, double p, int m, double w0, double w1, double u0, double u1, int plein, boolean ouest, boolean est) {
		if (x1 - x0 < 1e-6) return;
		double[][] bas = {{0.1, 0.75}, {0.9, 0.75}, {0.9, 0.80}, {0.1, 0.80}};
		g.quad(t(k, x0, y0, p), t(k, x1, y0, p), t(k, x1, y1, p), t(k, x0, y1, p), m, new double[][] {{u0, w1}, {u1, w1}, {u1, w0}, {u0, w0}}, n(k, 0, 0, 1));
		g.quad(t(k, x0, y0, 0), t(k, x1, y0, 0), t(k, x1, y0, p), t(k, x0, y0, p), plein | SOMBRE, bas, v(0, -1, 0));
		if (ouest) g.quad(t(k, x0, y0, 0), t(k, x0, y0, p), t(k, x0, y1, p), t(k, x0, y1, 0), plein, bas, n(k, -1, 0, 0));
		if (est) g.quad(t(k, x1, y0, 0), t(k, x1, y0, p), t(k, x1, y1, p), t(k, x1, y1, 0), plein, bas, n(k, 1, 0, 0));
	}

	/** Paroi (0 est, 1 sud, 2 ouest, 3 nord) vue du repere k ou elle est au nord. */
	private static int paroi(int k) {
		return (k + 3) % 4;
	}

	private static void corniche(Geo g, int[] a) {
		int m = code("corniche_denticules", 0, 0), de = code("corniche_de", 0, 0);
		double e = 10.5 / 32, lg = 0.5, y0 = 13 / 32.0, y1 = 24 / 32.0;
		for (int k = 0; k < 4; k++) {
			if ((a[0] >> paroi(k) & 1) == 0) continue;
			boolean ouest = (a[0] >> paroi(k + 3) & 1) == 1, est = (a[0] >> paroi(k + 1) & 1) == 1, bo = !ouest && (a[2] >> paroi(k + 3) & 1) == 0, be = !est && (a[2] >> paroi(k + 1) & 1) == 0;
			for (double[] b : bandes) {
				double p = b[2] / 32, x0 = ouest ? p : 0, x1 = est ? 1 - p : 1;
				latte(g, k, x0, x1, b[0] / 32, b[1] / 32, p, m, 1 - b[1] / 32, 1 - b[0] / 32, x0, x1, m, bo, be);
			}
			if (ouest) latte(g, k, e, lg, y0, y1, e, de, 0, 1, 0, 1, m, false, true);
			if (est) latte(g, k, 1 - lg, 1 - e, y0, y1, e, de, 0, 1, 0, 1, m, true, false);
		}
		// angle saillant : l'arete du mur touche ce bloc par un coin
		for (int s = 0; s < 4; s++) {
			if ((a[1] >> s & 1) == 0) continue;
			// coin entre les parois s et s + 1 ; dans le repere k il est au nord-ouest (ouest = k + 3, nord = k)
			int k = (s + 2) % 4;
			for (double[] b : bandes) {
				double p = b[2] / 32;
				coin(g, k, p, b[0] / 32, b[1] / 32, m, 1 - b[1] / 32, 1 - b[0] / 32, m, 0, p);
			}
			coin(g, k, e, y0, y1, de, 0, 1, m, 0, 1);
		}
	}

	private static void coin(Geo g, int k, double p, double y0, double y1, int m, double w0, double w1, int plein, double u0, double u1) {
		double[][] uv = {{u0, w1}, {u1, w1}, {u1, w0}, {u0, w0}};
		g.quad(t(k, 0, y0, p), t(k, p, y0, p), t(k, p, y1, p), t(k, 0, y1, p), m, uv, n(k, 0, 0, 1));
		g.quad(t(k, p, y0, 0), t(k, p, y0, p), t(k, p, y1, p), t(k, p, y1, 0), m, uv, n(k, 1, 0, 0));
		g.quad(t(k, 0, y0, 0), t(k, p, y0, 0), t(k, p, y0, p), t(k, 0, y0, p), plein | SOMBRE, new double[][] {{0.1, 0.75}, {0.9, 0.75}, {0.9, 0.80}, {0.1, 0.80}}, v(0, -1, 0));
	}

	/** L'ouverture est faite de blocs entiers ; la moulure deborde autour, sans occuper les blocs voisins. */
	private static void cadre(Geo g, int[] a) {
		int angle = code("cadre_perles", 0, 0), hb = code("cadre_perles", 1, 0), gd = code("cadre_perles", 2, 0);
		double e = 12 / 32.0, z = 3 / 32.0, f = 20 / 32.0, c = 0.002;
		boolean gauche = a[0] == 0, droite = a[1] == 0, haut = a[2] == 0, bas = a[3] == 0;
		if (haut) {
			face(g, 0, 1, 1, 1 + e, z, false, hb, 0, 0, 1, e);
			tranche(g, 0, 1, 1, 1, z, hb, v(0, -1, 0), 0.34);
			tranche(g, 0, 1 + e, 1, 1 + e, z, hb, v(0, 1, 0), 0.02);
		}
		if (bas) {
			face(g, 0, -e, 1, 0, z, false, hb, 0, f, 1, 1);
			tranche(g, 0, 0, 1, 0, z, hb, v(0, 1, 0), 0.34);
			tranche(g, 0, -e, 1, -e, z, hb, v(0, -1, 0), 0.02);
		}
		if (gauche) {
			face(g, -e, 0, 0, 1, z, false, gd, 0, 0, e, 1);
			tranche(g, 0, 0, 0, 1, z, hb, v(1, 0, 0), 0.34);
			tranche(g, -e, 0, -e, 1, z, hb, v(-1, 0, 0), 0.02);
		}
		if (droite) {
			face(g, 1, 0, 1 + e, 1, z, false, gd, f, 0, 1, 1);
			tranche(g, 1, 0, 1, 1, z, hb, v(-1, 0, 0), 0.34);
			tranche(g, 1 + e, 0, 1 + e, 1, z, hb, v(1, 0, 0), 0.02);
		}
		for (int s = 0; s < 4; s++) {
			boolean d = s % 2 == 1, h = s < 2;
			if (!(d ? droite : gauche) || !(h ? haut : bas)) continue;
			double x0 = d ? 1 : -e, y0 = h ? 1 : -e;
			face(g, x0, y0, x0 + e, y0 + e, z + c * 0, false, angle, d ? f : 0, h ? 0 : f, d ? 1 : e, h ? e : 1);
			tranche(g, d ? 1 + e : -e, y0, d ? 1 + e : -e, y0 + e, z, hb, v(d ? 1 : -1, 0, 0), 0.02);
			tranche(g, x0, h ? 1 + e : -e, x0 + e, h ? 1 + e : -e, z, hb, v(0, h ? 1 : -1, 0), 0.02);
		}
	}

	private static void tranche(Geo g, double x0, double y0, double x1, double y1, double z, int m, double[] n, double w) {
		g.quad(v(x0, y0, 0), v(x1, y1, 0), v(x1, y1, z), v(x0, y0, z), m | SOMBRE, new double[][] {{0.1, w}, {0.9, w}, {0.9, w + 0.02}, {0.1, w + 0.02}}, n);
	}

	private static void fenetre(Geo g, int[] a) {
		String nom = "fenetre_" + a[0] + "_" + a[2];
		int t = a[2] - 1 - a[3], m = carreau(nom, t * a[0] + a[1]), w = carreau(nom + "_verre", t * a[0] + a[1]);
		for (int s = 0; s < 2; s++) {
			boolean dos = s == 1;
			double k = dos ? -1 : 1;
			face(g, 0, 0, 1, 1, 0.5 + k * 0.125, dos, m, 0, 0, 1, 1);
			face(g, 0, 0, 1, 1, 0.5 + k * 0.094, dos, m | SOMBRE, 0, 0, 1, 1);
			face(g, 0, 0, 1, 1, 0.5 + k * 0.063, dos, m | SOMBRE, 0, 0, 1, 1);
			face(g, 0, 0, 1, 1, 0.5 + k * 0.012, dos, w, 0, 0, 1, 1);
		}
	}

	private static int carreauArche(int[] a) {
		return (rangs(a[0]) - a[2]) * a[0] + a[1];
	}

	/** Case d'une arche traversee par rien : a ne pas poser. */
	public static boolean vide(int l, int i, int j) {
		return GRILLES.getOrDefault("arche_" + l + " " + carreauArche(new int[] {l, i, j}), 0L) == 0;
	}

	/** Volume d'une case d'arche : rectangles {x0, y0, x1, y1}, sur toute l'epaisseur. */
	public static List<double[]> grille(int l, int i, int j) {
		long g = GRILLES.getOrDefault("arche_" + l + " " + carreauArche(new int[] {l, i, j}), 0L);
		List<double[]> r = new ArrayList<>();
		for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) {
			if ((g >> 63 - y * 8 - x & 1) == 0) continue;
			int e = x;
			while (e < 8 && (g >> 63 - y * 8 - e & 1) == 1) e++;
			r.add(new double[] {x / 8.0, (7 - y) / 8.0, e / 8.0, (8 - y) / 8.0});
			x = e;
		}
		return r;
	}

	private static void arche(Geo g, int[] a) {
		int c = carreauArche(a), m = code("arche_" + a[0], 0, 0) + c;
		face(g, 0, 0, 1, 1, 1, false, m, 0, 0, 1, 1);
		face(g, 0, 0, 1, 1, 0, true, m, 0, 0, 1, 1);
		if (a[2] == rangs(a[0])) g.sol(0, 0, 1, 1, 1, Atelier.P, true);
		double[][] l = SEGMENTS.get("arche_" + a[0] + " " + c);
		if (l == null) return;
		g.nuance = 0.84f;
		for (double[] s : l) g.quad(v(s[0] / 32, s[1] / 32, 0), v(s[2] / 32, s[3] / 32, 0), v(s[2] / 32, s[3] / 32, 1), v(s[0] / 32, s[1] / 32, 1), Atelier.P, v(-(s[3] - s[1]), s[2] - s[0], 0));
		g.nuance = 1;
	}

	static List<Geo.Face> faire(Piece piece, int[] a) {
		Geo g = new Geo();
		switch (piece) {
			case SOL_HONGRIE -> {
				for (int k = 0; k < 4; k++) g.quad(t(k, 0, 0, 0), t(k, 1, 0, 0), t(k, 1, 1, 0), t(k, 0, 1, 0), Atelier.P, n(k, 0, 0, -1));
				g.sol(0, 0, 1, 1, 0, Atelier.P, false);
				int c = a[0] * 12 + a[2] * 3 + a[1];
				g.quad(v(0, 1, 0), v(1, 1, 0), v(1, 1, 1), v(0, 1, 1), code("sol_hongrie", 0, 0) + c, new double[][] {{0, 0}, {1, 0}, {1, 1}, {0, 1}}, v(0, 1, 0));
			}
			case FENETRE_GOTHIQUE -> fenetre(g, a);
			case CORNICHE_LEGERE -> corniche(g, a);
			case CADRE_PERLES -> cadre(g, a);
			default -> arche(g, a);
		}
		return g.faces;
	}
}
