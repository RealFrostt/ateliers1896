package fr.ateliers1896.blocs;

import java.util.List;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Morceau d'arc ou de voute. Le numero de piece suit l'ordre du catalogue ; c'est le compas qui les choisit. */
public abstract class Courbe extends BlocForme {
	public static final IntegerProperty TOUR = IntegerProperty.create("tour", 0, 3);

	protected Courbe(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(piece(), 0).setValue(TOUR, 0).setValue(EAU, false));
	}

	protected abstract IntegerProperty piece();

	/** Les noms des pieces, W_colonne_rangee ou W_colonneX_colonneZ_rangee. */
	public abstract List<String> noms();

	/** L'etat de cette piece, ou rien si ce morceau est tout plein ou tout vide. */
	public BlockState etat(String nom, int tour) {
		int i = noms().indexOf(nom);
		return i < 0 ? null : defaultBlockState().setValue(piece(), i).setValue(TOUR, tour);
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(piece(), TOUR);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire(noms().get(etat.getValue(piece())), etat.getValue(TOUR));
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		int t = switch (tour) {
			case NONE -> 0;
			case CLOCKWISE_90 -> 1;
			case CLOCKWISE_180 -> 2;
			case COUNTERCLOCKWISE_90 -> 3;
		};
		return etat.setValue(TOUR, (etat.getValue(TOUR) + t) % 4);
	}

	/** Tour 0 et 2 : ouverture d'ouest en est. Tour 1 et 3 : du nord au sud. */
	public static class Arc extends Courbe {
		private static List<String> noms;
		private static IntegerProperty piece;

		public static void preparer(List<String> liste) {
			if (noms != null) return;
			noms = liste;
			piece = IntegerProperty.create("piece", 0, liste.size() - 1);
		}

		public Arc(Properties proprietes, Volumes volumes) {
			super(proprietes, volumes);
		}

		@Override
		protected IntegerProperty piece() {
			return piece;
		}

		@Override
		public List<String> noms() {
			return noms;
		}

		@Override
		protected BlockState mirror(BlockState etat, Mirror miroir) {
			int t = etat.getValue(TOUR);
			boolean concerne = miroir == Mirror.FRONT_BACK && t % 2 == 0 || miroir == Mirror.LEFT_RIGHT && t % 2 == 1;
			return concerne ? etat.setValue(TOUR, (t + 2) % 4) : etat;
		}
	}

	/** Voute d'aretes sur une travee carree. Tour : 0 nord-ouest, 1 nord-est, 2 sud-est, 3 sud-ouest. */
	public static class Voute extends Courbe {
		private static List<String> noms;
		private static IntegerProperty piece;

		public static void preparer(List<String> liste) {
			if (noms != null) return;
			noms = liste;
			piece = IntegerProperty.create("piece", 0, liste.size() - 1);
		}

		public Voute(Properties proprietes, Volumes volumes) {
			super(proprietes, volumes);
		}

		@Override
		protected IntegerProperty piece() {
			return piece;
		}

		@Override
		public List<String> noms() {
			return noms;
		}

		@Override
		protected BlockState mirror(BlockState etat, Mirror miroir) {
			if (miroir == Mirror.NONE) return etat;
			String[] n = noms.get(etat.getValue(piece)).split("_");
			int t = etat.getValue(TOUR);
			return etat.setValue(piece, noms.indexOf(n[0] + "_" + n[2] + "_" + n[1] + "_" + n[3])).setValue(TOUR, miroir == Mirror.FRONT_BACK ? t ^ 1 : 3 - t);
		}
	}
}
