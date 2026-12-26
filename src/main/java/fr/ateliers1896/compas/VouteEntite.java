package fr.ateliers1896.compas;

import fr.ateliers1896.Ateliers1896;
import net.fabricmc.fabric.api.blockview.v2.RenderDataBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Ce que le bloc de voute doit retenir. Ne fait rien a chaque instant : aucun cout en jeu. */
public class VouteEntite extends BlockEntity implements RenderDataBlockEntity {
	private volatile Morceau morceau;
	private long ouvrage;

	public VouteEntite(BlockPos pos, BlockState etat) {
		super(Ateliers1896.VOUTE_ENTITE, pos, etat);
	}

	public void definir(Morceau m, long numero) {
		morceau = m;
		ouvrage = numero;
		setChanged();
		if (level != null) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
	}

	public Morceau morceau() {
		return morceau;
	}

	/** Commun a tous les blocs poses par le meme clic. */
	public long ouvrage() {
		return ouvrage;
	}

	@Override
	public Object getRenderData() {
		return morceau;
	}

	@Override
	protected void saveAdditional(ValueOutput sortie) {
		super.saveAdditional(sortie);
		sortie.putLong("ouvrage", ouvrage);
		Morceau m = morceau;
		if (m == null) return;
		sortie.putString("forme", m.dessin.forme.id);
		sortie.putInt("lx", m.dessin.lx);
		sortie.putInt("lz", m.dessin.lz);
		sortie.putInt("ly", m.dessin.rangs);
		sortie.putInt("variante", m.dessin.variante);
		sortie.putInt("hauteur", m.dessin.hauteur);
		sortie.putInt("i", m.i);
		sortie.putInt("k", m.k);
		sortie.putInt("j", m.j);
		for (int n = 0; n < 5; n++) sortie.store("matiere" + n, BlockState.CODEC, m.matiere(n));
	}

	@Override
	protected void loadAdditional(ValueInput entree) {
		super.loadAdditional(entree);
		ouvrage = entree.getLongOr("ouvrage", 0);
		int lx = entree.getIntOr("lx", 0), lz = entree.getIntOr("lz", 0);
		if (lx > 0 && lz > 0 && lx <= Compas.TAILLE_MAX && lz <= Compas.TAILLE_MAX) {
			BlockState[] m = new BlockState[5];
			for (int n = 0; n < 5; n++) m[n] = entree.read("matiere" + n, BlockState.CODEC).orElse(Blocks.STONE.defaultBlockState());
			int hauteur = Math.clamp(entree.getIntOr("hauteur", 100), 10, 200);
			morceau = new Morceau(new Dessin(Dessin.Forme.lire(entree.getStringOr("forme", "")), lx, Math.clamp(entree.getIntOr("ly", 0), 0, 64), lz, hauteur, entree.getIntOr("variante", 0)), Math.clamp(entree.getIntOr("i", 0), 0, lx - 1), Math.clamp(entree.getIntOr("k", 0), 0, lz - 1), entree.getIntOr("j", 0), m);
		}
		// redessine le morceau de monde quand les donnees arrivent apres le bloc
		if (level != null && level.isClientSide()) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 0);
	}

	@Override
	public ClientboundBlockEntityDataPacket getUpdatePacket() {
		return ClientboundBlockEntityDataPacket.create(this);
	}

	@Override
	public CompoundTag getUpdateTag(HolderLookup.Provider registres) {
		return saveCustomOnly(registres);
	}
}
