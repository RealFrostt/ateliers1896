package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.Catalogue;
import fr.ateliers1896.blocs.Lambris;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Geo;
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
