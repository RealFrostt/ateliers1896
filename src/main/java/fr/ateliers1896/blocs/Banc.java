package fr.ateliers1896.blocs;

import java.util.List;

import fr.ateliers1896.Ateliers1896;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Banc qui s'allonge tout seul : les accoudoirs restent aux deux bouts. Clic droit, main vide : s'asseoir. */
public class Banc extends BlocOriente {
	public static final EnumProperty<Place> PLACE = EnumProperty.create("place", Place.class);

	public enum Place implements StringRepresentable {
		SEUL("seul"), GAUCHE("gauche"), MILIEU("milieu"), DROITE("droite");

		private final String nom;

		Place(String nom) {
			this.nom = nom;
		}

		@Override
		public String getSerializedName() {
			return nom;
		}
	}

	public Banc(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(PLACE, Place.SEUL).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PLACE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Place p = etat.getValue(PLACE);
		return volumes.lire(p == Place.SEUL ? "milieu" : p.nom, Volumes.versFace(etat.getValue(FACE)));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		return raccorder(avecEau(defaultBlockState().setValue(FACE, contexte.getHorizontalDirection().getOpposite()), contexte), contexte.getLevel(), contexte.getClickedPos());
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		Direction gauche = etat.getValue(FACE).getClockWise();
		boolean g = pareil(etat, monde.getBlockState(pos.relative(gauche)));
		boolean d = pareil(etat, monde.getBlockState(pos.relative(gauche.getOpposite())));
		return etat.setValue(PLACE, g ? (d ? Place.MILIEU : Place.DROITE) : (d ? Place.GAUCHE : Place.SEUL));
	}

	private boolean pareil(BlockState etat, BlockState voisin) {
		return voisin.is(this) && voisin.getValue(FACE) == etat.getValue(FACE);
	}

	@Override
	protected InteractionResult useWithoutItem(BlockState etat, Level monde, BlockPos pos, Player joueur, BlockHitResult impact) {
		if (joueur.isShiftKeyDown() || joueur.isPassenger()) return InteractionResult.PASS;
		List<Siege> occupes = monde.getEntitiesOfClass(Siege.class, new AABB(pos));
		if (!occupes.isEmpty()) return InteractionResult.PASS;
		if (!monde.isClientSide()) {
			Siege siege = new Siege(Ateliers1896.SIEGE, monde);
			siege.setPos(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
			monde.addFreshEntity(siege);
			joueur.startRiding(siege);
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		Place p = etat.getValue(PLACE);
		return super.mirror(etat, miroir).setValue(PLACE, p == Place.GAUCHE ? Place.DROITE : p == Place.DROITE ? Place.GAUCHE : p);
	}
}
