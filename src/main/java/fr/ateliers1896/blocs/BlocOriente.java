package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/** Bloc plaque contre un mur. FACE regarde la piece, le dos touche le mur. */
public abstract class BlocOriente extends BlocForme {
	public static final EnumProperty<Direction> FACE = BlockStateProperties.HORIZONTAL_FACING;

	protected BlocOriente(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(FACE);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		Direction clic = contexte.getClickedFace();
		Direction face = clic.getAxis().isHorizontal() ? clic : contexte.getHorizontalDirection().getOpposite();
		return avecEau(defaultBlockState().setValue(FACE, face), contexte);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		return etat.setValue(FACE, tour.rotate(etat.getValue(FACE)));
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		return etat.setValue(FACE, miroir.mirror(etat.getValue(FACE)));
	}

	/** Quart de tour. */
	protected static BlockState tourner(BlockState etat) {
		return etat.setValue(FACE, etat.getValue(FACE).getClockWise());
	}
}
