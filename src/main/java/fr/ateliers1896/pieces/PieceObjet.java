package fr.ateliers1896.pieces;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Atelier;
import fr.ateliers1896.forme.Piece;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** Pose une piece dans la matiere de l'autre main, ou dans celle de la piece ou du mur touche. */
public class PieceObjet extends BlockItem {
	public static final int LARGEUR_MAX = 24;
	private static final Map<UUID, BlockState[]> DERNIERES = new HashMap<>();
	public final Piece piece;

	public PieceObjet(PieceBloc bloc, Properties proprietes) {
		super(bloc, proprietes);
		piece = bloc.piece;
	}

	/** Un quart de tour amene le sud a l'ouest : tour pour que la face avant regarde d. */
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

	private static BlockState nomme(String id, Block sinon) {
		return BuiltInRegistries.BLOCK.getOptional(Ateliers1896.id(id)).orElse(sinon).defaultBlockState();
	}

	private static void dire(Player joueur, String texte) {
		if (joueur != null) joueur.displayClientMessage(Component.literal(texte), true);
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		BlockPlaceContext c = new BlockPlaceContext(contexte);
		if (!c.canPlace()) return InteractionResult.FAIL;
		Level monde = c.getLevel();
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		Player joueur = c.getPlayer();
		BlockState main = joueur == null ? null : bloc(joueur.getItemInHand(c.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND));
		BlockPos vise = c.replacingClickedOnBlock() ? c.getClickedPos() : c.getClickedPos().relative(c.getClickedFace().getOpposite());
		BlockState[] m = matieres(monde, c.getClickedPos(), vise, c.getClickedFace(), main, joueur);
		String erreur = poser(monde, c.getClickedPos(), c.getClickedFace(), c.getHorizontalDirection(), piece, m);
		if (erreur != null) {
			dire(joueur, erreur);
			return InteractionResult.FAIL;
		}
		if (joueur != null) {
			DERNIERES.put(joueur.getUUID(), m);
			if (!joueur.getAbilities().instabuild) c.getItemInHand().shrink(1);
		}
		SoundType son = m[0].getSoundType();
		monde.playSound(null, c.getClickedPos(), son.getPlaceSound(), SoundSource.BLOCKS, (son.getVolume() + 1) / 2, son.getPitch() * 0.8f);
		return InteractionResult.SUCCESS;
	}

	/** Autre main, sinon piece voisine, sinon mur touche, sinon derniere matiere employee. */
	private BlockState[] matieres(Level monde, BlockPos pos, BlockPos vise, Direction face, BlockState main, Player joueur) {
		BlockState[] m = null;
		if (monde.getBlockEntity(vise) instanceof PieceEntite e) m = e.matieres();
		for (Direction d : Direction.values()) if (m == null && monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.getBlockState().getBlock() == getBlock()) m = e.matieres();
		boolean plein = matiere(monde, pos, main);
		if (m == null) {
			BlockState touche = monde.getBlockState(vise), p = plein ? main : face.getAxis().isHorizontal() && matiere(monde, vise, touche) ? touche : null;
			BlockState[] avant = joueur == null ? null : DERNIERES.get(joueur.getUUID());
			if (p == null) p = avant != null ? avant[0] : nomme("brun_cire", Blocks.DARK_OAK_PLANKS);
			m = new BlockState[] {p, p, p, avant != null ? avant[3] : nomme("verre_ambre", Blocks.GLASS)};
			if (piece != Piece.PLANCHER && piece != Piece.SOL_CHEVRONS && piece != Piece.SOL_VERSAILLES && piece.genre == Piece.Genre.SOL || piece.genre == Piece.Genre.FRISE) {
				m[1] = nomme("pierre_unie_9", Blocks.SMOOTH_STONE);
				m[2] = nomme("pierre_unie_13", Blocks.DEEPSLATE);
			}
		} else if (plein && !main.equals(m[0])) {
			// la nouvelle matiere remplace l'ancienne partout ou elle servait
			BlockState vieille = m[0];
			for (int n = 0; n < 3; n++) if (m[n].equals(vieille)) m[n] = main;
		}
		if (vitre(monde, pos, main)) m[3] = main;
		return m;
	}

