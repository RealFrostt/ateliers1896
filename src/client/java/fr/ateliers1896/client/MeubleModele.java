package fr.ateliers1896.client;

import java.util.List;
import java.util.function.Predicate;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.ateliers1896.meubles.CompositionEntite;
import fr.ateliers1896.meubles.Meuble;
import fr.ateliers1896.meubles.MeubleEntite;
import fr.ateliers1896.meubles.Meubles;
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
		MeubleEntite.Donnees n = etat.getValue(Meuble.TEINT) && vue.getBlockEntityRenderData(pos) instanceof MeubleEntite.Donnees t ? t : new MeubleEntite.Donnees(new int[0], 0, List.of());
		int[] teintes = new int[d.matieres.length];
		for (int i = 0; i < teintes.length; i++) teintes[i] = i < n.teintes().length && n.teintes()[i] >= 0 ? d.teindre(i, n.teintes()[i]) : d.teinte(i);
		int tour = Meuble.tour(etat);
		float[] ecart = b.decalage(vue, pos);
		float cote = etat.getValue(Meuble.CENTRE) ? 0.5f : 0, fond = cote * d.quatre;
		Traceur r = new Traceur(q);
		if (!d.pile() && !d.sorte.equals("mur") && d.boite[1] < 0.05f && !d.sorte.equals("objet") && !vue.getBlockState(pos.below()).isAir()) {
			String nom = l.getFirst().nom;
			int ouvert = d.joint == 0 ? 0 : nom.contains("_milieu") ? 3 : nom.contains("_gauche") ? 1 : nom.contains("_droite") ? 2 : 0;
			r.ombre((ouvert & 1) == 1 ? -0.5f - cote : d.boite[0] - 0.5f - cote, d.boite[2] - 0.5f + fond, (ouvert & 2) == 2 ? 0.5f - cote : d.boite[3] - 0.5f - cote, d.boite[5] - 0.5f + fond, ouvert, pos.getX() * 3 + pos.getZ() * 5, tour, 0.5f + ecart[0], ecart[1], 0.5f + ecart[2]);
		}
		if (Traceur.luit(d)) {
			Direction derriere = etat.getValue(Meuble.FACE).getOpposite();
			if (d.sorte.equals("objet") && !vue.getBlockState(pos.below()).isAir()) r.lueur(-cote, fond, 0.5f, tour, 0.5f + ecart[0], ecart[1], 0.5f + ecart[2]);
			else if (d.sorte.equals("mur") && !vue.getBlockState(pos.relative(derriere)).isAir()) r.lueurMur(-cote, d.boite[4] - 0.2f, 0.62f, tour, 0.5f, 0, 0.5f);
		}
		r.fond = 0.8f;
		for (Meubles.Modele m : l) {
			r.tracer(m.nom, teintes, 0, m.place[0] - 0.5f - cote, m.place[1], m.place[2] - 0.5f + fond, tour, 0.5f + ecart[0], ecart[1], 0.5f + ecart[2]);
			if (n.garni() == 0 || n.garni() > Meubles.TOUS.contenus.size() || m.rayons == null) continue;
			Meubles.Assortiment s = Meubles.TOUS.contenus.get(n.garni() - 1);
			RandomSource h = RandomSource.create(net.minecraft.util.Mth.getSeed(pos) * 31 + m.nom.hashCode());
			for (float[] e : m.rayons) garnir(r, s, e, h, m, cote, fond, tour);
		}
		for (CompositionEntite.Objet o : n.objets()) {
			int[] t = new int[o.desc().matieres.length];
			for (int i = 0; i < t.length; i++) t[i] = o.desc().teinte(i);
			for (Meubles.Modele m : o.modeles()) r.objet(m.nom, t, (float) (o.tour() * Math.PI / 8), o.x() - 0.5f - cote, o.y(), o.z() - 0.5f + fond, tour, 0.5f, 0, 0.5f);
		}
	}

	/** Remplit une etagere de gauche a droite, avec quelques vides. Toujours pareil pour un meme bloc. */
	private static void garnir(Traceur r, Meubles.Assortiment s, float[] e, RandomSource h, Meubles.Modele m, float cote, float fond, int tour) {
		float x = e[0] + 0.4f + h.nextFloat(), prof = e[5] - e[4] - 2.6f;
		String avant = "";
		for (int essai = 0; essai < 40 && x < e[1] - 2; essai++) {
			Meubles.Contenu c = s.objets.get(h.nextInt(s.objets.size()));
			float w = c.taille[0], p = c.taille[2];
			boolean livres = c.nom.startsWith("ga_livres") || c.nom.startsWith("ga_linge");
			if (x + w > e[1] - 0.2f || c.taille[1] > e[3] - 0.4f || p > prof + 0.6f || c.nom.equals(avant) && !livres) continue;
			avant = c.nom;
			int[] t = new int[c.teintes.length];
			for (int i = 0; i < t.length; i++) t[i] = Integer.parseInt(c.teintes[i], 16);
			float jeu = Math.max(0, prof - p), z = e[4] + 2.6f + p / 2 + (livres ? Math.min(jeu, 0.6f + h.nextFloat() * 0.6f) : jeu * (0.15f + 0.5f * h.nextFloat()));
			r.objet(c.nom, t, livres ? 0 : (h.nextFloat() - 0.5f) * 0.5f, m.place[0] - 0.5f - cote + (x + w / 2) / 16, m.place[1] + e[2] / 16, m.place[2] - 0.5f + fond + z / 16, tour, 0.5f, 0, 0.5f);
			x += w + (livres ? h.nextFloat() < 0.75f ? 0.05f : 1.5f + 2 * h.nextFloat() : 0.5f + 1.6f * h.nextFloat());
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
