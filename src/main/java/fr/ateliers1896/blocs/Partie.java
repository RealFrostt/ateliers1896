package fr.ateliers1896.blocs;

import net.minecraft.util.StringRepresentable;

/** Place dans une pile verticale. */
public enum Partie implements StringRepresentable {
	SEUL("seul"), BAS("bas"), MILIEU("milieu"), HAUT("haut");

	private final String nom;

	Partie(String nom) {
		this.nom = nom;
	}

	public static Partie selon(boolean dessous, boolean dessus) {
		return dessous ? (dessus ? MILIEU : HAUT) : (dessus ? BAS : SEUL);
	}

	@Override
	public String getSerializedName() {
		return nom;
	}
}
