package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Plusieurs fenetres cote a cote n'en font qu'une : le dormant n'apparait que sur le pourtour. */
public class Fenetre extends BlocForme {
	public static final EnumProperty<Direction.Axis> AXE = BlockStateProperties.HORIZONTAL_AXIS;
	public static final BooleanProperty HAUT = BooleanProperty.create("haut"), BAS = BooleanProperty.create("bas");
	/** Gauche : ouest, ou nord quand la fenetre est tournee. */
	public static final BooleanProperty GAUCHE = BooleanProperty.create("gauche"), DROITE = BooleanProperty.create("droite");

	public Fenetre(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(AXE, Direction.Axis.X).setValue(HAUT, false).setValue(BAS, false).setValue(GAUCHE, false).setValue(DROITE, false).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(AXE, HAUT, BAS, GAUCHE, DROITE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		String nom = bit(etat, HAUT) + bit(etat, BAS) + bit(etat, GAUCHE) + bit(etat, DROITE);
		return volumes.lire(nom, etat.getValue(AXE) == Direction.Axis.X ? 0 : 1);
	}

	private static String bit(BlockState etat, BooleanProperty p) {
		return etat.getValue(p) ? "1" : "0";
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockState etat = defaultBlockState().setValue(AXE, contexte.getHorizontalDirection().getClockWise().getAxis());
		return avecEau(raccorder(etat, contexte.getLevel(), contexte.getClickedPos()), contexte);
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		boolean x = etat.getValue(AXE) == Direction.Axis.X;
		return etat.setValue(HAUT, pareil(etat, monde.getBlockState(pos.above())))
				.setValue(BAS, pareil(etat, monde.getBlockState(pos.below())))
				.setValue(GAUCHE, pareil(etat, monde.getBlockState(pos.relative(x ? Direction.WEST : Direction.NORTH))))
				.setValue(DROITE, pareil(etat, monde.getBlockState(pos.relative(x ? Direction.EAST : Direction.SOUTH))));
	}

	private boolean pareil(BlockState etat, BlockState voisin) {
		return voisin.is(this) && voisin.getValue(AXE) == etat.getValue(AXE);
	}

	private static BlockState retourner(BlockState etat) {
		return etat.setValue(GAUCHE, etat.getValue(DROITE)).setValue(DROITE, etat.getValue(GAUCHE));
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		boolean x = etat.getValue(AXE) == Direction.Axis.X;
		return switch (tour) {
			case NONE -> etat;
			case CLOCKWISE_180 -> retourner(etat);
			case CLOCKWISE_90 -> x ? etat.setValue(AXE, Direction.Axis.Z) : retourner(etat).setValue(AXE, Direction.Axis.X);
			case COUNTERCLOCKWISE_90 -> x ? retourner(etat).setValue(AXE, Direction.Axis.Z) : etat.setValue(AXE, Direction.Axis.X);
		};
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		boolean x = etat.getValue(AXE) == Direction.Axis.X;
		return miroir == (x ? Mirror.FRONT_BACK : Mirror.LEFT_RIGHT) ? retourner(etat) : etat;
	}
}
