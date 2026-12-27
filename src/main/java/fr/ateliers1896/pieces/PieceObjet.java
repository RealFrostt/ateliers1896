package fr.ateliers1896.pieces;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Atelier;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.forme.Toiles;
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
	/** Plus grande ouverture remplie d'un coup par une fenetre, dans chaque sens. */
	private static final int OUVERTURE_MAX = 60;
	public static final List<PieceObjet> TOUS = new ArrayList<>();
	private static final Direction[] SENS = {Direction.EAST, Direction.SOUTH, Direction.WEST, Direction.NORTH};
	public final Piece piece;
	public final boolean incline;
	/** Couleur du tissu, du tapis, ou objet pose sur le rayon. */
	public final int variante;
	private final String[] noms;

	public PieceObjet(PieceBloc bloc, boolean incline, int variante, String[] noms, Properties proprietes) {
		super(bloc, proprietes);
		piece = bloc.piece;
		this.incline = incline;
		this.variante = variante;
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
		String erreur = poser(monde, c.getClickedPos(), remplace ? Direction.UP : c.getClickedFace(), c.getHorizontalDirection(), piece, m, incline, joueur != null && joueur.isShiftKeyDown(), variante);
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
		return poser(monde, pos, face, regard, piece, m, false, false, 0);
	}

	public static String poser(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean incline, boolean inverse) {
		return poser(monde, pos, face, regard, piece, m, incline, inverse, 0);
	}

	/** Pose sans joueur : renvoie null, ou la raison du refus. */
	public static String poser(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean incline, boolean inverse, int variante) {
		if (Toiles.est(piece)) return toile(monde, pos, face, regard, piece, m, inverse, variante);
		if (piece.genre == Piece.Genre.KIT) return kit(monde, pos, face, regard, piece, m, inverse);
		if (piece == Piece.COLONNE_MURALE || piece == Piece.COLONNE_MURALE_CARREE) m = m.clone();
		boolean contre = face.getAxis().isHorizontal();
		if (piece.genre == Piece.Genre.MUR) {
			if (incline) mettre(monde, pos, piece, vers(montee(monde, pos, regard, inverse)), m, 5, 1, 0, 0);
			else {
				if (piece == Piece.COLONNE_MURALE || piece == Piece.COLONNE_MURALE_CARREE) m[1] = mur(monde, pos, regard, m[1]);
				mettre(monde, pos, piece, face(regard.getOpposite()), m, piece.cotes(), 0, variante, 0);
			}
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
			case CADRE, MIROIR, CONSOLE_GALERIE, RIDEAU, RIDEAU_RETENU, LAMBREQUIN -> face(face.getAxis().isHorizontal() ? face : regard.getOpposite());
			case PIEDROIT -> vers(face.getAxis().isHorizontal() ? face : regard.getClockWise());
			case POUTRE -> (face.getAxis().isHorizontal() ? face : regard).getAxis() == Direction.Axis.Z ? 1 : 0;
			case ECHARPE -> vers(regard);
			case VITRAIL_CHAMP, VITRAIL_LANCETTE, VITRAIL_ROSACE -> regard.getAxis() == Direction.Axis.Z ? 0 : 1;
			case TAPIS, TAPIS_MOTIF -> 0;
			case PLAFOND_SOLIVES, PLAFOND_VOLIGES -> regard.getAxis() == Direction.Axis.Z ? 0 : 1;
			case PLANCHER, FRISE_ENTRELACS, FRISE_LOSANGES, FRISE_GRECQUE, FRISE_FILETS -> regard.getAxis() == Direction.Axis.Z ? 1 : 0;
			default -> tour;
		};
		mettre(monde, pos, piece, tour, m, applique ? 2 : 1, 0, variante, 0);
		// un rideau retenu s'ouvre vers le milieu de la fenetre : son embrasse est du cote ou il touche deja un rideau, un mur, ou a gauche
		if (piece == Piece.RIDEAU_RETENU) {
			Direction droite = SENS[tour];
			boolean retourne = monde.getBlockEntity(pos.below()) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece ? e.donnee().miroir() : monde.getBlockEntity(pos.above()) instanceof PieceEntite h && h.donnee() != null && h.donnee().piece() == piece ? h.donnee().miroir() : inverse || rideau(monde, pos.relative(droite)) && !rideau(monde, pos.relative(droite.getOpposite()));
			if (retourne) monde.setBlock(pos, monde.getBlockState(pos).setValue(Voute.MIROIR, true), Block.UPDATE_ALL);
		}
		return null;
	}

	/** Les toiles s'etendent bloc par bloc et prennent la bonne forme seules. Une fenetre posee accroupi remplit toute l'ouverture. */
	private static String toile(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean accroupi, int variante) {
		int tour = 0;
		if (Lot2.famille(piece) != null) return lot2(monde, pos, face, regard, piece, m, accroupi, variante);
		switch (piece) {
			case SOL_HONGRIE -> {
			}
			case CORNICHE_LEGERE -> tour = face(regard.getOpposite());
			case CADRE_PERLES -> {
				tour = face(face.getAxis().isHorizontal() ? face : regard.getOpposite());
				if (!face.getAxis().isHorizontal()) for (Direction d : Direction.Plane.HORIZONTAL) if (!matiere(monde, pos.relative(regard), monde.getBlockState(pos.relative(regard))) && matiere(monde, pos.relative(d), monde.getBlockState(pos.relative(d)))) tour = face(d.getOpposite());
				// dans le prolongement d'un cadre, on garde son mur
				for (Direction d : Direction.values()) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece && face.getAxis().isVertical()) tour = e.donnee().tour();
			}
			case FENETRE_GOTHIQUE -> {
				tour = regard.getAxis() == Direction.Axis.Z ? 0 : 1;
				for (Direction d : Direction.values()) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece && (d.getAxis().isVertical() || SENS[e.donnee().tour()].getAxis() == d.getAxis())) tour = e.donnee().tour();
				if (accroupi) {
					Direction d = SENS[tour];
					int o = OUVERTURE_MAX, g = libre(monde, pos, d.getOpposite(), o), r = libre(monde, pos, d, o), h = libre(monde, pos, Direction.UP, o), b = libre(monde, pos, Direction.DOWN, o);
					if (g < 0 || r < 0 || h < 0 || b < 0 || g + r >= o || h + b >= o) return piece.nom + " : pour remplir d'un coup, l'ouverture doit être fermée des quatre côtés, à " + o + " blocs au plus.";
					for (int y = -b; y <= h; y++) for (int x = -g; x <= r; x++) {
						BlockPos p = pos.relative(d, x).above(y);
						if (monde.getBlockState(p).canBeReplaced()) mettre(monde, p, piece, tour, m, 1, 0, 0, 0);
					}
					return null;
				}
			}
			default -> {
				return arche(monde, pos, regard, piece, m);
			}
		}
		mettre(monde, pos, piece, tour, m, 1, 0, 0, 0);
		return null;
	}

	/** Contre le mur vise, ou celui qui est devant soi ; dans le prolongement d'une piece semblable, on garde son mur. */
	private static int murale(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece) {
		int tour = face(face.getAxis().isHorizontal() ? face : regard.getOpposite());
		if (face.getAxis().isHorizontal()) return tour;
		if (!matiere(monde, pos.relative(regard), monde.getBlockState(pos.relative(regard)))) for (Direction d : Direction.Plane.HORIZONTAL) if (matiere(monde, pos.relative(d), monde.getBlockState(pos.relative(d)))) tour = face(d.getOpposite());
		for (Direction d : Direction.values()) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && Lot2.ensemble(e.donnee().piece(), piece)) tour = e.donnee().tour();
		return tour;
	}

	private static String lot2(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean accroupi, int variante) {
		boolean contre = face.getAxis().isHorizontal() && matiere(monde, pos.relative(face.getOpposite()), monde.getBlockState(pos.relative(face.getOpposite())));
		int tour = 0, cotes = 1;
		PieceEntite voisine = null;
		for (Direction d : Direction.values()) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && Lot2.ensemble(e.donnee().piece(), piece)) voisine = e;
		switch (Lot2.famille(piece)) {
			case CORNICHE -> tour = face(regard.getOpposite());
			case ARCHE -> {
				return arche(monde, pos, regard, piece, m);
			}
			case CADRE, ENTIER, MIROIR, ECHELLE -> tour = murale(monde, pos, face, regard, piece);
			case BIBLIO -> tour = voisine != null ? voisine.donnee().tour() : face(regard.getOpposite());
			case RIDEAU -> {
				tour = regard.getAxis() == Direction.Axis.Z ? 0 : 1;
				if (voisine != null) {
					tour = voisine.donnee().tour();
					cotes = voisine.donnee().cotes();
				} else if (contre) {
					tour = face(face);
					cotes = 2;
				}
				if (accroupi && cotes == 1) {
					Direction d = SENS[tour];
					int o = OUVERTURE_MAX, g = libre(monde, pos, d.getOpposite(), o), r = libre(monde, pos, d, o), h = libre(monde, pos, Direction.UP, o), b = libre(monde, pos, Direction.DOWN, o);
					if (g < 0 || r < 0 || h < 0 || b < 0) return piece.nom + " : pour remplir d'un coup, l'ouverture doit être fermée des quatre côtés.";
					for (int y = piece == Piece.RIDEAU_FESTON ? h : -b; y <= h; y++) for (int x = -g; x <= r; x++) {
						BlockPos p = pos.relative(d, x).above(y);
						if (monde.getBlockState(p).canBeReplaced()) mettre(monde, p, piece, tour, m, 1, 0, 0, 0);
					}
					return null;
				}
			}
			case BALUSTRADE -> tour = regard.getAxis() == Direction.Axis.Z ? 0 : 1;
			case COLONNE -> {
				if (contre) {
					tour = face(face);
					cotes = 2;
				} else for (Direction d : new Direction[] {Direction.UP, Direction.DOWN}) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece) {
					tour = e.donnee().tour();
					cotes = e.donnee().cotes();
				}
				mettre(monde, pos, piece, tour, m, cotes, 0, variante, 0);
				return null;
			}
			case CHEMINEE -> {
				// cinq blocs de large, sept si on est accroupi, moins si la place manque ; trois de haut
				tour = murale(monde, pos, face, regard, piece);
				Direction d = SENS[tour];
				if (monde.getBlockEntity(pos) instanceof PieceEntite) return null;
				int g = 0, r = 0, b = Math.max(0, libre(monde, pos, Direction.DOWN, 3));
				BlockPos bas = pos.below(b);
				while (g < 6 && colonneLibre(monde, bas.relative(d, -g - 1))) g++;
				while (r < 6 && colonneLibre(monde, bas.relative(d, r + 1))) r++;
				int l = Math.min(accroupi ? 7 : 5, g + r + 1);
				if (l < 3 || !colonneLibre(monde, bas)) return piece.nom + " : il faut au moins 3 blocs libres en largeur et en hauteur.";
				int de = Math.clamp(l / 2, l - 1 - r, g);
				for (int j = 0; j < 3; j++) for (int i = 0; i < l; i++) mettre(monde, bas.relative(d, i - de).above(j), piece, tour, m, 1, l, i, j);
				return null;
			}
			default -> {
			}
		}
		mettre(monde, pos, piece, tour, m, cotes, 0, 0, 0);
		return null;
	}

	private static boolean colonneLibre(Level monde, BlockPos p) {
		for (int j = 0; j < 3; j++) if (!monde.getBlockState(p.above(j)).canBeReplaced()) return false;
		return true;
	}

	/** Une arche remplit l'ouverture visee : la tete en haut, les jambages jusqu'au sol. */
	private static String arche(Level monde, BlockPos pos, Direction regard, Piece piece, BlockState[] m) {
		int tour = regard.getAxis() == Direction.Axis.Z ? 0 : 1;
		Direction d = SENS[tour];
		if (monde.getBlockEntity(pos) instanceof PieceEntite) return null;
		int g = libre(monde, pos, d.getOpposite()), r = libre(monde, pos, d), l = g + r + 1;
		// une arche est deja dans cette ouverture
		for (int s = -1; s < 2; s += 2) for (int n = 1; n < Toiles.ARCHE_MAX; n++) {
			BlockPos p = pos.relative(d, s * n);
			if (monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece) return null;
			if (!monde.getBlockState(p).canBeReplaced()) break;
		}
		if (g < 0 || r < 0 || l < Toiles.ARCHE_MIN || l > Toiles.ARCHE_MAX) return piece.nom + " : il faut une ouverture de " + Toiles.ARCHE_MIN + " à " + Toiles.ARCHE_MAX + " blocs entre deux murs.";
		int haut = Toiles.rangs(piece, l), b = Math.max(0, libre(monde, pos, Direction.DOWN)), h = libre(monde, pos, Direction.UP), n = h < 0 ? haut + 2 : b + h + 1;
		if (n < haut) return piece.nom + " : il faut " + haut + " blocs de haut pour " + l + " de large.";
		BlockPos bas = pos.relative(d, -g).below(b);
		for (int k = 0; k < n; k++) {
			// rangee 0 : jambage qui se repete ; rangee haut : le sommet
			int j = Math.max(0, k - (n - 1 - haut));
			for (int i = 0; i < l; i++) {
				BlockPos p = bas.relative(d, i).above(k);
				if (!Toiles.vide(piece, l, i, j) && monde.getBlockState(p).canBeReplaced()) mettre(monde, p, piece, tour, m, 1, l, i, j);
			}
		}
		return null;
	}

	private static boolean rideau(Level monde, BlockPos p) {
		return monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && (e.donnee().piece() == Piece.RIDEAU || e.donnee().piece() == Piece.RIDEAU_RETENU);
	}

	/** Le mur ordinaire voisin, pour que la colonne s'y fonde. */
	private static BlockState mur(Level monde, BlockPos pos, Direction regard, BlockState sinon) {
		for (Direction d : new Direction[] {regard.getClockWise(), regard.getCounterClockWise(), Direction.UP, Direction.DOWN}) {
			BlockPos p = pos.relative(d);
			if (matiere(monde, p, monde.getBlockState(p))) return monde.getBlockState(p);
			if (monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece().genre == Piece.Genre.MUR) {
				boolean colonne = e.donnee().piece() == Piece.COLONNE_MURALE || e.donnee().piece() == Piece.COLONNE_MURALE_CARREE;
				if (d.getAxis().isHorizontal() || colonne) return e.matieres()[colonne ? 1 : 0];
			}
		}
		return sinon;
	}

	/**
	 * Une piece de kit part de l'appui vise et s'en eloigne. Au sol ou au plafond : vers la droite, vers la gauche si on est accroupi.
	 * Accroupi contre un mur : elle se colle dessus. Sur une piece de kit : elle continue dans le meme sens ; un troncon part du bout du precedent.
	 */
	private static String kit(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean accroupi) {
		boolean contre = face.getAxis().isHorizontal(), mural = contre && accroupi, miroir = false;
		int tour = mural ? face(face) : contre ? vers(face) : vers(accroupi ? regard.getCounterClockWise() : regard.getClockWise());
		BlockPos vise = pos.relative(face.getOpposite());
		if (mural) {
			Direction d = SENS[tour];
			miroir = !monde.getBlockState(pos.relative(d)).canBeReplaced() && monde.getBlockState(pos.relative(d.getOpposite())).canBeReplaced();
		} else if (monde.getBlockEntity(vise) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece().genre == Piece.Genre.KIT) {
			var v = e.donnee();
			tour = v.tour();
			miroir = v.miroir();
			mural = v.applique();
			if (v.piece().troncon() && piece.troncon()) {
				Direction d = miroir ? SENS[tour].getOpposite() : SENS[tour];
				boolean montant = v.piece() == Piece.TRONCON_MONTANT, plat = v.piece() == Piece.TRONCON_ARRIVEE || v.piece() == Piece.TRONCON_LINTEAU;
				pos = vise.relative(d, -Math.min(v.i(), v.piece().large - 1)).below(Math.min(v.j(), v.piece().haut - 1)).relative(d, montant ? 0 : v.piece().large).above(plat ? 0 : v.piece().haut);
			}
		}
		Direction d = miroir ? SENS[tour].getOpposite() : SENS[tour];
		int poses = 0, attendus = 0;
		for (int i = 0; i < piece.large; i++) for (int j = 0; j < piece.haut; j++) {
			if (Atelier.faire(piece, new int[] {i, j, mural ? 1 : 0}).isEmpty()) continue;
			attendus++;
			if (monde.getBlockState(pos.relative(d, i).above(j)).canBeReplaced()) poses++;
		}
		if (poses < attendus) return piece.nom + " : il faut " + piece.large + " de large et " + piece.haut + " de haut, libres.";
		for (int i = 0; i < piece.large; i++) for (int j = 0; j < piece.haut; j++) {
			if (Atelier.faire(piece, new int[] {i, j, mural ? 1 : 0}).isEmpty()) continue;
			BlockPos p = pos.relative(d, i).above(j);
			mettre(monde, p, piece, tour, m, mural ? 2 : 1, 0, i, j);
			if (miroir) monde.setBlock(p, monde.getBlockState(p).setValue(Voute.MIROIR, true), Block.UPDATE_ALL);
		}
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
		return libre(monde, pos, d, LARGEUR_MAX);
	}

	private static int libre(Level monde, BlockPos pos, Direction d, int max) {
		for (int n = 0; n < max; n++) if (!monde.getBlockState(pos.relative(d, n + 1)).canBeReplaced()) return n;
		return -1;
	}
}
