package fr.ateliers1896.blocs;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Base commune : collision tiree du catalogue et bloc inondable. */
public abstract class BlocForme extends Block implements SimpleWaterloggedBlock {
	public static final BooleanProperty EAU = BlockStateProperties.WATERLOGGED;
	protected final Volumes volumes;
	private final Map<BlockState, VoxelShape> cache = new ConcurrentHashMap<>();

	protected BlocForme(Properties proprietes, Volumes volumes) {
		super(proprietes);
		this.volumes = volumes;
	}

	protected abstract VoxelShape volume(BlockState etat);

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(EAU);
	}

	@Override
	protected VoxelShape getShape(BlockState etat, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		VoxelShape forme = cache.get(etat);
		if (forme == null) {
			forme = volume(etat);
			cache.put(etat, forme);
		}
		return forme;
	}

	protected BlockState avecEau(BlockState etat, BlockPlaceContext contexte) {
		return etat.setValue(EAU, contexte.getLevel().getFluidState(contexte.getClickedPos()).is(Fluids.WATER));
	}

	@Override
	protected FluidState getFluidState(BlockState etat) {
		return etat.getValue(EAU) ? Fluids.WATER.getSource(false) : super.getFluidState(etat);
	}

	@Override
	protected BlockState updateShape(BlockState etat, LevelReader monde, ScheduledTickAccess horloge, BlockPos pos, Direction cote, BlockPos voisinPos, BlockState voisin, RandomSource hasard) {
		if (etat.getValue(EAU)) horloge.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(monde));
		return raccorder(etat, monde, pos);
	}

	/** Recalcule ce qui depend des voisins. */
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		return etat;
	}
}
