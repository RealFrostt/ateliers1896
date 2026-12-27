package fr.ateliers1896.forme;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static fr.ateliers1896.forme.Geo.v;

/** Pose les carreaux peints par outils/peintre.py : des rectangles plats (matiere, clarte), ou une petite image. Aucune dependance au jeu. */
public final class Peintre {
	/** Une matiere a partir de ce numero est une image : IMAGES.get(m - IMAGE). */
	public static final int IMAGE = 32;
	/** Clartes utilisees par le peintre, dans l'ordre des teintes des objets. */
	public static final float[] NIVEAUX = {0.30f, 0.40f, 0.52f, 0.68f, 0.84f, 1, 1.24f};
	public static final List<String> IMAGES = new ArrayList<>();
	/** 0 pleine, 1 decoupee, 2 translucide. */
	private static final List<Integer> MODES = new ArrayList<>();
	private static final Map<String, Integer> NUMEROS = new HashMap<>();
	private static final Map<String, double[][]> CARREAUX = new HashMap<>();
	private static final double[][] PLEIN = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};

	static {
		try (InputStream flux = Peintre.class.getResourceAsStream("/ateliers1896/peintures.txt")) {
			if (flux == null) throw new IllegalStateException("peintures.txt manque : lancer outils/generer.py avant de compiler");
			for (String l : new BufferedReader(new InputStreamReader(flux, StandardCharsets.UTF_8)).lines().toList()) {
				String[] m = l.split(" ");
				if (m[0].equals("i")) {
					NUMEROS.put(m[1], IMAGES.size());
					IMAGES.add(m[1]);
					MODES.add(Integer.parseInt(m[2]));
					continue;
				}
				double[][] r = new double[m.length - 2][6];
				for (int i = 0; i < r.length; i++) {
					String[] n = m[i + 2].split(",");
					for (int k = 0; k < 6; k++) r[i][k] = Integer.parseInt(n[k]);
				}
				CARREAUX.put(m[1], r);
			}
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
	}

	private Peintre() {
	}

	public static int mode(int matiere) {
		return MODES.get(matiere - IMAGE);
	}

	static int image(String nom) {
		Integer n = NUMEROS.get(nom);
		if (n == null) throw new IllegalArgumentException("Image inconnue : " + nom);
		return IMAGE + n;
	}

	static void poser(Geo g, String nom) {
		poser(g, nom, 0);
	}

	/** Le carreau entier sur la face avant, a la profondeur z. */
	static void poser(Geo g, String nom, double z) {
		double[][] l = CARREAUX.get(nom);
		if (l == null) throw new IllegalArgumentException("Carreau inconnu : " + nom);
		float avant = g.nuance;
		for (double[] r : l) {
			g.nuance = (float) (r[5] / 100);
			g.plan(r[0] / 32, r[1] / 32, r[2] / 32, r[3] / 32, z, (int) r[4]);
		}
		g.nuance = avant;
		if (NUMEROS.containsKey(nom)) image(g, nom, z);
	}

	static void image(Geo g, String nom, double z) {
		g.quad(v(0, 0, z), v(1, 0, z), v(1, 1, z), v(0, 1, z), image(nom), PLEIN, v(0, 0, 1));
	}
}
