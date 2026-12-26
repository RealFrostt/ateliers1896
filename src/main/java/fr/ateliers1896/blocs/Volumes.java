package fr.ateliers1896.blocs;

import java.util.HashMap;
import java.util.Map;

import net.minecraft.core.Direction;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Les collisions, lues dans la meme description que les modeles. */
public class Volumes {
	private final Map<String, double[][]> boites;
	private final Map<String, VoxelShape> cache = new HashMap<>();

	public Volumes(Map<String, double[][]> boites) {
		this.boites = boites;
	}

	/** quarts : nombre de quarts de tour dans le sens horaire, vu du dessus. */
	public synchronized VoxelShape lire(String nom, int quarts) {
		int q = Math.floorMod(quarts, 4);
		return cache.computeIfAbsent(nom + "/" + q, cle -> {
			double[][] liste = boites.get(nom);
			if (liste == null) throw new IllegalStateException("Volume inconnu : " + nom);
			VoxelShape forme = Shapes.empty();
			for (double[] b : liste) {
				double x0 = b[0], z0 = b[2], x1 = b[3], z1 = b[5];
				for (int i = 0; i < q; i++) {
					double nx0 = 16 - z1, nx1 = 16 - z0;
					z0 = x0;
					z1 = x1;
					x0 = nx0;
					x1 = nx1;
				}
				forme = Shapes.or(forme, Shapes.box(x0 / 16, b[1] / 16, z0 / 16, x1 / 16, b[4] / 16, z1 / 16));
			}
			return forme;
		});
	}

	/** Pour les blocs dont la face avant regarde le sud. */
	public static int versFace(Direction face) {
		return switch (face) {
			case WEST -> 1;
			case NORTH -> 2;
			case EAST -> 3;
			default -> 0;
		};
	}

	/** Pour les bras dessines vers le nord. */
	public static int versNord(Direction cote) {
		return switch (cote) {
			case EAST -> 1;
			case SOUTH -> 2;
			case WEST -> 3;
			default -> 0;
		};
	}
}
