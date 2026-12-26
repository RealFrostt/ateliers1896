package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

public class DalleVerticale extends BlocForme {
	public static final EnumProperty<Cote> COTE = EnumProperty.create("cote", Cote.class);

	public enum Cote implements StringRepresentable {
		NORD("north", Direction.NORTH), EST("east", Direction.EAST), SUD("south", Direction.SOUTH), OUEST("west", Direction.WEST), DOUBLE("double", null);

		final String nom;
		final Direction direction;

		Cote(String nom, Direction direction) {
			this.nom = nom;
			this.direction = direction;
		}

		static Cote de(Direction d) {
			for (Cote c : values()) if (c.direction == d) return c;
			return NORD;
		}

		@Override
		public String getSerializedName() {
			return nom;
		}
	}

	public DalleVerticale(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(COTE, Cote.NORD).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(COTE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Cote c = etat.getValue(COTE);
		return c == Cote.DOUBLE ? Shapes.block() : volumes.lire("demi", Volumes.versNord(c.direction));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockState ici = contexte.getLevel().getBlockState(contexte.getClickedPos());
		if (ici.is(this)) return ici.setValue(COTE, Cote.DOUBLE).setValue(EAU, false);
		Direction clic = contexte.getClickedFace();
		Direction mur = clic.getAxis().isHorizontal() ? clic.getOpposite() : contexte.getHorizontalDirection();
		return avecEau(defaultBlockState().setValue(COTE, Cote.de(mur)), contexte);
	}

	@Override
	protected boolean canBeReplaced(BlockState etat, BlockPlaceContext contexte) {
		Cote c = etat.getValue(COTE);
		if (c == Cote.DOUBLE || !contexte.getItemInHand().is(asItem())) return false;
		return !contexte.replacingClickedOnBlock() || contexte.getClickedFace() == c.direction.getOpposite();
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		Cote c = etat.getValue(COTE);
		return c == Cote.DOUBLE ? etat : etat.setValue(COTE, Cote.de(tour.rotate(c.direction)));
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		Cote c = etat.getValue(COTE);
		return c == Cote.DOUBLE ? etat : etat.setValue(COTE, Cote.de(miroir.mirror(c.direction)));
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		Cote c = etat.getValue(COTE);
		return c == Cote.DOUBLE ? etat : etat.setValue(COTE, Cote.de(c.direction.getClockWise()));
	}
}
