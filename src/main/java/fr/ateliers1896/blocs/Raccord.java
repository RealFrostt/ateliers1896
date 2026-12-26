package fr.ateliers1896.blocs;

import java.util.Map;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Muret et balustrade : quatre bras, et un poteau quand la ligne n'est pas droite. */
public class Raccord extends BlocForme {
	public static final BooleanProperty POTEAU = BlockStateProperties.UP;
	public static final Map<Direction, BooleanProperty> BRAS = Map.of(Direction.NORTH, BlockStateProperties.NORTH, Direction.EAST, BlockStateProperties.EAST, Direction.SOUTH, BlockStateProperties.SOUTH, Direction.WEST, BlockStateProperties.WEST);
	private final String poteau;
	private final String bras;
	private final double hauteur;

	public Raccord(Properties proprietes, Volumes volumes, String poteau, String bras, double hauteur) {
		super(proprietes, volumes);
		this.poteau = poteau;
		this.bras = bras;
		this.hauteur = hauteur / 16;
		BlockState base = defaultBlockState().setValue(POTEAU, true).setValue(EAU, false);
		for (BooleanProperty b : BRAS.values()) base = base.setValue(b, false);
		registerDefaultState(base);
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(POTEAU, BlockStateProperties.NORTH, BlockStateProperties.EAST, BlockStateProperties.SOUTH, BlockStateProperties.WEST);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		VoxelShape forme = etat.getValue(POTEAU) ? volumes.lire(poteau, 0) : Shapes.empty();
		for (Direction d : Direction.Plane.HORIZONTAL) {
			if (etat.getValue(BRAS.get(d))) forme = Shapes.or(forme, volumes.lire(bras, Volumes.versNord(d)));
		}
		return forme.isEmpty() ? volumes.lire(poteau, 0) : forme;
	}

	/** Plus haute que le bloc, pour qu'on ne saute pas par-dessus. */
	@Override
	protected VoxelShape getCollisionShape(BlockState etat, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		VoxelShape forme = Shapes.empty();
		if (etat.getValue(POTEAU)) forme = Shapes.box(0.25, 0, 0.25, 0.75, hauteur, 0.75);
		for (Direction d : Direction.Plane.HORIZONTAL) {
			if (!etat.getValue(BRAS.get(d))) continue;
			double x0 = d == Direction.WEST ? 0 : d == Direction.EAST ? 0.5 : 0.25, x1 = d == Direction.WEST ? 0.5 : d == Direction.EAST ? 1 : 0.75;
			double z0 = d == Direction.NORTH ? 0 : d == Direction.SOUTH ? 0.5 : 0.25, z1 = d == Direction.NORTH ? 0.5 : d == Direction.SOUTH ? 1 : 0.75;
			forme = Shapes.or(forme, Shapes.box(x0, 0, z0, x1, hauteur, z1));
		}
		return forme;
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return avecEau(raccorder(defaultBlockState(), contexte.getLevel(), contexte.getClickedPos()), contexte);
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		for (Direction d : Direction.Plane.HORIZONTAL) {
			BlockPos p = pos.relative(d);
			BlockState voisin = monde.getBlockState(p);
			boolean lie = voisin.getBlock() instanceof Raccord || voisin.getBlock() instanceof WallBlock || voisin.getBlock() instanceof FenceGateBlock
					|| !isExceptionForConnection(voisin) && voisin.isFaceSturdy(monde, p, d.getOpposite());
			etat = etat.setValue(BRAS.get(d), lie);
		}
		boolean n = etat.getValue(BlockStateProperties.NORTH), e = etat.getValue(BlockStateProperties.EAST), s = etat.getValue(BlockStateProperties.SOUTH), o = etat.getValue(BlockStateProperties.WEST);
		boolean droit = n && s && !e && !o || e && o && !n && !s;
		return etat.setValue(POTEAU, !droit);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		BlockState neuf = etat;
		for (Direction d : Direction.Plane.HORIZONTAL) neuf = neuf.setValue(BRAS.get(tour.rotate(d)), etat.getValue(BRAS.get(d)));
		return neuf;
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		BlockState neuf = etat;
		for (Direction d : Direction.Plane.HORIZONTAL) neuf = neuf.setValue(BRAS.get(miroir.mirror(d)), etat.getValue(BRAS.get(d)));
		return neuf;
	}

	/** Au centre : le poteau. Ailleurs : le bras du cote vise. */
	@Override
	protected BlockState regler(BlockState etat, BlockHitResult impact) {
		double x = impact.getLocation().x - impact.getBlockPos().getX() - 0.5, z = impact.getLocation().z - impact.getBlockPos().getZ() - 0.5;
		if (Math.max(Math.abs(x), Math.abs(z)) < 0.26) return etat.cycle(POTEAU);
		Direction d = Math.abs(x) > Math.abs(z) ? (x > 0 ? Direction.EAST : Direction.WEST) : (z > 0 ? Direction.SOUTH : Direction.NORTH);
		return etat.cycle(BRAS.get(d));
	}
}
