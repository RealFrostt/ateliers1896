package fr.ateliers1896.meubles;

import java.awt.image.BufferedImage;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.BitSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.GZIPInputStream;

import javax.imageio.ImageIO;

import com.google.gson.Gson;

/**
 * Les meubles compiles par outils/rendu/compiler_meubles.py. Aucune dependance au jeu.
 * Les images sont en nuances neutres : la couleur d'une matiere est donnee a l'affichage. Une couleur de plus ne coute aucune image.
 */
public final class Meubles {
	private static final int COTE = 1024;

	/** m : numero de matiere. p : quatre points en blocs, avant du meuble au nord. uv : dans la planche, de 0 a 1. */
	public record Face(int m, int planche, boolean double_, boolean ombre, boolean dos, boolean lueur, boolean vitre, float[] p, float[] uv) {
	}

	public static class Modele {
		public String nom;
		@com.google.gson.annotations.SerializedName("case")
		public int[] place;
		/** Etageres ouvertes : gauche, droite, planche, hauteur libre, avant, fond, en pixels. */
		public float[][] rayons;
	}

	/** Un objet range dans un meuble : taille en pixels, couleurs d'origine. */
	public static class Contenu {
		public String nom;
		public float[] taille;
		public String[] teintes;
	}

	/** Ce que l'on peut mettre dans un meuble. */
	public static class Assortiment {
		public String nom;
		public List<Contenu> objets;
	}

	public static class Desc {
		public String id, nom, sorte;
		public int onglet, mou, lumiere, vase, fleurs;
		/** pose : petit objet, qui descend sur un meuble bas. dessus : hauteur du plateau d'un meuble bas, en pixels, ou 0. */
		public int pose;
		public float dessus;
		/** joint : module d'un bloc de large, qui s'allonge avec le meme meuble pose a cote (modeles _seul, _gauche, _milieu, _droite). avance : un objet pose dessus vient devant le gradin, en pixels. ancien : nombre de cases dans une version precedente. */
		public int joint, ancien;
		/** quatre : l'equerre le centre sur un bloc, ou sur le coin de quatre blocs. */
		public int quatre;
		public float avance;
		/** garni : a des etageres ouvertes. empile : on peut poser un objet dessus. */
		public int garni, empile;
		/** cache : ne se propose plus dans l'inventaire. variantes : dessins au choix du hasard. niveau : pile de livres, en quarts de bloc. */
		public int cache, variantes, niveau;
		/** Encombrement en blocs : deux coins. */
		public float[] boite;
		/** Cases occupees, la premiere porte le meuble. */
		public int[][] cases;
		public Modele[] modeles;
		public String[] matieres, noms, hauts;
		/** Par matiere : ce qui rend ses ombres neutres, pour qu'une teinture garde sa couleur. */
		public float[][] corrections;
		public Map<String, double[][]> volumes;

		/** S'allonge en hauteur : pile posee au sol, ou luminaire pendu au bout de sa chaine. */
		public boolean pile() {
			return sorte.equals("pile") || sorte.equals("pend");
		}

		/** Se pose librement, a plusieurs dans le meme bloc. */
		public boolean petit() {
			return pose == 1 && cases.length == 1 && (joint == 0 || variantes > 0) && !pile() && !sorte.equals("mur");
		}

		/** L'etat garde sa place dans l'ensemble. */
		public boolean place() {
			return joint == 1 || pile();
		}

		/** Le morceau qui porte la lumiere : en haut d'une pile, en bas d'une chaine. */
		public String lampe() {
			return sorte.equals("pend") ? "droite" : "gauche";
		}

		/** Couleur des sommets pour une teinture. */
		public int teindre(int m, int c) {
			float[] k = corrections[m];
			return Math.min(255, (int) ((c >> 16 & 255) * k[0])) << 16 | Math.min(255, (int) ((c >> 8 & 255) * k[1])) << 8 | Math.min(255, (int) ((c & 255) * k[2]));
		}

		public int teinte(int m) {
			return Integer.parseInt(hauts[m], 16);
		}
	}

	public static class Fichier {
		public List<String> onglets;
		public int planches;
		public List<Desc> meubles;
		public List<Assortiment> contenus;
		/** Modeles entre lesquels passe l'equerre ; le premier est dans l'inventaire. */
		public List<List<String>> groupes;
	}

	public static final Fichier TOUS;
	private static final Map<String, Face[]> FACES = new HashMap<>();
	private static final Map<Integer, BitSet> PLEINS = new HashMap<>();

