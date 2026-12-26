package fr.ateliers1896.blocs;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Panneau mouluré : deux blocs cote a cote font un panneau large. Accroupi, on pose un panneau etroit. */
public class Lambris extends BlocOriente {
	public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
	public static final EnumProperty<Moitie> MOITIE = EnumProperty.create("moitie", Moitie.class);

	public enum Moitie implements StringRepresentable {
		SEUL("seul"), GAUCHE("gauche"), DROITE("droite");

		private final String nom;

		Moitie(String nom) {
			this.nom = nom;
		}

		@Override
		public String getSerializedName() {
			return nom;
		}
	}

	public Lambris(Properties proprietes, Volumes volumes) {
		super(proprietes, volumes);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.SOUTH).setValue(PARTIE, Partie.SEUL).setValue(MOITIE, Moitie.SEUL).setValue(EAU, false));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		super.createBlockStateDefinition(liste);
		liste.add(PARTIE, MOITIE);
	}

	@Override
	protected VoxelShape volume(BlockState etat) {
		return volumes.lire(etat.getValue(MOITIE).getSerializedName() + "_" + etat.getValue(PARTIE).getSerializedName(), Volumes.versFace(etat.getValue(FACE)));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext contexte) {
		BlockState etat = super.getStateForPlacement(contexte);
		LevelReader monde = contexte.getLevel();
		BlockPos pos = contexte.getClickedPos();
		Player joueur = contexte.getPlayer();
		if (joueur == null || !joueur.isSecondaryUseActive()) etat = etat.setValue(MOITIE, choisir(etat, monde, pos));
		return raccorder(etat, monde, pos);
	}

	/** Meme decoupe que le panneau du dessous ou du dessus, sinon on complete le voisin. */
	private Moitie choisir(BlockState etat, LevelReader monde, BlockPos pos) {
		for (BlockPos p : new BlockPos[] {pos.below(), pos.above()}) {
			BlockState v = monde.getBlockState(p);
			if (pareil(etat, v)) return v.getValue(MOITIE);
		}
		// vu de face, la gauche est le cote horaire de la direction regardee par le panneau
		Direction gauche = etat.getValue(FACE).getClockWise();
		BlockState g = monde.getBlockState(pos.relative(gauche));
		if (pareil(etat, g) && g.getValue(MOITIE) == Moitie.GAUCHE) return Moitie.DROITE;
		BlockState d = monde.getBlockState(pos.relative(gauche.getOpposite()));
		if (pareil(etat, d) && d.getValue(MOITIE) == Moitie.GAUCHE) return Moitie.DROITE;
		return Moitie.GAUCHE;
	}

	@Override
	protected BlockState raccorder(BlockState etat, LevelReader monde, BlockPos pos) {
		return etat.setValue(PARTIE, Partie.selon(suite(etat, monde.getBlockState(pos.below())), suite(etat, monde.getBlockState(pos.above()))));
	}

	private boolean pareil(BlockState etat, BlockState voisin) {
		return voisin.is(this) && voisin.getValue(FACE) == etat.getValue(FACE);
	}

	private boolean suite(BlockState etat, BlockState voisin) {
		return pareil(etat, voisin) && voisin.getValue(MOITIE) == etat.getValue(MOITIE);
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		Moitie m = switch (etat.getValue(MOITIE)) {
			case GAUCHE -> Moitie.DROITE;
			case DROITE -> Moitie.GAUCHE;
			default -> Moitie.SEUL;
		};
		return super.mirror(etat, miroir).setValue(MOITIE, m);
	}
}