	/** Pose sans joueur : renvoie null, ou la raison du refus. */
	public static String poser(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m) {
		if (piece.genre == Piece.Genre.ARC) return arc(monde, pos, regard, piece, m);
		boolean contre = face.getAxis().isHorizontal();
		int tour = switch (piece) {
			case CADRE, MIROIR -> face(contre ? face : regard.getOpposite());
			case PIEDROIT -> vers(contre ? face : regard.getClockWise());
			case POUTRE -> (contre ? face : regard).getAxis() == Direction.Axis.Z ? 1 : 0;
			case ECHARPE -> vers(regard);
			case PLANCHER, FRISE_ENTRELACS, FRISE_LOSANGES, FRISE_TRESSE, FRISE_GRECQUE, FRISE_FILETS -> regard.getAxis() == Direction.Axis.Z ? 1 : 0;
			default -> face(regard.getOpposite());
		};
		mettre(monde, pos, piece, tour, m, 0, 0, 0);
		return null;
	}

	private static void mettre(Level monde, BlockPos pos, Piece piece, int tour, BlockState[] m, int large, int i, int j) {
		monde.setBlock(pos, Ateliers1896.PIECES.get(piece).defaultBlockState().setValue(Voute.TOUR, tour), Block.UPDATE_ALL);
		if (monde.getBlockEntity(pos) instanceof PieceEntite e) e.definir(m, 1, 0, large, i, j);
		PieceBloc.rafraichir(monde, pos);
	}

	/** Un demi-arc : la moitie visee de l'ouverture. */
	private static String arc(Level monde, BlockPos pos, Direction regard, Piece piece, BlockState[] m) {
		boolean x = regard.getAxis() == Direction.Axis.Z;
		Direction d = x ? Direction.EAST : Direction.SOUTH;
		int tour = x ? 0 : 1, l = 0, i = 0;
		// l'autre moitie est deja la : on la complete
		for (int s = -1; s < 2 && l == 0; s += 2) for (int n = 1; n <= LARGEUR_MAX; n++) {
			BlockPos p = pos.relative(d, s * n);
			if (monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece && e.donnee().tour() % 2 == tour && e.donnee().j() == 0) {
				l = e.donnee().large();
				i = e.donnee().i() - s * n;
				break;
			}
			if (!monde.getBlockState(p).canBeReplaced()) break;
		}
		if (l == 0 || i < 0 || i >= l) {
			int g = libre(monde, pos, d.getOpposite()), r = libre(monde, pos, d);
			if (g < 0 || r < 0) return piece.nom + " : il faut un appui de chaque côté, à " + LARGEUR_MAX + " blocs au plus.";
			l = g + r + 1;
			i = g;
		}
		if (l < 2) return piece.nom + " : il faut une ouverture d'au moins 2 blocs.";
		boolean gauche = i < (l + 1) / 2;
		int poses = 0;
		for (int k = gauche ? 0 : (l + 1) / 2; k < (gauche ? (l + 1) / 2 : l); k++) for (int j = 0; j < piece.rangs(l); j++) {
			BlockPos p = pos.relative(d, k - i).above(j);
			if (!monde.getBlockState(p).canBeReplaced() || Atelier.faire(piece, new int[] {l, k, j}).isEmpty()) continue;
			mettre(monde, p, piece, tour, m, l, k, j);
			poses++;
		}
		return poses == 0 ? piece.nom + " : pas de place." : null;
	}

	private static int libre(Level monde, BlockPos pos, Direction d) {
		for (int n = 0; n < LARGEUR_MAX; n++) if (!monde.getBlockState(pos.relative(d, n + 1)).canBeReplaced()) return n;
		return -1;
	}
}
