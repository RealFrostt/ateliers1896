package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.ateliers1896.meubles.Composition;
import fr.ateliers1896.meubles.CompositionEntite;
import fr.ateliers1896.meubles.Meuble;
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

/** Dessine les petits objets d'un bloc. */
public class CompositionModele implements BlockStateModel {
	private final BlockStateModel attente;

	public CompositionModele(BlockStateModel attente) {
		this.attente = attente;
	}

	@Override
	public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
		if (!(vue.getBlockEntityRenderData(pos) instanceof List<?> l)) return;
		Traceur r = new Traceur(q);
		float appui = Meuble.appui(vue, pos);
		for (Object x : l) if (x instanceof CompositionEntite.Objet o) {
			int[] t = new int[o.desc().matieres.length];
			for (int i = 0; i < t.length; i++) t[i] = o.desc().teinte(i);
			// un papier, une loupe : trop plats pour une ombre
			if (o.y() < 0.001f && o.desc().boite[4] > 0.08f) {
				float[] b = o.desc().boite;
				r.ombre((b[3] - b[0]) / 2 + 0.05f, (b[5] - b[2]) / 2 + 0.05f, (float) (o.tour() * Math.PI / 8), o.x() - 0.5f, o.z() - 0.5f, l.indexOf(o), Composition.quarts(etat), 0.5f, appui, 0.5f);
			}
			if (o.y() < 0.001f && Traceur.luit(o.desc())) r.lueur(o.x() - 0.5f, o.z() - 0.5f, Math.min(0.5f, 0.12f + Math.min(Math.min(o.x(), 1 - o.x()), Math.min(o.z(), 1 - o.z()))), Composition.quarts(etat), 0.5f, appui, 0.5f);
			for (var m : o.modeles()) r.objet(m.nom, t, (float) (o.tour() * Math.PI / 8), o.x() - 0.5f, o.y(), o.z() - 0.5f, Composition.quarts(etat), 0.5f, appui, 0.5f);
		}
	}

	@Override
	public Object createGeometryKey(BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard) {
		return null;
	}

	@Override
	public void collectParts(RandomSource hasard, List<BlockModelPart> parts) {
	}

	@Override
	public TextureAtlasSprite particleIcon() {
		return attente.particleIcon();
	}

	/** Dans l'etat de bloc : "fabric:type": "ateliers1896:composition". */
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
			return new CompositionModele(attente.bake(four));
		}
	}
}
