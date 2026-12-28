package fr.ateliers1896.client;

import java.util.List;
import java.util.function.IntFunction;
import java.util.function.Predicate;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Peintre;
import fr.ateliers1896.forme.Toiles;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.state.BlockState;

/** Envoie des faces libres au jeu, avec les textures et teintes des blocs choisis. */
final class Rendu {
	private static final Direction[] COTES = {Direction.DOWN, Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.WEST, Direction.EAST};
	private static final int MAX = 18;
	/** Clarte que le jeu donne a une face selon son orientation : bas, haut, nord, sud, ouest, est. */
	private static final float[] ORIENTATION = {0.5f, 1, 0.8f, 0.8f, 0.6f, 0.6f};

	private Rendu() {
	}

	static TextureAtlasSprite texture(BlockState etat) {
		return Minecraft.getInstance().getBlockRenderer().getBlockModel(etat).particleIcon();
	}

	private static float orientation(Facette f) {
		float x = Math.abs(f.nx()), y = Math.abs(f.ny()), z = Math.abs(f.nz());
		return y >= x && y >= z ? ORIENTATION[f.ny() > 0 ? 1 : 0] : z >= x ? ORIENTATION[2] : ORIENTATION[4];
	}

	static Identifier chemin(int m) {
		return Ateliers1896.id("block/peint/" + Peintre.IMAGES.get(m - Peintre.IMAGE));
	}

	/**
	 * Premier sommet a envoyer. Le jeu donne ses ombres d'angle dans un ordre fixe, coin par coin, sans regarder ou sont les sommets :
	 * une face droite doit donc commencer au meme coin que celles des blocs ordinaires, sinon l'ombre du mur part dans le mauvais sens.
	 */
	static int depart(Facette f) {
		float x = f.nx(), y = f.ny(), z = f.nz(), a = Math.abs(x), b = Math.abs(y), c = Math.abs(z);
		if (Math.max(a, Math.max(b, c)) < 0.999f * (a + b + c)) return 0;
		int r = 0;
		float mieux = Float.NEGATIVE_INFINITY;
		for (int i = 0; i < 4; i++) {
			float px = f.p()[3 * i], py = f.p()[3 * i + 1], pz = f.p()[3 * i + 2], v;
			if (b > 0.5f) v = y > 0 ? -px - pz : -px + pz;
			else if (c > 0.5f) v = z > 0 ? py - px : py + px;
			else v = x > 0 ? py + pz : py - pz;
			if (v > mieux + 1e-4f) {
				mieux = v;
				r = i;
			}
		}
		return r;
	}

	/** Une image peinte : livres, verre, tissu, tapis. */
	private static void image(QuadEmitter q, Facette f, int m) {
		TextureAtlasSprite t = Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, chemin(m)));
		int d = depart(f);
		for (int i = 0; i < 4; i++) {
			int s = i + d & 3;
			q.pos(i, f.p()[3 * s], f.p()[3 * s + 1], f.p()[3 * s + 2]);
			q.uv(i, f.uv()[2 * s], f.uv()[2 * s + 1]);
			q.normal(i, f.nx(), f.ny(), f.nz());
			q.color(i, -1);
		}
		q.spriteBake(t, MutableQuadView.BAKE_NORMALIZED);
		if (f.bord() >= 0) q.cullFace(null);
		int mode = Peintre.mode(m);
		if (mode > 0) q.renderLayer(mode == 2 ? ChunkSectionLayer.TRANSLUCENT : ChunkSectionLayer.CUTOUT);
		q.emit();
	}

	/** vitre : numero de la matiere translucide. */
	static void emettre(QuadEmitter q, List<Facette> faces, IntFunction<BlockState> matieres, int vitre, Predicate<Direction> cache) {
		emettre(q, faces, matieres, vitre, cache, BlockPos.ZERO);
	}

	static void emettre(QuadEmitter q, List<Facette> faces, IntFunction<BlockState> matieres, int vitre, Predicate<Direction> cache, BlockPos pos) {
		TextureAtlasSprite[] textures = new TextureAtlasSprite[MAX];
		int[] teintes = new int[MAX];
		for (Facette f : faces) {
			if (f.bord() >= 0 && cache.test(COTES[f.bord()])) continue;
			int m = f.m();
			if (m >= Toiles.CODE) {
				Composeur.emettre(q, f, matieres, pos);
				continue;
			}
			if (m >= Peintre.IMAGE) {
				image(q, f, m);
				continue;
			}
			if (textures[m] == null) {
				BlockState e = matieres.apply(m);
				textures[m] = texture(e);
				teintes[m] = Ateliers1896.TEINTES.getOrDefault(e.getBlock(), -1);
			}
			float[] p = f.p(), uv = f.uv();
			float k = f.nuance();
			boolean arete = k > 1;
			// une couleur ne peut pas eclaircir : pour une arete claire, on retire plutot l'ombre d'orientation du jeu
			if (arete) k *= orientation(f);
			int t = teintes[m], c = 0xFF000000 | Math.min(255, (int) ((t >> 16 & 255) * k)) << 16 | Math.min(255, (int) ((t >> 8 & 255) * k)) << 8 | Math.min(255, (int) ((t & 255) * k));
			int d = depart(f);
			for (int i = 0; i < 4; i++) {
				int s = i + d & 3;
				q.pos(i, p[3 * s], p[3 * s + 1], p[3 * s + 2]);
				q.uv(i, uv[2 * s], uv[2 * s + 1]);
				q.normal(i, f.nx(), f.ny(), f.nz());
				q.color(i, c);
			}
			q.spriteBake(textures[m], MutableQuadView.BAKE_NORMALIZED);
			if (arete) q.diffuseShade(false);
			if (f.bord() >= 0) q.cullFace(null);
			if (m == vitre || m == vitre + 8) q.renderLayer(ChunkSectionLayer.TRANSLUCENT);
			q.emit();
		}
	}
}
