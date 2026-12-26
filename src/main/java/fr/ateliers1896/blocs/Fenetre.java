package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

public class Fenetre extends BlocForme {
	public static final EnumProperty<Direction.Axis> AXE = BlockStateProperties.HORIZONTAL_AXIS;

	public Fenetre(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(AXE, Direction.Axis.X).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(AXE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire("droit", etat.getValue(AXE) == Direction.Axis.X ? 0 : 1);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return avecEau(defaultBlockState().setValue(AXE, contexte.getHorizontalDirection().getClockWise().getAxis()), contexte);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		boolean quart = tour == Rotation.CLOCKWISE_90 || tour == Rotation.COUNTERCLOCKWISE_90;
		if (!quart) return etat;
		return etat.setValue(AXE, etat.getValue(AXE) == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X);
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(AXE);
	}
}
