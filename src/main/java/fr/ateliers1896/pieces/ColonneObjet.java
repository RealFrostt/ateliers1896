package fr.ateliers1896.pieces;

import fr.ateliers1896.blocs.Colonne;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;

/** Une colonne en main, clic sur une colonne : elle monte d'un bloc, ou descend si le haut est pris. Accroupi : pose ordinaire. */
public class ColonneObjet extends BlockItem {
	public ColonneObjet(Block bloc, Properties proprietes) {
		super(bloc, proprietes);
	}

	@Override
	public BlockPlaceContext updatePlacementContext(BlockPlaceContext c) {
		return monter(c, p -> c.getLevel().getBlockState(p).getBlock() instanceof Colonne);
	}

	static BlockPlaceContext monter(BlockPlaceContext c, java.util.function.Predicate<BlockPos> colonne) {
		if (c.replacingClickedOnBlock() || c.getPlayer() != null && c.getPlayer().isShiftKeyDown() || c.getClickedFace().getAxis().isVertical()) return c;
		Level monde = c.getLevel();
		BlockPos v = c.getClickedPos().relative(c.getClickedFace().getOpposite());
		if (!colonne.test(v)) return c;
		for (Direction d : new Direction[] {Direction.UP, Direction.DOWN}) {
			BlockPos p = v;
			for (int n = 0; n < 64 && colonne.test(p); n++) p = p.relative(d);
			if (monde.isInWorldBounds(p) && monde.getBlockState(p).canBeReplaced()) return BlockPlaceContext.at(c, p, d);
		}
		return c;
	}
}
