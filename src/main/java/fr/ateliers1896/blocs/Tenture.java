package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Papier peint colle au mur, avec sa bordure en haut et en bas. */
public class Tenture extends BlocOriente {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);

	public Tenture(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(PARTIE, Partie.SEUL).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PARTIE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire(etat.getValue(PARTIE).getSerializedName(), Volumes.versFace(etat.getValue(FACE)));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return raccorder(super.getStateForPlacement(contexte), contexte.getLevel(), contexte.getClickedPos());
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		return etat.setValue(PARTIE, Partie.selon(pareil(etat, monde.getBlockState(pos.below())), pareil(etat, monde.getBlockState(pos.above()))));
	}

	private boolean pareil(BlockState etat, BlockState voisin) {
		return voisin.is(this) && voisin.getValue(FACE) == etat.getValue(FACE);
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return impact.getDirection() == etat.getValue(FACE) ? etat.cycle(PARTIE) : tourner(etat);
	}
}
