package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

public class Pilier extends BlocForme {
	public static final EnumProperty<Direction.Axis> AXE = BlockStateProperties.AXIS;

	public Pilier(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(AXE, Direction.Axis.Y).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(AXE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		double a = 0.125, b = 0.875;
		return switch (etat.getValue(AXE)) {
			case X -> Shapes.box(0, a, a, 1, b, b);
			case Z -> Shapes.box(a, a, 0, b, b, 1);
			default -> Shapes.box(a, 0, a, b, 1, b);
		};
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return avecEau(defaultBlockState().setValue(AXE, contexte.getClickedFace().getAxis()), contexte);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		boolean quart = tour == Rotation.CLOCKWISE_90 || tour == Rotation.COUNTERCLOCKWISE_90;
		Direction.Axis axe = etat.getValue(AXE);
		if (!quart || axe == Direction.Axis.Y) return etat;
		return etat.setValue(AXE, axe == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X);
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(AXE);
	}
}
