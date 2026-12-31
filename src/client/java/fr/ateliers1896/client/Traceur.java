package fr.ateliers1896.client;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.meubles.Meubles;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.fabricmc.fabric.api.util.TriState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;

/** Envoie les faces des modeles compiles. */
final class Traceur {
	private final QuadEmitter q;
	private final TextureAtlasSprite[] planches = new TextureAtlasSprite[Meubles.TOUS.planches];
	private final float[] p = new float[12];
	/** La lampe de banquier garde son aspect : elle eclaire sous son abat-jour, sans lueur de plus. */
	static boolean luit(Meubles.Desc d) {
		return d.lumiere > 0 && !d.id.equals("lampe_banquier") && !d.id.equals("poele");
	}

	/** Clarte des petits objets : 1 sur une table, moins au fond d'un meuble. */
	float fond = 1;

	Traceur(QuadEmitter q) {
		this.q = q;
	}

	/**
	 * angle : rotation libre du modele autour de son propre centre, pour un petit objet ; le modele est alors amene a l'origine.
	 * x, y, z : place, avant les quarts de tour. cx, cy, cz : place finale, apres eux.
	 */
	void tracer(String modele, int[] couleurs, float angle, float x, float y, float z, int quarts, float cx, float cy, float cz) {
		tracer(modele, couleurs, angle, false, x, y, z, quarts, cx, cy, cz);
	}

	void objet(String modele, int[] couleurs, float angle, float x, float y, float z, int quarts, float cx, float cy, float cz) {
		tracer(modele, couleurs, angle, true, x, y, z, quarts, cx, cy, cz);
	}

	private void normale() {
		float ax = p[6] - p[0], ay = p[7] - p[1], az = p[8] - p[2], bx = p[9] - p[3], by = p[10] - p[4], bz = p[11] - p[5], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = (float) Math.sqrt(x * x + y * y + z * z);
		if (l > 1e-9f) for (int i = 0; i < 4; i++) q.normal(i, x / l, y / l, z / l);
	}

	/**
	 * Ombre douce posee au sol, sous un meuble : une face transparente de plus.
	 * x0..z1 : emprise, avant les quarts de tour, comme dans tracer. ouvert : 1 si le meuble continue en x0, 2 en x1. rang : deux ombres qui se croisent ne sont pas a la meme hauteur.
	 */
	void ombre(float x0, float z0, float x1, float z1, int ouvert, int rang, int quarts, float cx, float cy, float cz) {
		float m = 0.16f;
		if ((ouvert & 1) == 0) x0 -= m;
		if ((ouvert & 2) == 0) x1 += m;
		z0 -= m;
		z1 += m;
		ombre(new float[] {x0, z1, x1, z1, x1, z0, x0, z0}, ouvert == 0 ? 0 : ouvert == 3 ? 2 : 1, ouvert == 1, 0.6f, quarts, cx, cy + 0.004f + 0.0006f * (rang & 7), cz);
	}

	/** Petite ombre ronde sous un objet, tournee avec lui. l, p : demi-largeurs. */
	void ombre(float l, float p, float angle, float x, float z, int rang, int quarts, float cx, float cy, float cz) {
		float c = (float) Math.cos(angle), s = (float) Math.sin(angle);
		float[] a = {-l, p, l, p, l, -p, -l, -p};
		for (int i = 0; i < 4; i++) {
			float u = a[2 * i], v = a[2 * i + 1];
			a[2 * i] = u * c - v * s + x;
			a[2 * i + 1] = u * s + v * c + z;
		}
		ombre(a, 3, false, 0.5f, quarts, cx, cy + 0.003f + 0.0006f * (rang & 7), cz);
	}

	/** Couleur d'une flamme, et force de sa lueur sur ce qui l'entoure. */
	private static final int LUEUR = 0x40FFB45A;

	/** Tache de lumiere chaude sous une lampe. x, z : place dans le bloc, centre a l'origine. */
	void lueur(float x, float z, float rayon, int quarts, float cx, float cy, float cz) {
		eclat(new float[] {x - rayon, 0, z + rayon, x + rayon, 0, z + rayon, x + rayon, 0, z - rayon, x - rayon, 0, z - rayon}, quarts, cx, cy + 0.009f, cz);
	}

	/** La meme, sur le mur derriere une applique. y : hauteur de la flamme. */
	void lueurMur(float x, float y, float rayon, int quarts, float cx, float cy, float cz) {
		float z = 0.496f;
		eclat(new float[] {x + rayon, y - rayon, z, x - rayon, y - rayon, z, x - rayon, y + rayon, z, x + rayon, y + rayon, z}, quarts, cx, cy, cz);
	}

