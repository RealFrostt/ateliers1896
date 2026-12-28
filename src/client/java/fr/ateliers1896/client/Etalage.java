package fr.ateliers1896.client;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Predicate;

import fr.ateliers1896.Ateliers1896;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.fabricmc.fabric.api.renderer.v1.model.SpriteFinder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BlockModelPart;
import net.minecraft.client.renderer.block.model.BlockStateModel;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.Identifier;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Etale une grande texture sur plusieurs blocs, selon leur place dans le monde. Remplace Continuity pour les blocs du mod :
 * une seule grande image par matiere (block/grand/nom) au lieu de 64 petites, chacune avec sa marge.
 */
final class Etalage {
	private record Grande(TextureAtlasSprite image, int n) {
	}

	private static final Grande AUCUNE = new Grande(null, 0);
	private static final Map<TextureAtlasSprite, Grande> GRANDES = new ConcurrentHashMap<>();
	private static volatile TextureAtlas planche;
	private static volatile TextureAtlasSprite temoin;

	private Etalage() {
	}

	private static TextureAtlasSprite image(Identifier nom) {
		return Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, nom));
	}

	/** Une fois par bloc : le chercheur d'images, ou null si la planche n'est pas prete. */
	private static SpriteFinder chercheur() {
		TextureAtlasSprite t = image(Ateliers1896.id("block/peint/reserve_0"));
		if (t != temoin) synchronized (GRANDES) {
			// la planche du jeu a ete refaite
			GRANDES.clear();
			planche = (TextureAtlas) Minecraft.getInstance().getTextureManager().getTexture(TextureAtlas.LOCATION_BLOCKS);
			temoin = t;
		}
		return planche.spriteFinder();
	}

	private static Grande grande(TextureAtlasSprite s) {
		return GRANDES.computeIfAbsent(s, k -> {
			Identifier n = k.contents().name();
			if (!n.getNamespace().equals(Ateliers1896.ID) || !n.getPath().startsWith("block/") || n.getPath().indexOf('/', 6) > 0) return AUCUNE;
			Identifier g = Ateliers1896.id("block/grand/" + n.getPath().substring(6));
			TextureAtlasSprite i = image(g);
			return i.contents().name().equals(g) ? new Grande(i, i.contents().width() / k.contents().width()) : AUCUNE;
		});
	}

	private static boolean placer(MutableQuadView q, SpriteFinder chercheur, BlockPos pos) {
		TextureAtlasSprite s = chercheur.find(q);
		Grande g = grande(s);
		if (g.n < 2) return true;
		float du = s.getU1() - s.getU0(), dv = s.getV1() - s.getV0();
		float[] u = new float[4], v = new float[4];
		for (int i = 0; i < 4; i++) {
			u[i] = Math.clamp((q.u(i) - s.getU0()) / du, 0, 1);
			v[i] = Math.clamp((q.v(i) - s.getV0()) / dv, 0, 1);
		}
		int x = rang(q, u, v, true, pos, g.n), y = rang(q, v, u, false, pos, g.n);
		float gu = (g.image.getU1() - g.image.getU0()) / g.n, gv = (g.image.getV1() - g.image.getV0()) / g.n;
		for (int i = 0; i < 4; i++) q.uv(i, g.image.getU0() + (x + u[i]) * gu, g.image.getV0() + (y + v[i]) * gv);
		return true;
	}

	/** Morceau de la grande image pour ce bloc, dans le sens ou l'image court sur la face. */
	private static int rang(MutableQuadView q, float[] a, float[] b, boolean largeur, BlockPos pos, int n) {
		for (int i = 0; i < 4; i++) {
			int j = (i + 1) % 4;
			float d = a[j] - a[i];
			if (Math.abs(d) < 1e-3 || Math.abs(b[j] - b[i]) > 1e-3) continue;
			float x = q.x(j) - q.x(i), y = q.y(j) - q.y(i), z = q.z(j) - q.z(i), ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
			int e = largeur && Math.max(ax, az) > 1e-3 ? ax >= az ? 0 : 2 : ay >= ax && ay >= az ? 1 : ax >= az ? 0 : 2;
			int s = (e == 0 ? x : e == 1 ? y : z) * d > 0 ? 1 : -1;
			return Math.floorMod(s * (e == 0 ? pos.getX() : e == 1 ? pos.getY() : pos.getZ()), n);
		}
		return 0;
	}

	/** Entoure le modele d'un bloc du mod. */
	record Modele(BlockStateModel dedans) implements BlockStateModel {
		@Override
		public void emitQuads(QuadEmitter q, BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard, Predicate<Direction> cache) {
			SpriteFinder c = chercheur();
			q.pushTransform(f -> placer(f, c, pos));
			dedans.emitQuads(q, vue, pos, etat, hasard, cache);
			q.popTransform();
		}

		@Override
		public Object createGeometryKey(BlockAndTintGetter vue, BlockPos pos, BlockState etat, RandomSource hasard) {
			return null;
		}

		@Override
		public void collectParts(RandomSource hasard, List<BlockModelPart> parts) {
			dedans.collectParts(hasard, parts);
		}

		@Override
		public TextureAtlasSprite particleIcon() {
			return dedans.particleIcon();
		}

		@Override
		public TextureAtlasSprite particleSprite(BlockAndTintGetter vue, BlockPos pos, BlockState etat) {
			return dedans.particleSprite(vue, pos, etat);
		}
	}
}
