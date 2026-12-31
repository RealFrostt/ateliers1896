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
	public List<String> onglets;
	public List<Objet> objets;
	public Map<String, Map<String, double[][]>> formes;

	/** Matieres des anciens panneaux de bois et de marbre, pour les repeindre a l'equerre : "brun_cire_lambris" -> quatre blocs. */
	public Map<String, String[]> panneaux;
	static Map<String, String[]> anciens = Map.of();
	/** Materiau vers le meme dans les seize couleurs, dans l'ordre des teintures. */
	public Map<String, String[]> gammes;
	/** Couleur moyenne des blocs pleins. */
	public Map<String, Integer> moyennes;
	static Map<String, Integer> couleurs = Map.of();

	/** Les quatre matieres d'un ancien panneau ("brun_cire_lambris"), ou null. */
	public static String[] panneau(String id) {
		return anciens.get(id);
	}

	/** Une piece dans une matiere : un objet de l'inventaire. */
	public static class Objet {
		public String id;
		public String piece;
		public boolean incline;
		public int variante;
		public String[] matieres;
		public String onglet;
	}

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
			Catalogue c = new Gson().fromJson(new InputStreamReader(flux, StandardCharsets.UTF_8), Catalogue.class);
			anciens = c.panneaux;
			couleurs = c.moyennes;
			fr.ateliers1896.meubles.Teinture.gammes = c.gammes;
			return c;
		} catch (IOException e) {
			throw new UncheckedIOException(e);
		}
	}
}
