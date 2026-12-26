package fr.ateliers1896.blocs;

import java.util.Map;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/** Bloc plein. Les blocs identiques qui se touchent forment un seul panneau, le cadre reste sur le pourtour. */
public class Cadre extends Block {
	private static final Map<Direction, BooleanProperty> LIENS = PipeBlock.PROPERTY_BY_DIRECTION;

	public Cadre(Properties proprietes) {
		super(proprietes);
		BlockState base = defaultBlockState();
		for (BooleanProperty lien : LIENS.values()) base = base.setValue(lien, false);
		registerDefaultState(base);
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		for (Direction d : Direction.values()) liste.add(LIENS.get(d));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockState etat = defaultBlockState();
		for (Direction d : Direction.values()) etat = etat.setValue(LIENS.get(d), contexte.getLevel().getBlockState(contexte.getClickedPos().relative(d)).is(this));
		return etat;
	}

	@Override
	protected BlockState updateShape(BlockState etat, LevelReader monde, ScheduledTickAccess horloge, BlockPos pos, Direction cote, BlockPos voisinPos, BlockState voisin, RandomSource hasard) {
		return etat.setValue(LIENS.get(cote), voisin.is(this));
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		BlockState neuf = etat;
		for (Direction d : Direction.Plane.HORIZONTAL) neuf = neuf.setValue(LIENS.get(tour.rotate(d)), etat.getValue(LIENS.get(d)));
		return neuf;
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		BlockState neuf = etat;
		for (Direction d : Direction.Plane.HORIZONTAL) neuf = neuf.setValue(LIENS.get(miroir.mirror(d)), etat.getValue(LIENS.get(d)));
		return neuf;
	}
}
