package fr.ateliers1896.pieces;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Voisinage.Donnee;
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

/** Matieres et reglages d'une piece. Ne fait rien a chaque instant. */
public class PieceEntite extends BlockEntity implements RenderDataBlockEntity {
	/** Principale, fond, filet, vitre. */
	public static final int MATIERES = 4;
	private volatile BlockState[] matieres = {Blocks.OAK_PLANKS.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), Blocks.GLASS.defaultBlockState()};
	private volatile int cotes = 1, coupes, large, i, j;

	/** Photo immuable, lisible par les fils de rendu. */
	public record Rendu(Donnee donnee, BlockState[] matieres) {
		public BlockState matiere(int n) {
			return n < matieres.length ? matieres[n] : Blocks.BLACK_CONCRETE.defaultBlockState();
		}
	}

	public PieceEntite(BlockPos pos, BlockState etat) {
		super(Ateliers1896.PIECE_ENTITE, pos, etat);
	}

	public BlockState[] matieres() {
		return matieres.clone();
	}

	public Donnee donnee() {
		BlockState e = getBlockState();
		return e.getBlock() instanceof PieceBloc b ? new Donnee(b.piece, e.getValue(Voute.TOUR), e.getValue(Voute.MIROIR), cotes, coupes, large, i, j, Block.getId(matieres[0])) : null;
	}

	public void definir(BlockState[] m, int cotes, int coupes, int large, int i, int j) {
		matieres = m.clone();
		this.cotes = cotes;
		this.coupes = coupes;
		this.large = large;
		this.i = i;
		this.j = j;
		changer();
	}

	public void peindre(int n, BlockState m) {
		if (n < 0 || n >= MATIERES) return;
		BlockState[] c = matieres.clone();
		c[n] = m;
		matieres = c;
		changer();
	}

	public void regler(int cotes, int coupes) {
		this.cotes = cotes;
		this.coupes = coupes;
		changer();
	}

	/** Taille de l'ensemble dont fait partie ce bloc, voir Toiles.mesurer. */
	public void mesurer(int[] t) {
		if (large == t[0] && i == t[1] && coupes == t[2] && j == t[3]) return;
		large = t[0];
		i = t[1];
		coupes = t[2];
		j = t[3];
		changer();
	}

	/** Couleur suivante, pour les pieces qui en ont plusieurs. */
	public void varier(int n) {
		i = n;
		changer();
	}

	private void changer() {
		setChanged();
		if (level != null) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
	}

	@Override
	public Object getRenderData() {
		Donnee d = donnee();
		return d == null ? null : new Rendu(d, matieres);
	}

	@Override
	protected void saveAdditional(ValueOutput sortie) {
		super.saveAdditional(sortie);
		sortie.putInt("cotes", cotes);
		sortie.putInt("coupes", coupes);
		sortie.putInt("large", large);
		sortie.putInt("i", i);
		sortie.putInt("j", j);
		for (int n = 0; n < MATIERES; n++) sortie.store("matiere" + n, BlockState.CODEC, matieres[n]);
	}

	@Override
	protected void loadAdditional(ValueInput entree) {
		super.loadAdditional(entree);
		cotes = entree.getIntOr("cotes", 1) & 15;
		coupes = entree.getIntOr("coupes", 0) & 63;
		large = Math.clamp(entree.getIntOr("large", 0), 0, 63);
		i = Math.max(0, entree.getIntOr("i", 0));
		j = Math.max(0, entree.getIntOr("j", 0));
		BlockState[] m = new BlockState[MATIERES];
		for (int n = 0; n < MATIERES; n++) m[n] = entree.read("matiere" + n, BlockState.CODEC).orElse(matieres[n]);
		matieres = m;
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
