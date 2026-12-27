package fr.ateliers1896.client;

import java.util.List;
import java.util.function.IntFunction;
import java.util.function.Predicate;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.forme.Facette;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;

/** Envoie des faces libres au jeu, avec les textures et teintes des blocs choisis. */
final class Rendu {
	private static final Direction[] COTES = {Direction.DOWN, Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.WEST, Direction.EAST};
	private static final int MAX = 18;

	private Rendu() {
	}

	static TextureAtlasSprite texture(BlockState etat) {
		return Minecraft.getInstance().getBlockRenderer().getBlockModel(etat).particleIcon();
	}

	/** vitre : numero de la matiere translucide. */
	static void emettre(QuadEmitter q, List<Facette> faces, IntFunction<BlockState> matieres, int vitre, Predicate<Direction> cache) {
		TextureAtlasSprite[] textures = new TextureAtlasSprite[MAX];
		int[] teintes = new int[MAX];
		for (Facette f : faces) {
			if (f.bord() >= 0 && cache.test(COTES[f.bord()])) continue;
			int m = f.m();
			if (textures[m] == null) {
				BlockState e = matieres.apply(m);
				textures[m] = texture(e);
				teintes[m] = Ateliers1896.TEINTES.getOrDefault(e.getBlock(), -1);
			}
			float[] p = f.p(), uv = f.uv();
			int t = teintes[m], c = 0xFF000000 | Math.min(255, (int) ((t >> 16 & 255) * f.nuance())) << 16 | Math.min(255, (int) ((t >> 8 & 255) * f.nuance())) << 8 | Math.min(255, (int) ((t & 255) * f.nuance()));
			for (int i = 0; i < 4; i++) {
				q.pos(i, p[3 * i], p[3 * i + 1], p[3 * i + 2]);
				q.uv(i, uv[2 * i], uv[2 * i + 1]);
				q.normal(i, f.nx(), f.ny(), f.nz());
				q.color(i, c);
			}
			q.spriteBake(textures[m], MutableQuadView.BAKE_NORMALIZED);
			if (f.bord() >= 0) q.cullFace(null);
			if (m == vitre || m == vitre + 8) q.renderLayer(ChunkSectionLayer.TRANSLUCENT);
			q.emit();
		}
	}
}
