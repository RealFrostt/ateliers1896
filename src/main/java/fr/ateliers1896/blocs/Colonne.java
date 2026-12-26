package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** La base et le chapiteau apparaissent seuls aux deux bouts. */
public class Colonne extends BlocForme {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);

	public Colonne(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(PARTIE, Partie.SEUL).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PARTIE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire(etat.getValue(PARTIE).getSerializedName(), 0);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return avecEau(raccorder(defaultBlockState(), contexte.getLevel(), contexte.getClickedPos()), contexte);
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		return etat.setValue(PARTIE, Partie.selon(monde.getBlockState(pos.below()).getBlock() instanceof Colonne, monde.getBlockState(pos.above()).getBlock() instanceof Colonne));
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(PARTIE);
	}
}
