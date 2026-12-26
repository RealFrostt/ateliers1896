package fr.ateliers1896.compas;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Le seul bloc que pose le compas. Sa forme et ses matieres sont dans son entite ; l'etat ne garde que l'orientation. */
public class Voute extends Block implements EntityBlock {
	public static final IntegerProperty TOUR = IntegerProperty.create("tour", 0, 3);
	public static final BooleanProperty MIROIR = BooleanProperty.create("miroir");
	/** Une lampe est allumee dans ce bloc. */
	public static final BooleanProperty LUMIERE = BooleanProperty.create("lumiere");

	public Voute(Properties proprietes) {
		super(proprietes);
		registerDefaultState(defaultBlockState().setValue(TOUR, 0).setValue(MIROIR, false).setValue(LUMIERE, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(TOUR, MIROIR, LUMIERE);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState etat) {
		return new VouteEntite(pos, etat);
	}

	@Override
	protected VoxelShape getShape(BlockState etat, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (!(monde.getBlockEntity(pos) instanceof VouteEntite v) || v.morceau() == null) return Shapes.block();
		VoxelShape forme = v.morceau().volume(etat.getValue(TOUR), etat.getValue(MIROIR));
		return forme.isEmpty() ? Shapes.block() : forme;
	}

	/** Un bloc ajoure n'assombrit pas ses voisins. */
	@Override
	protected float getShadeBrightness(BlockState etat, BlockGetter monde, BlockPos pos) {
		return 1;
	}

	@Override
	protected VoxelShape getOcclusionShape(BlockState etat) {
		return Shapes.empty();
	}

	/** Continuity choisit les textures comme si le bloc etait fait de sa matiere principale. */
	@Override
	public BlockState getAppearance(BlockState etat, BlockAndTintGetter vue, BlockPos pos, Direction cote, BlockState source, BlockPos posSource) {
		return vue.getBlockEntityRenderData(pos) instanceof Morceau m ? m.matiere(Dessin.CHAMP) : etat;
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

	/** Le miroir s'applique avant la rotation : retourner le monde inverse le sens du quart de tour. */
	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		int t = -etat.getValue(TOUR) + (miroir == Mirror.LEFT_RIGHT ? 2 : 0);
		return etat.cycle(MIROIR).setValue(TOUR, Math.floorMod(t, 4));
	}
}