	static {
		try (InputStream a = Meubles.class.getResourceAsStream("/ateliers1896/meubles.json"); InputStream b = Meubles.class.getResourceAsStream("/ateliers1896/meubles.bin"); DataInputStream d = new DataInputStream(new BufferedInputStream(new GZIPInputStream(b)))) {
			TOUS = new Gson().fromJson(new InputStreamReader(a, StandardCharsets.UTF_8), Fichier.class);
			int n = d.readInt();
			for (int i = 0; i < n; i++) {
				byte[] nom = new byte[d.readUnsignedShort()];
				d.readFully(nom);
				Face[] f = new Face[d.readInt()];
				for (int k = 0; k < f.length; k++) {
					int m = d.readUnsignedByte(), planche = d.readUnsignedByte(), g = d.readUnsignedByte();
					float[] p = new float[12], uv = new float[8];
					for (int j = 0; j < 12; j++) p[j] = d.readFloat();
					for (int j = 0; j < 8; j++) uv[j] = d.readFloat();
					f[k] = new Face(m, planche, (g & 1) != 0, (g & 2) != 0, (g & 4) != 0, (g & 8) != 0, (g & 16) != 0, p, uv);
				}
				FACES.put(new String(nom, StandardCharsets.UTF_8), f);
			}
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
	}

	private Meubles() {
	}

	/** Les modeles d'un meme objet, ou null. */
	public static List<String> groupe(String id) {
		for (List<String> g : TOUS.groupes) if (g.contains(id)) return g;
		return null;
	}

	/** La pile de livres de cette hauteur, en quarts de bloc. */
	public static Desc pile(int niveau) {
		for (Desc d : TOUS.meubles) if (d.niveau == niveau) return d;
		throw new IllegalArgumentException("pile " + niveau);
	}

	public static Face[] faces(String modele) {
		return FACES.get(modele);
	}

	private static synchronized boolean plein(int planche, float u, float v) {
		BitSet b = PLEINS.computeIfAbsent(planche, k -> {
			try (InputStream f = Meubles.class.getResourceAsStream("/assets/ateliers1896/textures/block/meubles/planche_" + k + ".png")) {
				BufferedImage i = ImageIO.read(f);
				BitSet r = new BitSet(COTE * COTE);
				for (int y = 0; y < COTE; y++) for (int x = 0; x < COTE; x++) if (i.getRGB(x, y) >>> 24 > 127) r.set(y * COTE + x);
				return r;
			} catch (IOException e) {
				throw new UncheckedIOException(e);
			}
		});
		return b.get(Math.clamp((int) (v * COTE), 0, COTE - 1) * COTE + Math.clamp((int) (u * COTE), 0, COTE - 1));
	}

	/** Matiere touchee par un regard, dans le repere du modele : {distance, matiere}, ou null. Les couches d'une meme face sont a la meme distance : la derniere gagne. */
	public static double[] toucher(String modele, double[] o, double[] d) {
		double loin = Double.POSITIVE_INFINITY;
		int m = -1;
		for (Face f : faces(modele)) for (int t = 0; t < 2 && !f.vitre; t++) {
			int a = 0, b = t + 1, c = t + 2;
			float[] p = f.p;
			double ux = p[3 * b] - p[0], uy = p[3 * b + 1] - p[1], uz = p[3 * b + 2] - p[2], vx = p[3 * c] - p[0], vy = p[3 * c + 1] - p[1], vz = p[3 * c + 2] - p[2];
			double qx = d[1] * vz - d[2] * vy, qy = d[2] * vx - d[0] * vz, qz = d[0] * vy - d[1] * vx, det = ux * qx + uy * qy + uz * qz;
			if (Math.abs(det) < 1e-9 || det < 0 && !f.double_) continue;
			double sx = o[0] - p[0], sy = o[1] - p[1], sz = o[2] - p[2], i = (sx * qx + sy * qy + sz * qz) / det;
			if (i < 0 || i > 1) continue;
			double rx = sy * uz - sz * uy, ry = sz * ux - sx * uz, rz = sx * uy - sy * ux, j = (d[0] * rx + d[1] * ry + d[2] * rz) / det;
			if (j < 0 || i + j > 1) continue;
			double k = (vx * rx + vy * ry + vz * rz) / det;
			if (k < 0 || k > loin + 1e-6) continue;
			float u = (float) (f.uv[2 * a] * (1 - i - j) + f.uv[2 * b] * i + f.uv[2 * c] * j), v = (float) (f.uv[2 * a + 1] * (1 - i - j) + f.uv[2 * b + 1] * i + f.uv[2 * c + 1] * j);
			if (!plein(f.planche, u, v)) continue;
			loin = k;
			m = f.m;
		}
		return m < 0 ? null : new double[] {loin, m};
	}
}
