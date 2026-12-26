package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Corniche et plinthe : elles tournent seules dans les angles. */
public class Moulure extends BlocOriente {
	public static final EnumProperty<Coin> COIN = EnumProperty.create("coin", Coin.class);

	public enum Coin implements StringRepresentable {
		DROIT("droit", "droit", 0), INT_OUEST("int_ouest", "int", 0), INT_EST("int_est", "int", 1), EXT_OUEST("ext_ouest", "ext", 0), EXT_EST("ext_est", "ext", 1);

		final String nom;
		final String volume;
		final int quart;

		Coin(String nom, String volume, int quart) {
			this.nom = nom;
			this.volume = volume;
			this.quart = quart;
		}

		@Override
		public String getSerializedName() {
			return nom;
		}
	}

	public Moulure(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(COIN, Coin.DROIT).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(COIN);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Coin c = etat.getValue(COIN);
		return volumes.lire(c.volume, Volumes.versFace(etat.getValue(FACE)) + c.quart);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return raccorder(super.getStateForPlacement(contexte), contexte.getLevel(), contexte.getClickedPos());
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		Direction dos = etat.getValue(FACE).getOpposite();
		// angle saillant : la moulure placee du cote du mur part a angle droit
		Direction autre = dosDe(monde.getBlockState(pos.relative(dos)));
		if (autre != null && autre.getAxis() != dos.getAxis() && libre(etat, monde, pos.relative(autre.getOpposite()))) {
			return etat.setValue(COIN, autre == dos.getCounterClockWise() ? Coin.EXT_OUEST : Coin.EXT_EST);
		}
		// angle rentrant : la moulure placee devant part a angle droit
		autre = dosDe(monde.getBlockState(pos.relative(dos.getOpposite())));
		if (autre != null && autre.getAxis() != dos.getAxis() && libre(etat, monde, pos.relative(autre))) {
			return etat.setValue(COIN, autre == dos.getCounterClockWise() ? Coin.INT_OUEST : Coin.INT_EST);
		}
		return etat.setValue(COIN, Coin.DROIT);
	}

	/** Corniche avec corniche, plinthe avec plinthe, quel que soit le materiau. */
	private Direction dosDe(BlockState voisin) {
		return voisin.getBlock() instanceof Moulure m && m.volumes == volumes ? voisin.getValue(FACE).getOpposite() : null;
	}

	private boolean libre(BlockState etat, LevelReader monde, BlockPos pos) {
		return dosDe(monde.getBlockState(pos)) != etat.getValue(FACE).getOpposite();
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		Coin c = switch (etat.getValue(COIN)) {
			case INT_OUEST -> Coin.INT_EST;
			case INT_EST -> Coin.INT_OUEST;
			case EXT_OUEST -> Coin.EXT_EST;
			case EXT_EST -> Coin.EXT_OUEST;
			default -> Coin.DROIT;
		};
		return super.mirror(etat, miroir).setValue(COIN, c);
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return impact.getDirection().getAxis() == Direction.Axis.Y ? tourner(etat) : etat.cycle(COIN);
	}
}
