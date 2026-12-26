package fr.ateliers1896;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

import com.google.gson.Gson;

/** Le fichier genere par outils/generer.py. */
public class Catalogue {
	public List<String> groupes;
	public List<Fiche> blocs;
	public Map<String, Map<String, double[][]>> formes;

	public static class Fiche {
		public String id;
		public String forme;
		public String materiau;
		public String suite;
		public String groupe;
		public String son;
		public float durete;
		/** Couleur posee par le jeu sur un dessin gris ; absente si la texture est deja en couleur. */
		public Integer teinte;
	}

	static Catalogue charger() {
		try (InputStream flux = Catalogue.class.getResourceAsStream("/ateliers1896/catalogue.json")) {
			if (flux == null) throw new IllegalStateException("catalogue.json manque : lancer outils/generer.py avant de compiler");
			return new Gson().fromJson(new InputStreamReader(flux, StandardCharsets.UTF_8), Catalogue.class);
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
	}
}
