package fr.ateliers1896.pieces;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Atelier;
import fr.ateliers1896.forme.Piece;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** Une piece dans une matiere : se pose comme un bloc ordinaire. Les pics, arches et colonnes se collent au mur vise. */
public class PieceObjet extends BlockItem {
	public static final int LARGEUR_MAX = 24;
	public static final List<PieceObjet> TOUS = new ArrayList<>();
	private static final Direction[] SENS = {Direction.EAST, Direction.SOUTH, Direction.WEST, Direction.NORTH};
	public final Piece piece;
	public final boolean incline;
	private final String[] noms;

	public PieceObjet(PieceBloc bloc, boolean incline, String[] noms, Properties proprietes) {
		super(bloc, proprietes);
		piece = bloc.piece;
		this.incline = incline;
		this.noms = noms;
	}

	public BlockState[] matieres() {
		BlockState[] m = new BlockState[noms.length];
		for (int i = 0; i < m.length; i++) m[i] = BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(noms[i])).defaultBlockState();
		return m;
	}

	/** Tour pour que la face avant regarde d. */
	private static int face(Direction d) {
		return switch (d) {
			case WEST -> 1;
			case NORTH -> 2;
			case EAST -> 3;
			default -> 0;
		};
	}

	/** Tour pour que l'est du dessin aille vers d. */
	private static int vers(Direction d) {
		return switch (d) {
			case SOUTH -> 1;
			case WEST -> 2;
			case NORTH -> 3;
			default -> 0;
		};
	}

	/** Un bloc plein et opaque dont on peut prendre la texture. */
	public static boolean matiere(Level monde, BlockPos p, BlockState e) {
		return e != null && e.canOcclude() && e.isCollisionShapeFullBlock(monde, p) && !(e.getBlock() instanceof EntityBlock);
	}

	public static boolean vitre(Level monde, BlockPos p, BlockState e) {
		return e != null && !e.canOcclude() && e.isCollisionShapeFullBlock(monde, p) && !(e.getBlock() instanceof EntityBlock);
	}

	public static BlockState bloc(ItemStack pile) {
		return pile.getItem() instanceof BlockItem b && !(b instanceof PieceObjet) ? b.getBlock().defaultBlockState() : null;
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		BlockPlaceContext c = new BlockPlaceContext(contexte);
		if (!c.canPlace()) return InteractionResult.FAIL;
		Level monde = c.getLevel();
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		Player joueur = c.getPlayer();
		BlockState[] m = matieres();
		boolean remplace = c.replacingClickedOnBlock();
		String erreur = poser(monde, c.getClickedPos(), remplace ? Direction.UP : c.getClickedFace(), c.getHorizontalDirection(), piece, m, incline, joueur != null && joueur.isShiftKeyDown());
		if (erreur != null) {
			if (joueur != null) joueur.displayClientMessage(Component.literal(erreur), true);
			return InteractionResult.FAIL;
		}
		if (joueur != null && !joueur.getAbilities().instabuild) c.getItemInHand().shrink(1);
		SoundType son = m[0].getSoundType();
		monde.playSound(null, c.getClickedPos(), son.getPlaceSound(), SoundSource.BLOCKS, (son.getVolume() + 1) / 2, son.getPitch() * 0.8f);
		return InteractionResult.SUCCESS;
	}

	public static String poser(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m) {
		return poser(monde, pos, face, regard, piece, m, false, false);
	}

	/** Pose sans joueur : renvoie null, ou la raison du refus. */
	public static String poser(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean incline, boolean inverse) {
		boolean contre = face.getAxis().isHorizontal();
		if (piece.genre == Piece.Genre.MUR) {
			if (incline) mettre(monde, pos, piece, vers(montee(monde, pos, regard, inverse)), m, 5, 1, 0, 0);
			else mettre(monde, pos, piece, face(regard.getOpposite()), m, 15, 0, 0, 0);
			return null;
		}
		// posee sur une piece deja au mur, elle continue du meme cote ; sur une piece libre, elle reste libre
		boolean applique = piece.applique() && contre;
		int tour = face(contre ? face : regard.getOpposite());
		if (monde.getBlockEntity(pos.relative(face.getOpposite())) instanceof PieceEntite e && e.donnee() != null && !e.donnee().piece().genre.plein()) {
			applique = piece.applique() && e.donnee().applique();
			tour = applique || piece.genre != Piece.Genre.ARC && e.donnee().piece().genre == Piece.Genre.LIBRE ? e.donnee().tour() : face(regard.getOpposite());
			contre &= !applique && piece.applique();
		} else if (!contre && piece.applique()) {
			// au sol ou au plafond, dans le prolongement d'une piece au mur
			for (Direction d : Direction.values()) if (!applique && monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && e.donnee().applique() && !monde.getBlockState(pos.relative(d)).canBeReplaced()) {
				applique = true;
				tour = e.donnee().tour();
			}
		}
		if (piece.genre == Piece.Genre.ARC) return arc(monde, pos, regard, piece, m, applique ? tour : -1);
		if (!applique) tour = switch (piece) {
			case CADRE, MIROIR -> face(face.getAxis().isHorizontal() ? face : regard.getOpposite());
			case PIEDROIT -> vers(face.getAxis().isHorizontal() ? face : regard.getClockWise());
			case POUTRE -> (face.getAxis().isHorizontal() ? face : regard).getAxis() == Direction.Axis.Z ? 1 : 0;
			case ECHARPE -> vers(regard);
			case PLANCHER, FRISE_ENTRELACS, FRISE_LOSANGES, FRISE_GRECQUE, FRISE_FILETS -> regard.getAxis() == Direction.Axis.Z ? 1 : 0;
			default -> tour;
		};
		mettre(monde, pos, piece, tour, m, applique ? 2 : 1, 0, 0, 0);
		return null;
	}

	/** Sens de montee d'un mur incline : celui d'un mur incline voisin, sinon de l'escalier voisin, sinon vers la droite. */
	private static Direction montee(Level monde, BlockPos pos, Direction regard, boolean inverse) {
		var vue = PieceBloc.monde(monde);
		if (!inverse) for (BlockPos p : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 1, 1))) {
			var d = vue.lire(p.getX(), p.getY(), p.getZ());
			if (d == null || !d.pente()) continue;
			Direction s = SENS[(d.tour() + (d.miroir() ? 2 : 0)) % 4];
			int le = (p.getX() - pos.getX()) * s.getStepX() + (p.getZ() - pos.getZ()) * s.getStepZ(), cote = Math.abs(p.getX() - pos.getX()) + Math.abs(p.getZ() - pos.getZ()) - Math.abs(le);
			if (cote == 0) return s;
		}
		if (!inverse) for (int r = 1; r < 3; r++) for (BlockPos p : BlockPos.betweenClosed(pos.offset(-r, -4, -r), pos.offset(r, 1, r))) {
			int s = vue.marche(p.getX(), p.getY(), p.getZ());
			// l'escalier longe le mur : il n'est ni devant ni derriere dans le sens de la montee
			if (s >= 0 && (SENS[s].getAxis() == Direction.Axis.X ? p.getX() == pos.getX() : p.getZ() == pos.getZ())) return SENS[s];
		}
		return inverse ? regard.getCounterClockWise() : regard.getClockWise();
	}

	private static void mettre(Level monde, BlockPos pos, Piece piece, int tour, BlockState[] m, int cotes, int large, int i, int j) {
		monde.setBlock(pos, Ateliers1896.PIECES.get(piece).defaultBlockState().setValue(Voute.TOUR, tour), Block.UPDATE_ALL);
		if (monde.getBlockEntity(pos) instanceof PieceEntite e) e.definir(m, cotes, 0, large, i, j);
		PieceBloc.rafraichir(monde, pos);
	}

	/** Dans une ouverture : la moitie visee. Contre un mur (tour connu) : l'arche entiere, entre deux appuis ou de cinq blocs. */
	private static String arc(Level monde, BlockPos pos, Direction regard, Piece piece, BlockState[] m, int mural) {
		int tour = mural >= 0 ? mural : regard.getAxis() == Direction.Axis.Z ? 0 : 1, l = 0, i = 0;
		Direction d = SENS[tour];
		// l'autre moitie est deja la : on la complete
		for (int s = -1; s < 2 && l == 0; s += 2) for (int n = 1; n <= LARGEUR_MAX; n++) {
			BlockPos p = pos.relative(d, s * n);
			if (monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece && e.donnee().tour() == tour && e.donnee().applique() == mural >= 0 && e.donnee().j() == 0) {
				l = e.donnee().large();
				i = e.donnee().i() - s * n;
				break;
			}
			if (!monde.getBlockState(p).canBeReplaced()) break;
		}
		if (l == 0 || i < 0 || i >= l) {
			int g = libre(monde, pos, d.getOpposite()), r = libre(monde, pos, d);
			if (mural >= 0) {
				if (g < 0) g = r < 0 ? 2 : Math.max(0, 4 - r);
				if (r < 0) r = Math.max(0, 4 - g);
			}
			if (g < 0 || r < 0) return piece.nom + " : il faut un appui de chaque côté, à " + LARGEUR_MAX + " blocs au plus. Clique sur un mur pour la coller dessus.";
			l = g + r + 1;
			i = g;
		}
		if (l < 2) return piece.nom + " : il faut au moins 2 blocs de large.";
		boolean gauche = i < (l + 1) / 2;
		int de = mural >= 0 || gauche ? 0 : (l + 1) / 2, a = mural >= 0 || !gauche ? l : (l + 1) / 2, poses = 0;
		for (int k = de; k < a; k++) for (int j = 0; j < piece.rangs(l); j++) {
			BlockPos p = pos.relative(d, k - i).above(j);
			if (!monde.getBlockState(p).canBeReplaced() || Atelier.faire(piece, new int[] {l, k, j, mural >= 0 ? 1 : 0}).isEmpty()) continue;
			mettre(monde, p, piece, tour, m, mural >= 0 ? 2 : 1, l, k, j);
			poses++;
		}
		return poses == 0 ? piece.nom + " : pas de place." : null;
	}

	private static int libre(Level monde, BlockPos pos, Direction d) {
		for (int n = 0; n < LARGEUR_MAX; n++) if (!monde.getBlockState(pos.relative(d, n + 1)).canBeReplaced()) return n;
		return -1;
	}
}
