package fr.ateliers1896.meubles;

import java.util.List;

import fr.ateliers1896.Ateliers1896;
import net.fabricmc.fabric.api.blockview.v2.RenderDataBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Les couleurs d'un meuble teint. N'existe que s'il est teint, et ne fait rien a chaque instant. */
public class MeubleEntite extends BlockEntity implements RenderDataBlockEntity {
	/** Par matiere ; -1 : couleur d'origine. */
	private volatile int[] teintes = {};
	/** Ce qui remplit les etageres : 0, vide, ou un assortiment. */
	private volatile int garni;

	/** Ce que les joueurs ont range a la main, dans le repere du meuble (avant au nord). */
	private volatile List<CompositionEntite.Objet> objets = List.of();

	public record Donnees(int[] teintes, int garni, List<CompositionEntite.Objet> objets) {
	}

	public MeubleEntite(BlockPos pos, BlockState etat) {
		super(Ateliers1896.MEUBLE_ENTITE, pos, etat);
	}

	public int teinte(int m) {
		int[] t = teintes;
		return m < t.length ? t[m] : -1;
	}

	public int[] teintes() {
		return teintes.clone();
	}

	public int garni() {
		return garni;
	}

	public List<CompositionEntite.Objet> objets() {
		return objets;
	}

	public void noter(int[] t, int g, List<CompositionEntite.Objet> l) {
		teintes = t.clone();
		garni = g;
		objets = List.copyOf(l);
		setChanged();
		if (level != null) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
	}

	@Override
	public Object getRenderData() {
		return new Donnees(teintes, garni, objets);
	}

	@Override
	protected void saveAdditional(ValueOutput sortie) {
		super.saveAdditional(sortie);
		sortie.putIntArray("teintes", teintes);
		if (garni > 0) sortie.putInt("garni", garni);
		if (!objets.isEmpty()) sortie.putString("objets", CompositionEntite.ecrire(objets));
	}

	@Override
	protected void loadAdditional(ValueInput entree) {
		super.loadAdditional(entree);
		teintes = entree.getIntArray("teintes").orElse(new int[0]);
		garni = entree.getIntOr("garni", 0);
		objets = CompositionEntite.lire(entree.getStringOr("objets", ""));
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
