package fr.ateliers1896.client;

import java.util.HashMap;
import java.util.Map;

import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonObject;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Peintre;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.forme.Vitrine;
import net.fabricmc.fabric.api.client.model.loading.v1.UnbakedModelDeserializer;
import net.fabricmc.fabric.api.renderer.v1.Renderer;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.renderer.block.model.TextureSlots;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelDebugName;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.client.resources.model.QuadCollection;
import net.minecraft.client.resources.model.UnbakedGeometry;
import net.minecraft.client.resources.model.UnbakedModel;
import net.minecraft.resources.Identifier;

/** Modele d'objet : la vraie piece en petit, au lieu d'une image. Les textures viennent du modele parent. */
public record ObjetModele(Piece piece, boolean incline, int variante, Identifier parent) implements UnbakedModel, UnbakedGeometry {
	/** Textures : principale, fond, filet, vitre, plomb. */
	private static final String[] CASES = {"p", "d", "f", "v", "l"};
	/** Apres les matieres viennent leurs clartes : premiere case + matiere x nombre de clartes + clarte. */
	private static final int CLARTES = 6;

	public static final UnbakedModelDeserializer LECTEUR = new UnbakedModelDeserializer() {
		@Override
		public UnbakedModel deserialize(JsonObject json, JsonDeserializationContext contexte) {
			return new ObjetModele(Piece.valueOf(json.get("piece").getAsString()), json.get("incline").getAsBoolean(), json.get("variante").getAsInt(), Identifier.parse(json.get("parent").getAsString()));
		}
	};

	private static int niveau(float k) {
		int r = 0;
		for (int i = 1; i < Peintre.NIVEAUX.length; i++) if (Math.abs(Peintre.NIVEAUX[i] - k) < Math.abs(Peintre.NIVEAUX[r] - k)) r = i;
		return r;
	}

	@Override
	public UnbakedGeometry geometry() {
		return this;
	}

	@Override
	public QuadCollection bake(TextureSlots cases, ModelBaker four, ModelState etat, ModelDebugName nom) {
		QuadCollection.Builder sortie = new QuadCollection.Builder();
		QuadEmitter q = Renderer.get().mutableMesh().emitter();
		Map<Integer, TextureAtlasSprite> textures = new HashMap<>();
		for (Facette f : Vitrine.faces(piece, incline, variante)) {
			int m = f.m() >= Peintre.IMAGE ? f.m() : f.m() >= 16 ? 0 : f.m() % 8;
			TextureAtlasSprite t = textures.computeIfAbsent(m, k -> k >= Peintre.IMAGE ? four.sprites().get(new Material(TextureAtlas.LOCATION_BLOCKS, Rendu.chemin(k)), nom) : four.sprites().resolveSlot(cases, CASES[k], nom));
			for (int i = 0; i < 4; i++) {
				q.pos(i, f.p()[3 * i], f.p()[3 * i + 1], f.p()[3 * i + 2]);
				q.uv(i, f.uv()[2 * i], f.uv()[2 * i + 1]);
				q.color(i, -1);
			}
			q.spriteBake(t, MutableQuadView.BAKE_NORMALIZED);
			q.tintIndex(m >= Peintre.IMAGE ? 4 : m > 2 || f.nuance() == 1 ? m : CLARTES + m * Peintre.NIVEAUX.length + niveau(f.nuance()));
			sortie.addUnculledFace(q.toBakedQuad(t));
		}
		return sortie.build();
	}
}
