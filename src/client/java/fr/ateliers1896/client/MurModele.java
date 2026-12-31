package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.Catalogue;
import fr.ateliers1896.blocs.Colonne;
import fr.ateliers1896.blocs.Lambris;
import fr.ateliers1896.blocs.Partie;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Geo;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Toiles;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Boiserie et panneau encadre en bloc plein : six faces plates, dessinees comme les panneaux de mur a poser. */
record MurModele(BlockStateModel attente, List<Facette> faces, BlockState[] matieres) implements BlockStateModel {
	/** Le modele a plat de cet etat, ou null si le bloc n'est pas un panneau. */
	static BlockStateModel de(BlockStateModel attente, BlockState e) {
		Block b = e.getBlock();
		if (b instanceof Colonne) return colonne(attente, e);
		String[] noms = Catalogue.panneau(BuiltInRegistries.BLOCK.getKey(b).getPath());
		if (noms == null) return null;
		BlockState[] m = new BlockState[4];
		for (int i = 0; i < 4; i++) m[i] = BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(noms[i])).defaultBlockState();
		// l'angle du bloc est dans la matiere principale ; un panneau encadre garde son filet
		Geo g = new Geo(2);
		g.quad(new double[] {0, 0, 0}, new double[] {1, 0, 0}, new double[] {1, 0, 1}, new double[] {0, 0, 1}, 0, new double[] {0, -1, 0});
		g.quad(new double[] {0, 1, 1}, new double[] {1, 1, 1}, new double[] {1, 1, 0}, new double[] {0, 1, 0}, 0, new double[] {0, 1, 0});
		for (Direction d : Direction.Plane.HORIZONTAL) {
			// vu de dehors : la gauche est dans le sens des aiguilles d'une montre
			Direction gauche = d.getClockWise(), droite = gauche.getOpposite();
			int n = e.getBlock() instanceof Lambris ? Toiles.boiserie("lambris", switch (e.getValue(Lambris.PARTIE)) {
				case SEUL -> 0;
				case BAS -> 1;
				case HAUT -> 2;
				case MILIEU -> 3;
			}) : Toiles.boiserie("encadre", lien(e, gauche) + 2 * lien(e, droite) + 4 * lien(e, Direction.UP) + 8 * lien(e, Direction.DOWN));
			double x = 0.5 + 0.5 * d.getStepX(), z = 0.5 + 0.5 * d.getStepZ(), ax = 0.5 * gauche.getStepX(), az = 0.5 * gauche.getStepZ();
			g.quad(new double[] {x + ax, 0, z + az}, new double[] {x - ax, 0, z - az}, new double[] {x - ax, 1, z - az}, new double[] {x + ax, 1, z + az}, n, new double[][] {{0, 1}, {1, 1}, {1, 0}, {0, 0}}, new double[] {d.getStepX(), 0, d.getStepZ()});
		}
		return new MurModele(attente, Facette.poser(g.faces, 0, false), m);
	}

	/** Bloc-colonne en bois : la geometrie et le dessin des colonnes a chapiteau, sans marches d'escalier. Les pierres gardent leur modele. */
	private static BlockStateModel colonne(BlockStateModel attente, BlockState e) {
		String id = BuiltInRegistries.BLOCK.getKey(e.getBlock()).getPath();
		String bois = null;
		for (String n : new String[] {"brun_cire", "noyer_dore", "menuiserie_bleue"}) if (id.equals(n + "_colonne")) bois = n;
		if (bois == null) return null;
		BlockState[] m = new BlockState[4];
		for (int i = 0; i < 4; i++) m[i] = BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(bois + (i == 0 ? "_montant" : "_champ"))).defaultBlockState();
		String place = e.getValue(Colonne.PLACE).getSerializedName();
		int mode = 0, tour = 0;
		switch (place) {
			case "nord", "est", "sud", "ouest" -> {
				mode = 1;
				tour = java.util.List.of("nord", "est", "sud", "ouest").indexOf(place);
			}
			case "coin_no", "coin_ne", "coin_se", "coin_so" -> {
				mode = 2;
				tour = java.util.List.of("coin_no", "coin_ne", "coin_se", "coin_so").indexOf(place);
			}
			case "no" -> mode = 7;
			case "ne" -> mode = 6;
			case "se" -> mode = 4;
			case "so" -> mode = 5;
			default -> {
			}
		}
		Partie p = e.getValue(Colonne.PARTIE);
		return new MurModele(attente, Facette.poser(Lot2.colonne(p == Partie.BAS || p == Partie.SEUL, p == Partie.HAUT, mode), tour, false), m);
	}

	private static int lien(BlockState e, Direction d) {
		return e.getValue(PipeBlock.PROPERTY_BY_DIRECTION.get(d)) ? 1 : 0;
	}

	@Override
	public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
		Rendu.emettre(q, faces, i -> matieres[i], 3, cache, pos);
	}

	@Override
	public Object createGeometryKey(BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard) {
		return null;
	}

	@Override
	public void collectParts(RandomSource hasard, List<BlockModelPart> parts) {
		attente.collectParts(hasard, parts);
	}

	@Override
	public TextureAtlasSprite particleIcon() {
		return attente.particleIcon();
	}
}
