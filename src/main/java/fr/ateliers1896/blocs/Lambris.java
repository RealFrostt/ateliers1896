package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/** Boiserie en bloc plein, un panneau par bloc et par cote. Elle s'allonge seule en hauteur. */
public class Lambris extends Block {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);

	public Lambris(Properties proprietes) {
		super(proprietes);
		registerDefaultState(defaultBlockState().setValue(PARTIE, Partie.SEUL));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(PARTIE);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return raccorder(contexte.getLevel(), contexte.getClickedPos());
	}

	@Override
	protected BlockState updateShape(BlockState etat, LevelReader monde, ScheduledTickAccess horloge, BlockPos pos, Direction cote, BlockPos voisinPos, BlockState voisin, RandomSource hasard) {
		return cote.getAxis() == Direction.Axis.Y ? raccorder(monde, pos) : etat;
	}

	private BlockState raccorder(LevelReader monde, BlockPos pos) {
		return defaultBlockState().setValue(PARTIE, Partie.selon(monde.getBlockState(pos.below()).is(this), monde.getBlockState(pos.above()).is(this)));
	}
}
