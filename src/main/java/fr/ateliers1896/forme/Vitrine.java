package fr.ateliers1896.forme;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import fr.ateliers1896.forme.Voisinage.Donnee;

/** L'aspect d'une piece dans l'inventaire : la vraie piece, reduite pour tenir dans un bloc. Aucune dependance au jeu. */
public final class Vitrine implements Voisinage.Monde {
	private final Map<List<Integer>, Donnee> blocs = new HashMap<>();

	private Vitrine() {
	}

	private int variante;

	private void poser(int x, int y, int z, Piece p, int cotes, int large, int i, int j) {
		blocs.put(List.of(x, y, z), new Donnee(p, 0, false, cotes, 0, large, p.genre == Piece.Genre.ARC || p.genre == Piece.Genre.KIT ? i : variante, j));
	}

	@Override
	public Donnee lire(int x, int y, int z) {
		return blocs.get(List.of(x, y, z));
	}

	@Override
	public int marche(int x, int y, int z) {
		return -1;
	}

	@Override
	public boolean plein(int x, int y, int z) {
		Donnee d = lire(x, y, z);
		return d != null && d.piece().genre.plein();
	}

	public static List<Facette> faces(Piece p, boolean incline, int variante) {
		Vitrine v = new Vitrine();
		v.variante = variante;
		switch (p.genre) {
			case MUR -> {
				int h = p == Piece.COLONNE_MURALE || p == Piece.COLONNE_MURALE_CARREE ? 3 : p == Piece.NICHE ? 2 : 1;
				for (int y = 0; y < h; y++) v.poser(0, y, 0, p, incline ? 5 : p.cotes(), incline ? 1 : 0, 0, 0);
			}
			case KIT -> {
				for (int i = 0; i < p.large; i++) for (int j = 0; j < p.haut; j++) v.poser(i, j, 0, p, 1, 0, i, j);
			}
			case ARC -> {
				for (int i = 0; i < 4; i++) for (int j = 0; j < p.rangs(4); j++) v.poser(i, j, 0, p, 1, 4, i, j);
			}
			case RAMPE -> {
				for (int x = 0; x < 3; x++) v.poser(x, 0, 0, p, 1, 0, 0, 0);
			}
			default -> {
				boolean dessous = p.id.startsWith("plafond_");
				int l = p == Piece.MEDAILLON || dessous ? 3 : p == Piece.CLAUSTRA || p == Piece.EPIS || p == Piece.CRETE || p == Piece.FRISE_CERCLES ? 2 : 1, h = p == Piece.COLONNE || p == Piece.COLONNE_CARREE ? 3 : p == Piece.RIDEAU_RETENU || p == Piece.VITRAIL_LANCETTE ? 2 : p == Piece.CLAUSTRA ? 2 : 1;
				for (int x = 0; x < l; x++) for (int y = 0; y < h; y++) for (int z = 0; z < (p == Piece.MEDAILLON || dessous ? 3 : 1); z++) v.poser(x, y, z, p, 1, 0, 0, 0);
			}
		}
		List<Facette> r = new ArrayList<>();
		float[] lo = {9, 9, 9}, hi = {-9, -9, -9};
		for (List<Integer> c : v.blocs.keySet()) for (Facette f : Voisinage.lire(v, c.get(0), c.get(1), c.get(2)).facettes()) {
			if (f.bord() == 1 && v.plein(c.get(0), c.get(1) + 1, c.get(2)) || f.bord() == 0 && v.plein(c.get(0), c.get(1) - 1, c.get(2))) continue;
			float[] q = f.p().clone();
			for (int i = 0; i < 12; i++) {
				q[i] += c.get(i % 3);
				// un plafond se montre a l'envers, sinon on ne verrait que son dos
				if (p.id.startsWith("plafond_") && i % 3 > 0) q[i] = 1 - q[i];
				lo[i % 3] = Math.min(lo[i % 3], q[i]);
				hi[i % 3] = Math.max(hi[i % 3], q[i]);
			}
			boolean e = p.id.startsWith("plafond_");
			r.add(new Facette(q, f.uv(), f.nx(), e ? -f.ny() : f.ny(), e ? -f.nz() : f.nz(), f.m(), f.nuance(), -1));
		}
		float k = 1 / Math.max(1, Math.max(hi[0] - lo[0], Math.max(hi[1] - lo[1], hi[2] - lo[2])));
		for (Facette f : r) for (int i = 0; i < 12; i++) f.p()[i] = 0.5f + (f.p()[i] - (lo[i % 3] + hi[i % 3]) / 2) * k;
		return r;
	}
}
