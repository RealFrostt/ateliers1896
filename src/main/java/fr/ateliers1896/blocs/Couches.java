package fr.ateliers1896.blocs;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

public class Couches extends BlocForme {
	public static final IntegerProperty COUCHES = BlockStateProperties.LAYERS;

	public Couches(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(COUCHES, 1).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(COUCHES);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		int n = etat.getValue(COUCHES);
		return n == 8 ? Shapes.block() : volumes.lire(String.valueOf(n), 0);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockState ici = contexte.getLevel().getBlockState(contexte.getClickedPos());
		if (ici.is(this)) return ici.setValue(COUCHES, Math.min(8, ici.getValue(COUCHES) + 1));
		return avecEau(defaultBlockState(), contexte);
	}

	@Override
	protected boolean canBeReplaced(BlockState etat, BlockPlaceContext contexte) {
		if (etat.getValue(COUCHES) == 8 || !contexte.getItemInHand().is(asItem())) return false;
		return !contexte.replacingClickedOnBlock() || contexte.getClickedFace() == Direction.UP;
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(COUCHES);
	}
}
