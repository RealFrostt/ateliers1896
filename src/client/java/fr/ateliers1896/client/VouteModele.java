package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Dessin;
import fr.ateliers1896.compas.Morceau;
import fr.ateliers1896.compas.Voute;
import net.fabricmc.fabric.api.client.model.loading.v1.CustomUnbakedBlockStateModel;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/** Dessine la voute sculptee avec les textures des blocs dont elle est faite. */
public class VouteModele implements BlockStateModel {
	private static final Direction[] COTES = {Direction.DOWN, Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.WEST, Direction.EAST};
	/** Affiche tant que les donnees ne sont pas arrivees, et au loin par Voxy. */
	private final BlockStateModel attente;

	public VouteModele(BlockStateModel attente) {
		this.attente = attente;
	}

	private static BlockStateModel modele(BlockState etat) {
		return Minecraft.getInstance().getBlockRenderer().getBlockModel(etat);
	}

	@Override
	public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
		if (!(vue.getBlockEntityRenderData(pos) instanceof Morceau m)) {
			attente.emitQuads(q, vue, pos, etat, hasard, cache);
			return;
		}
		if (m.dessin.courbe()) {
			Rendu.emettre(q, m.facettes(etat.getValue(Voute.TOUR), etat.getValue(Voute.MIROIR)), m::matiere, Dessin.VERRE, cache);
			return;
		}
		TextureAtlasSprite[] textures = new TextureAtlasSprite[7];
		int[] teintes = new int[7];
		for (int n = 0; n < 7; n++) {
			textures[n] = modele(m.matiere(n)).particleIcon();
			teintes[n] = Ateliers1896.TEINTES.getOrDefault(m.matiere(n).getBlock(), -1) | 0xFF000000;
		}
		for (Morceau.Face f : m.maillage(etat.getValue(Voute.TOUR), etat.getValue(Voute.MIROIR))) {
			Direction d = COTES[f.cote()];
			if (f.auBord() && cache.test(d)) continue;
			float x0 = f.x0() / 16, y0 = f.y0() / 16, z0 = f.z0() / 16, x1 = f.x1() / 16, y1 = f.y1() / 16, z1 = f.z1() / 16;
			switch (d) {
				case DOWN -> q.square(d, x0, z0, x1, z1, y0);
				case UP -> q.square(d, x0, 1 - z1, x1, 1 - z0, 1 - y1);
				case NORTH -> q.square(d, 1 - x1, y0, 1 - x0, y1, z0);
				case SOUTH -> q.square(d, x0, y0, x1, y1, 1 - z1);
				case WEST -> q.square(d, z0, y0, z1, y1, x0);
				case EAST -> q.square(d, 1 - z1, y0, 1 - z0, y1, 1 - x1);
			}
			int c = teintes[f.matiere()];
			if (f.matiere() == Dessin.VERRE) q.renderLayer(ChunkSectionLayer.TRANSLUCENT);
			if (f.matiere() == Dessin.FLAMME) {
				c = 0xFFFFD890;
				q.emissive(true).diffuseShade(false);
			}
			q.color(c, c, c, c).spriteBake(textures[f.matiere()], MutableQuadView.BAKE_LOCK_UV).emit();
		}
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
		return vue.getBlockEntityRenderData(pos) instanceof Morceau m ? modele(m.matiere(0)).particleIcon() : particleIcon();
	}

	/** Dans l'etat de bloc : "fabric:type": "ateliers1896:voute", et le modele d'attente. */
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
			return new VouteModele(attente.bake(four));
		}
	}
}
