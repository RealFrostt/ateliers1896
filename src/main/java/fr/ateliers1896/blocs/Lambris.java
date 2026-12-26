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

/** Panneau moulure d'un bloc de large. Il s'allonge en hauteur et ferme seul les angles rentrants. */
public class Lambris extends BlocOriente {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
	public static final EnumProperty<Angle> ANGLE = EnumProperty.create("angle", Angle.class);

	public enum Angle implements StringRepresentable {
		NON("non", "droit", 0), OUEST("ouest", "angle", 0), EST("est", "angle", 1);

		final String nom;
		final String volume;
		final int quart;

		Angle(String nom, String volume, int quart) {
			this.nom = nom;
			this.volume = volume;
			this.quart = quart;
		}

		@Override
		public String getSerializedName() {
			return nom;
		}
	}

	public Lambris(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(PARTIE, Partie.SEUL).setValue(ANGLE, Angle.NON).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PARTIE, ANGLE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Angle a = etat.getValue(ANGLE);
		return volumes.lire(a.volume + "_" + etat.getValue(PARTIE).getSerializedName(), Volumes.versFace(etat.getValue(FACE)) + a.quart);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return raccorder(super.getStateForPlacement(contexte), contexte.getLevel(), contexte.getClickedPos());
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		Direction dos = etat.getValue(FACE).getOpposite();
		etat = etat.setValue(PARTIE, Partie.selon(pareil(monde.getBlockState(pos.below()), dos), pareil(monde.getBlockState(pos.above()), dos)));
		// le lambris place devant part a angle droit : ce bloc est dans le coin de la piece
		BlockState devant = monde.getBlockState(pos.relative(dos.getOpposite()));
		if (pareil(devant, dos.getCounterClockWise()) && !pareil(monde.getBlockState(pos.relative(dos.getCounterClockWise())), dos)) return etat.setValue(ANGLE, Angle.OUEST);
		if (pareil(devant, dos.getClockWise()) && !pareil(monde.getBlockState(pos.relative(dos.getClockWise())), dos)) return etat.setValue(ANGLE, Angle.EST);
		return etat.setValue(ANGLE, Angle.NON);
	}

	private boolean pareil(BlockState voisin, Direction dos) {
		return voisin.is(this) && voisin.getValue(FACE) == dos.getOpposite();
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		Angle a = etat.getValue(ANGLE);
		return super.mirror(etat, miroir).setValue(ANGLE, a == Angle.OUEST ? Angle.EST : a == Angle.EST ? Angle.OUEST : a);
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		if (impact.getDirection().getAxis() == Direction.Axis.Y) return tourner(etat);
		return impact.getDirection() == etat.getValue(FACE) ? etat.cycle(PARTIE) : etat.cycle(ANGLE);
	}
}
