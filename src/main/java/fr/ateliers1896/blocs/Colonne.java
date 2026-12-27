package fr.ateliers1896.blocs;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/** La base et le chapiteau apparaissent seuls aux deux bouts. L'equerre l'engage dans un mur ou en fusionne quatre. */
public class Colonne extends BlocForme {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
	public static final EnumProperty<Place> PLACE = EnumProperty.create("place", Place.class);
	private static final int SANS_VOISINS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

	public Colonne(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(PARTIE, Partie.SEUL).setValue(PLACE, Place.CENTRE).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PARTIE, PLACE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		Place p = etat.getValue(PLACE);
		return volumes.lire(etat.getValue(PARTIE).getSerializedName() + p.volume, p.quart);
	}

	/** Une colonne posee sur une autre prend la meme place. */
	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		Level monde = contexte.getLevel();
		BlockPos pos = contexte.getClickedPos();
		BlockState etat = defaultBlockState();
		for (BlockPos p : List.of(pos.below(), pos.above())) {
			BlockState voisin = monde.getBlockState(p);
			if (voisin.getBlock() instanceof Colonne && !voisin.getValue(PLACE).grosse()) etat = etat.setValue(PLACE, voisin.getValue(PLACE));
		}
		// contre le mur vise, ou dans l'angle si un second mur touche ; accroupi : au centre
		Direction f = contexte.getClickedFace();
		boolean accroupi = contexte.getPlayer() != null && contexte.getPlayer().isShiftKeyDown();
		if (etat.getValue(PLACE) == Place.CENTRE && f.getAxis().isHorizontal() && !accroupi && mur(monde, pos, f.getOpposite())) {
			Place p = Place.contre(f.getOpposite());
			for (Direction d : new Direction[] {f.getClockWise(), f.getCounterClockWise()}) if (mur(monde, pos, d)) p = angle(f.getOpposite(), d);
			etat = etat.setValue(PLACE, p);
		}
		return avecEau(raccorder(etat, monde, pos), contexte);
	}

	private static boolean mur(Level monde, BlockPos pos, Direction d) {
		BlockState e = monde.getBlockState(pos.relative(d));
		return !(e.getBlock() instanceof Colonne) && e.isFaceSturdy(monde, pos.relative(d), d.getOpposite());
	}

	private static Place angle(Direction a, Direction b) {
		return Place.coin(a == Direction.WEST || b == Direction.WEST, a == Direction.NORTH || b == Direction.NORTH);
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		Place p = etat.getValue(PLACE);
		if (p.grosse()) {
			// un quart retire : les autres redeviennent des colonnes simples
			BlockState a = monde.getBlockState(pos.relative(p.ouest() ? Direction.EAST : Direction.WEST)), b = monde.getBlockState(pos.relative(p.nord() ? Direction.SOUTH : Direction.NORTH));
			if (!est(a, Place.quart(!p.ouest(), p.nord())) || !est(b, Place.quart(p.ouest(), !p.nord()))) etat = etat.setValue(PLACE, p = Place.CENTRE);
		}
		return etat.setValue(PARTIE, Partie.selon(est(monde.getBlockState(pos.below()), p), est(monde.getBlockState(pos.above()), p)));
	}

	private static boolean est(BlockState etat, Place p) {
		return etat.getBlock() instanceof Colonne && etat.getValue(PLACE) == p;
	}

	/** Place suivante, pour toute la hauteur : centre, chaque mur voisin, puis grosse colonne si quatre se touchent en carre. */
	public static boolean regler(Level monde, BlockPos pos) {
		Place ici = monde.getBlockState(pos).getValue(PLACE);
		if (ici.grosse()) {
			for (int dx = 0; dx < 2; dx++) for (int dz = 0; dz < 2; dz++) placer(monde, pile(monde, pos.offset(ici.ouest() ? dx : -dx, 0, ici.nord() ? dz : -dz)), Place.CENTRE);
			return true;
		}
		List<Place> choix = new ArrayList<>(List.of(Place.CENTRE));
		for (Direction d : Direction.Plane.HORIZONTAL) {
			BlockPos p = pos.relative(d);
			BlockState mur = monde.getBlockState(p);
			if (!(mur.getBlock() instanceof Colonne) && mur.isFaceSturdy(monde, p, d.getOpposite())) choix.add(Place.contre(d));
		}
		for (Direction d : new Direction[] {Direction.NORTH, Direction.SOUTH}) for (Direction e : new Direction[] {Direction.WEST, Direction.EAST}) if (mur(monde, pos, d) && mur(monde, pos, e)) choix.add(angle(d, e));
		BlockPos coin = carre(monde, pos);
		int suivant = choix.indexOf(ici) + 1;
		if (suivant < choix.size()) {
			placer(monde, pile(monde, pos), choix.get(suivant));
			return true;
		}
		if (coin == null) {
			if (choix.size() == 1 && ici == Place.CENTRE) return false;
			placer(monde, pile(monde, pos), Place.CENTRE);
			return true;
		}
		// seulement la hauteur ou les quatre colonnes existent
		List<BlockPos> hauteur = new ArrayList<>();
		for (BlockPos p : pile(monde, coin)) if (complet(monde, p)) hauteur.add(p);
		for (int dx = 0; dx < 2; dx++) for (int dz = 0; dz < 2; dz++) {
			List<BlockPos> quart = new ArrayList<>();
			for (BlockPos p : hauteur) quart.add(p.offset(dx, 0, dz));
			placer(monde, quart, Place.quart(dx == 0, dz == 0));
		}
		return true;
	}

	/** Coin nord-ouest d'un carre de quatre colonnes simples contenant ce bloc, ou rien. */
	private static BlockPos carre(Level monde, BlockPos pos) {
		for (int dx = 0; dx > -2; dx--) for (int dz = 0; dz > -2; dz--) if (complet(monde, pos.offset(dx, 0, dz))) return pos.offset(dx, 0, dz);
		return null;
	}

	private static boolean complet(Level monde, BlockPos coin) {
		for (int dx = 0; dx < 2; dx++) for (int dz = 0; dz < 2; dz++) {
			BlockState etat = monde.getBlockState(coin.offset(dx, 0, dz));
			if (!(etat.getBlock() instanceof Colonne) || etat.getValue(PLACE).grosse()) return false;
		}
		return true;
	}

	private static List<BlockPos> pile(Level monde, BlockPos pos) {
		List<BlockPos> liste = new ArrayList<>();
		if (!(monde.getBlockState(pos).getBlock() instanceof Colonne)) return liste;
		Place p = monde.getBlockState(pos).getValue(PLACE);
		BlockPos bas = pos;
		while (est(monde.getBlockState(bas.below()), p)) bas = bas.below();
		for (BlockPos q = bas; est(monde.getBlockState(q), p); q = q.above()) liste.add(q);
		return liste;
	}

	/** Les voisins ne sont pas prevenus pendant le changement, sinon ils le deferaient. */
	private static void placer(Level monde, List<BlockPos> pile, Place place) {
		for (int i = 0; i < pile.size(); i++) {
			BlockState etat = monde.getBlockState(pile.get(i)).setValue(PLACE, place).setValue(PARTIE, Partie.selon(i > 0, i < pile.size() - 1));
			monde.setBlock(pile.get(i), etat, SANS_VOISINS);
		}
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		return etat.setValue(PLACE, etat.getValue(PLACE).tourner(tour));
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		return etat.setValue(PLACE, etat.getValue(PLACE).refleter(miroir));
	}
}