	private void eclat(float[] a, int quarts, float cx, float cy, float cz) {
		for (int i = 0; i < 4; i++) {
			float u = a[3 * i], v = a[3 * i + 2];
			for (int k = 0; k < quarts; k++) {
				float w = -v;
				v = u;
				u = w;
			}
			q.pos(i, u + cx, a[3 * i + 1] + cy, v + cz);
			q.uv(i, i == 1 || i == 2 ? 1 : 0, i < 2 ? 1 : 0);
			q.color(i, LUEUR);
		}
		q.spriteBake(Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, Ateliers1896.id("block/meubles/ombre_4"))), MutableQuadView.BAKE_NORMALIZED);
		q.cullFace(null);
		q.emissive(true);
		q.diffuseShade(false);
		q.ambientOcclusion(TriState.FALSE);
		q.renderLayer(ChunkSectionLayer.TRANSLUCENT);
		q.emit();
	}

	private void ombre(float[] a, int image, boolean miroir, float force, int quarts, float cx, float cy, float cz) {
		for (int i = 0; i < 4; i++) {
			float u = a[2 * i], v = a[2 * i + 1], h = i == 1 || i == 2 ? 1 : 0;
			for (int k = 0; k < quarts; k++) {
				float w = -v;
				v = u;
				u = w;
			}
			q.pos(i, u + cx, cy, v + cz);
			q.uv(i, miroir ? 1 - h : h, i < 2 ? 1 : 0);
			q.color(i, (int) (255 * force) << 24);
		}
		q.spriteBake(Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, Ateliers1896.id("block/meubles/ombre_" + image))), MutableQuadView.BAKE_NORMALIZED);
		q.cullFace(null);
		q.diffuseShade(false);
		q.ambientOcclusion(TriState.FALSE);
		q.renderLayer(ChunkSectionLayer.TRANSLUCENT);
		q.emit();
	}

	/** Clarte d'un petit objet : l'ombre d'orientation du jeu, adoucie. Du papier ou une plume ne tient pas les memes ombres qu'un mur. */
	private float clarte() {
		float ax = p[6] - p[0], ay = p[7] - p[1], az = p[8] - p[2], bx = p[9] - p[3], by = p[10] - p[4], bz = p[11] - p[5], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = x * x + y * y + z * z;
		if (l < 1e-18f) return 1;
		return 0.4f + 0.6f * (x * x * 0.6f + y * y * (y > 0 ? 1 : 0.5f) + z * z * 0.8f) / l;
	}

	private void tracer(String modele, int[] couleurs, float angle, boolean centre, float x, float y, float z, int quarts, float cx, float cy, float cz) {
		Meubles.Face[] faces = Meubles.faces(modele);
		if (faces == null) return;
		float c = (float) Math.cos(angle), s = (float) Math.sin(angle), o = centre ? 0.5f : 0;
		for (Meubles.Face f : faces) {
			for (int i = 0; i < 4; i++) {
				float a = f.p()[3 * i] - o, b = f.p()[3 * i + 2] - o, u = a * c - b * s + x, v = a * s + b * c + z;
				for (int k = 0; k < quarts; k++) {
					float n = -v;
					v = u;
					u = n;
				}
				p[3 * i] = u + cx;
				p[3 * i + 1] = f.p()[3 * i + 1] + y + cy;
				p[3 * i + 2] = v + cz;
			}
			if (planches[f.planche()] == null) planches[f.planche()] = Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, Ateliers1896.id("block/meubles/planche_" + f.planche())));
			int t = couleurs[f.m()];
			// l'envers d'une face, vu par une fente : la meme matiere, dans l'ombre
			if (f.dos()) t = t >> 1 & 0x7F7F7F;
			if (centre && !f.lueur()) {
				float k = fond * (f.ombre() && !f.double_() ? clarte() : 1);
				t = (int) ((t >> 16 & 255) * k) << 16 | (int) ((t >> 8 & 255) * k) << 8 | (int) ((t & 255) * k);
			}
			for (int d = 0; d < (f.double_() ? 2 : 1); d++) {
				for (int i = 0; i < 4; i++) {
					int j = d == 0 ? i : 3 - i;
					q.pos(i, p[3 * j], p[3 * j + 1], p[3 * j + 2]);
					q.uv(i, f.uv()[2 * j], f.uv()[2 * j + 1]);
					q.color(i, 0xFF000000 | t);
				}
				q.spriteBake(planches[f.planche()], MutableQuadView.BAKE_NORMALIZED);
				q.cullFace(null);
				// la meme lumiere que les murs : ombre d'orientation, ombre des angles ; une flamme ou un abat-jour allume brille
				boolean ombre = f.ombre() && !f.double_() && !f.lueur();
				if (ombre && !centre) normale();
				q.diffuseShade(ombre && !centre);
				q.ambientOcclusion(ombre && !centre ? TriState.TRUE : TriState.FALSE);
				if (f.lueur()) q.emissive(true);
				q.renderLayer(f.vitre() ? ChunkSectionLayer.TRANSLUCENT : ChunkSectionLayer.CUTOUT);
				q.emit();
			}
		}
	}
}
