package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.ateliers1896.forme.Atelier;
import fr.ateliers1896.pieces.PieceBloc;
import fr.ateliers1896.pieces.PieceEntite;
import net.fabricmc.fabric.api.client.model.loading.v1.CustomUnbakedBlockStateModel;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/** Dessine une piece selon ses voisines, avec les textures des blocs choisis. */
public class PieceModele implements BlockStateModel {
	/** Affiche tant que les donnees ne sont pas arrivees, et au loin par Voxy. */
	private final BlockStateModel attente;

	public PieceModele(BlockStateModel attente) {
		this.attente = attente;
	}

	@Override
	public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
		if (vue.getBlockEntityRenderData(pos) instanceof PieceEntite.Rendu r) Rendu.emettre(q, PieceBloc.facettes(vue, pos), m -> matiere(vue, pos, r, m), Atelier.V, cache, pos);
		else attente.emitQuads(q, vue, pos, etat, hasard, cache);
	}

	/** Un mur incline emprunte la matiere du bloc du dessous, ou celle du mur ordinaire qui le touche. */
	private static BlockState matiere(BlockAndTintGetter vue, BlockPos pos, PieceEntite.Rendu r, int m) {
		if (m < Atelier.DESSOUS) return r.matiere(m);
		BlockPos p = m == Atelier.MUR_HAUT ? pos.above() : pos.below();
		if (vue.getBlockEntityRenderData(p) instanceof PieceEntite.Rendu q) return q.matiere(m < Atelier.MUR_HAUT ? m - Atelier.DESSOUS : 0);
		BlockState e = vue.getBlockState(p);
		return m >= Atelier.MUR_HAUT && e.isSolidRender() && !e.hasBlockEntity() ? e : r.matiere(0);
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

	@Override
	public TextureAtlasSprite particleSprite(BlockAndTintGetter vue, BlockPos pos, BlockState etat) {
		return vue.getBlockEntityRenderData(pos) instanceof PieceEntite.Rendu r ? Rendu.texture(r.matiere(0)) : particleIcon();
	}

	/** Dans l'etat de bloc : "fabric:type": "ateliers1896:piece", et le modele d'attente. */
	public record Brut(BlockStateModel.Unbaked attente) implements CustomUnbakedBlockStateModel {
		public static final MapCodec<Brut> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(BlockStateModel.Unbaked.CODEC.fieldOf("attente").forGetter(Brut::attente)).apply(i, Brut::new));

		@Override
		public MapCodec<? extends CustomUnbakedBlockStateModel> codec() {
			return CODEC;
		}

		@Override
		public void resolveDependencies(Resolver resolveur) {
			attente.resolveDependencies(resolveur);
		}

		@Override
		public BlockStateModel bake(ModelBaker four) {
			return new PieceModele(attente.bake(four));
		}
	}
}
