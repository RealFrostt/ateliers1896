package fr.ateliers1896.blocs;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.Set;

import fr.ateliers1896.compas.Voute;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Quart d'un caisson de deux blocs de cote. Le quart depend de la position, l'equerre decale tout le plafond. */
public class Caisson extends BlocForme {
	public Caisson(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(Voute.TOUR, 0).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(Voute.TOUR);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire("bas", etat.getValue(Voute.TOUR));
	}

	/** 0 nord-ouest, 1 nord-est, 2 sud-est, 3 sud-ouest. */
	private static int quart(boolean est, boolean sud) {
		return sud ? (est ? 2 : 3) : (est ? 1 : 0);
	}

	private static boolean est(int tour) {
		return tour == 1 || tour == 2;
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockPos pos = contexte.getClickedPos();
		int tour = quart((pos.getX() & 1) == 1, (pos.getZ() & 1) == 1);
		// suivre le caisson voisin, meme s'il a ete decale
		for (Direction d : Direction.Plane.HORIZONTAL) {
			BlockState voisin = contexte.getLevel().getBlockState(pos.relative(d));
			if (!(voisin.getBlock() instanceof Caisson)) continue;
			int t = voisin.getValue(Voute.TOUR);
			tour = d.getAxis() == Direction.Axis.X ? quart(!est(t), t >= 2) : quart(est(t), t < 2);
			break;
		}
		return avecEau(defaultBlockState().setValue(Voute.TOUR, tour), contexte);
	}

	/** Decale d'un bloc tous les caissons qui se touchent. */
	public static void decaler(Level monde, BlockPos depart) {
		boolean surX = monde.getBlockState(depart).getValue(Voute.TOUR) % 2 == 0;
		Set<BlockPos> vus = new HashSet<>(Set.of(depart));
		Deque<BlockPos> file = new ArrayDeque<>(vus);
		while (!file.isEmpty()) {
			BlockPos p = file.poll();
			BlockState etat = monde.getBlockState(p);
			int t = etat.getValue(Voute.TOUR);
			monde.setBlock(p, etat.setValue(Voute.TOUR, surX ? quart(!est(t), t >= 2) : quart(est(t), t < 2)), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
			for (Direction d : Direction.Plane.HORIZONTAL) {
				BlockPos v = p.relative(d);
				if (vus.size() < 4096 && monde.getBlockState(v).getBlock() instanceof Caisson && vus.add(v)) file.add(v);
			}
		}
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		int t = switch (tour) {
			case NONE -> 0;
			case CLOCKWISE_90 -> 1;
			case CLOCKWISE_180 -> 2;
			case COUNTERCLOCKWISE_90 -> 3;
		};
		return etat.setValue(Voute.TOUR, (etat.getValue(Voute.TOUR) + t) % 4);
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		int t = etat.getValue(Voute.TOUR);
		return miroir == Mirror.NONE ? etat : etat.setValue(Voute.TOUR, miroir == Mirror.FRONT_BACK ? t ^ 1 : 3 - t);
	}
}
