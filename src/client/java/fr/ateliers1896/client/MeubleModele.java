package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.meubles.Meuble;
import fr.ateliers1896.meubles.Meubles;
import net.fabricmc.fabric.api.client.model.loading.v1.CustomUnbakedBlockStateModel;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.fabricmc.fabric.api.util.TriState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/** Dessine un meuble. La couleur de chaque matiere est portee par les sommets : aucune image de plus pour un meuble teint. */
public class MeubleModele implements BlockStateModel {
	private final BlockStateModel attente;

	public MeubleModele(BlockStateModel attente) {
		this.attente = attente;
	}

	@Override
	public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
		if (!(etat.getBlock() instanceof Meuble b)) return;
		List<Meubles.Modele> l = b.modeles(etat);
		if (l.isEmpty()) return;
		Meubles.Desc d = b.desc;
		int[] teintes = new int[d.matieres.length], choix = etat.getValue(Meuble.TEINT) && vue.getBlockEntityRenderData(pos) instanceof int[] t ? t : new int[0], dos = new int[teintes.length];
		for (int i = 0; i < teintes.length; i++) teintes[i] = 0xFF000000 | (i < choix.length && choix[i] >= 0 ? d.teindre(i, choix[i]) : d.teinte(i));
		// l'envers d'une face, vu par une fente : la meme matiere, dans l'ombre
		for (int i = 0; i < dos.length; i++) dos[i] = 0xFF000000 | (int) ((teintes[i] >> 16 & 255) * 0.5f) << 16 | (int) ((teintes[i] >> 8 & 255) * 0.5f) << 8 | (int) ((teintes[i] & 255) * 0.5f);
		TextureAtlasSprite[] planches = new TextureAtlasSprite[Meubles.TOUS.planches];
		int tour = Meuble.tour(etat);
		float[] ecart = b.decalage(vue, pos);
		float cote = etat.getValue(Meuble.CENTRE) ? 0.5f : 0;
		float fond = cote * d.quatre;
		float[] p = new float[12];
		for (Meubles.Modele m : l) for (Meubles.Face f : Meubles.faces(m.nom)) {
			for (int i = 0; i < 4; i++) {
				float x = f.p()[3 * i] + m.place[0] - 0.5f - cote, z = f.p()[3 * i + 2] + m.place[2] - 0.5f + fond;
				for (int k = 0; k < tour; k++) {
					float n = -z;
					z = x;
					x = n;
				}
				p[3 * i] = x + 0.5f + ecart[0];
				p[3 * i + 1] = f.p()[3 * i + 1] + m.place[1] + ecart[1];
				p[3 * i + 2] = z + 0.5f + ecart[2];
			}
			if (planches[f.planche()] == null) planches[f.planche()] = Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, Ateliers1896.id("block/meubles/planche_" + f.planche())));
			for (int s = 0; s < (f.double_() ? 2 : 1); s++) {
				for (int i = 0; i < 4; i++) {
					int j = s == 0 ? i : 3 - i;
					q.pos(i, p[3 * j], p[3 * j + 1], p[3 * j + 2]);
					q.uv(i, f.uv()[2 * j], f.uv()[2 * j + 1]);
					q.color(i, f.dos() ? dos[f.m()] : teintes[f.m()]);
				}
				q.spriteBake(planches[f.planche()], MutableQuadView.BAKE_NORMALIZED);
				q.cullFace(null);
				q.diffuseShade(f.ombre() && !f.double_());
				q.ambientOcclusion(TriState.FALSE);
				q.renderLayer(ChunkSectionLayer.CUTOUT);
				q.emit();
			}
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

	/** Dans l'etat de bloc : "fabric:type": "ateliers1896:meuble". */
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
			return new MeubleModele(attente.bake(four));
		}
	}
}
