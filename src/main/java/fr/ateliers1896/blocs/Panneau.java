package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Plaque de deux seiziemes, sur mur, sol ou plafond. */
public class Panneau extends BlocForme {
	public static final EnumProperty<Direction> FACE = BlockStateProperties.FACING;

	public Panneau(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(FACE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Direction f = etat.getValue(FACE);
		if (f == Direction.UP) return volumes.lire("sol", 0);
		if (f == Direction.DOWN) return volumes.lire("plafond", 0);
		return volumes.lire("mur", Volumes.versFace(f));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return avecEau(defaultBlockState().setValue(FACE, contexte.getClickedFace()), contexte);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		return etat.setValue(FACE, tour.rotate(etat.getValue(FACE)));
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		return etat.setValue(FACE, miroir.mirror(etat.getValue(FACE)));
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(FACE);
	}
}
