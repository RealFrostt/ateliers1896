package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Un quart de bloc, le long de l'une des douze aretes. */
public class Quart extends BlocForme {
	public static final EnumProperty<Arete> ARETE = EnumProperty.create("arete", Arete.class);

	/** L'ordre compte : quatre par quatre, un quart de tour horaire a chaque pas. */
	public enum Arete implements StringRepresentable {
		NORD_OUEST("y"), NORD_EST("y"), SUD_EST("y"), SUD_OUEST("y"), BAS_NORD("bas"), BAS_EST("bas"), BAS_SUD("bas"), BAS_OUEST("bas"), HAUT_NORD("haut"), HAUT_EST("haut"), HAUT_SUD("haut"), HAUT_OUEST("haut");

		final String volume;

		Arete(String volume) {
			this.volume = volume;
		}

		Arete tourner(int quarts) {
			return values()[ordinal() / 4 * 4 + Math.floorMod(ordinal() + quarts, 4)];
		}

		@Override
		public String getSerializedName() {
			return name().toLowerCase(java.util.Locale.ROOT);
		}
	}

	public Quart(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(ARETE, Arete.NORD_OUEST).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(ARETE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Arete a = etat.getValue(ARETE);
		return volumes.lire(a.volume, a.ordinal() % 4);
	}

	/** Sur le sol ou le plafond : montant vertical dans le coin vise. Sur un mur : barre haute ou basse. */
	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockPos pos = contexte.getClickedPos();
		Vec3 v = contexte.getClickLocation();
		double x = v.x - pos.getX(), y = v.y - pos.getY(), z = v.z - pos.getZ();
		Direction clic = contexte.getClickedFace();
		Arete a;
		if (clic.getAxis() == Direction.Axis.Y) {
			a = z < 0.5 ? (x < 0.5 ? Arete.NORD_OUEST : Arete.NORD_EST) : (x < 0.5 ? Arete.SUD_OUEST : Arete.SUD_EST);
		} else {
			a = Arete.values()[(y > 0.5 ? 8 : 4) + Volumes.versNord(clic.getOpposite())];
		}
		return avecEau(defaultBlockState().setValue(ARETE, a), contexte);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		int q = switch (tour) {
			case CLOCKWISE_90 -> 1;
			case CLOCKWISE_180 -> 2;
			case COUNTERCLOCKWISE_90 -> 3;
			default -> 0;
		};
		return etat.setValue(ARETE, etat.getValue(ARETE).tourner(q));
	}

	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		return etat.cycle(ARETE);
	}
}
