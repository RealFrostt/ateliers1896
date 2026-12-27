package fr.ateliers1896.pieces;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Voisinage.Donnee;
import net.fabricmc.fabric.api.blockview.v2.RenderDataBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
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
	/** Null : celles de la finition ecrite dans l'etat du bloc. */
	private volatile BlockState[] matieres;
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
		return actuelles().clone();
	}

	private BlockState[] actuelles() {
		BlockState[] m = matieres;
		return m != null ? m : getBlockState().getBlock() instanceof PieceBloc b ? PieceObjet.finition(b.piece, getBlockState().getValue(PieceBloc.FINITION)) : PieceObjet.SECOURS;
	}

	/** Pose a la main, ou par un outil qui donne l'objet. */
	void poser(PieceObjet o, Level monde, BlockPos pos) {
		if (o.piece.genre == fr.ateliers1896.forme.Piece.Genre.MUR) cotes = o.piece.cotes();
		if (o.piece.variantes() > 1 && !Lot2.mesure(o.piece)) i = o.variante;
		changer();
	}

	/** Rideau : 4 tire, 0 ouvert. */
	void tirer(int f) {
		cotes = cotes & 3 | f;
		changer();
	}

	/** Quart d'une grosse colonne, 1 a 4 ; 0 : colonne simple. */
	void grossir(int n) {
		if (large == n) return;
		large = n;
		changer();
	}

	/** Longueur du prolongement d'un panneau plat. */
	void prolonger(int n) {
		i = n;
		changer();
	}

	boolean sansMesure() {
		return large == 0 && i == 0;
	}

	@Override
	public void setLevel(Level monde) {
		super.setLevel(monde);
		if (monde instanceof ServerLevel s && sansMesure() && getBlockState().getBlock() instanceof PieceBloc b && Mesures.concerne(b.piece)) Mesures.demander(s, worldPosition);
	}

	@Override
	public void setRemoved() {
		if (level instanceof ServerLevel s && getBlockState().getBlock() instanceof PieceBloc b && Mesures.concerne(b.piece)) Mesures.demander(s, worldPosition);
		super.setRemoved();
	}

	public Donnee donnee() {
		BlockState e = getBlockState();
		return e.getBlock() instanceof PieceBloc b ? new Donnee(b.piece, e.getValue(Voute.TOUR), e.getValue(Voute.MIROIR), Lot2.famille(b.piece) == null ? cotes : cotes & 5 | (e.getValue(Voute.MIROIR) || (cotes & 3) == 2 ? 2 : 0), coupes, large, i, j, Block.getId(actuelles()[0])) : null;
	}

	public void definir(BlockState[] m, int cotes, int coupes, int large, int i, int j) {
		matieres = java.util.Arrays.equals(m, getBlockState().getBlock() instanceof PieceBloc b ? PieceObjet.finition(b.piece, getBlockState().getValue(PieceBloc.FINITION)) : null) ? null : m.clone();
		this.cotes = cotes;
		this.coupes = coupes;
		this.large = large;
		this.i = i;
		this.j = j;
		changer();
	}

	public void peindre(int n, BlockState m) {
		if (n < 0 || n >= MATIERES) return;
		BlockState[] c = actuelles().clone();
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
		return d == null ? null : new Rendu(d, actuelles());
	}

	@Override
	protected void saveAdditional(ValueOutput sortie) {
		super.saveAdditional(sortie);
		sortie.putInt("cotes", cotes);
		sortie.putInt("coupes", coupes);
		sortie.putInt("large", large);
		sortie.putInt("i", i);
		sortie.putInt("j", j);
		if (matieres != null) for (int n = 0; n < MATIERES; n++) sortie.store("matiere" + n, BlockState.CODEC, matieres[n]);
	}

	@Override
	protected void loadAdditional(ValueInput entree) {
		super.loadAdditional(entree);
		cotes = entree.getIntOr("cotes", 1) & 15;
		coupes = entree.getIntOr("coupes", 0) & 63;
		large = Math.clamp(entree.getIntOr("large", 0), 0, 63);
		i = Math.max(0, entree.getIntOr("i", 0));
		j = Math.max(0, entree.getIntOr("j", 0));
		BlockState[] m = new BlockState[MATIERES], base = PieceObjet.SECOURS;
		boolean propre = false;
		for (int n = 0; n < MATIERES; n++) {
			m[n] = entree.read("matiere" + n, BlockState.CODEC).orElse(null);
			propre |= m[n] != null;
			if (m[n] == null) m[n] = base[n];
		}
		matieres = propre ? m : null;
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
