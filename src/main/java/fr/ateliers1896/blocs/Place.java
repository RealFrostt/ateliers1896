package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;

/** Place d'une colonne dans son bloc : au centre, engagee dans un mur, ou quart d'une grosse colonne de deux blocs. */
public enum Place implements StringRepresentable {
	CENTRE("centre", "", 0), NORD("nord", "_mur", 0), EST("est", "_mur", 1), SUD("sud", "_mur", 2), OUEST("ouest", "_mur", 3),
	NO("no", "_gros", 0), NE("ne", "_gros", 1), SE("se", "_gros", 2), SO("so", "_gros", 3),
	/** Dans un angle de la piece : un mur au nord ou au sud, un autre a l'ouest ou a l'est. */
	COIN_NO("coin_no", "_coin", 0), COIN_NE("coin_ne", "_coin", 1), COIN_SE("coin_se", "_coin", 2), COIN_SO("coin_so", "_coin", 3);

	private static final Place[] MURS = {NORD, EST, SUD, OUEST};
	private static final Place[] QUARTS = {NO, NE, SE, SO}, COINS = {COIN_NO, COIN_NE, COIN_SE, COIN_SO};
	private final String nom;
	final String volume;
	final int quart;

	Place(String nom, String volume, int quart) {
		this.nom = nom;
		this.volume = volume;
		this.quart = quart;
	}

	static Place contre(Direction mur) {
		return MURS[Volumes.versNord(mur)];
	}

	static Place coin(boolean ouest, boolean nord) {
		return COINS[quart(ouest, nord).quart];
	}

	private boolean angle() {
		return volume.equals("_coin");
	}

	boolean grosse() {
		return volume.equals("_gros");
	}

	/** Un quart est a l'ouest et (ou) au nord du centre. */
	static Place quart(boolean ouest, boolean nord) {
		return nord ? (ouest ? NO : NE) : (ouest ? SO : SE);
	}

	boolean ouest() {
		return this == NO || this == SO;
	}

	boolean nord() {
		return this == NO || this == NE;
	}

	Place tourner(Rotation tour) {
		int t = switch (tour) {
			case NONE -> 0;
			case CLOCKWISE_90 -> 1;
			case CLOCKWISE_180 -> 2;
			case COUNTERCLOCKWISE_90 -> 3;
		};
		return this == CENTRE ? this : (grosse() ? QUARTS : angle() ? COINS : MURS)[(quart + t) % 4];
	}

	Place refleter(Mirror miroir) {
		if (miroir == Mirror.NONE || this == CENTRE) return this;
		boolean x = miroir == Mirror.FRONT_BACK;
		if (angle()) return COINS[QUARTS[quart].refleter(miroir).quart];
		if (grosse()) return quart(ouest() != x, nord() == x);
		if (x) return this == EST ? OUEST : this == OUEST ? EST : this;
		return this == NORD ? SUD : this == SUD ? NORD : this;
	}

	@Override
	public String getSerializedName() {
		return nom;
	}
}
