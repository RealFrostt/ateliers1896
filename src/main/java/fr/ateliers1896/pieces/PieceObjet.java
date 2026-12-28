package fr.ateliers1896.pieces;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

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
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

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
		// un sol pose sur un tapis rond passe dessous ; accroupi, il se pose dessus
		if ((contexte.getPlayer() == null || !contexte.getPlayer().isShiftKeyDown()) && contexte.getClickedFace() == Direction.UP && PieceBloc.glisser(contexte.getLevel(), contexte.getClickedPos(), this)) {
			if (!contexte.getLevel().isClientSide() && contexte.getPlayer() != null) contexte.getPlayer().displayClientMessage(Component.literal(piece.nom + " : glissé sous le tapis rond."), true);
			return InteractionResult.SUCCESS;
		}
		InteractionResult sol = dansLeSol(contexte);
		if (sol != null) return sol;
		if (simple(contexte.getPlayer())) return super.useOn(contexte);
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

	/** Tapis en bloc : accroupi, il prend la place du sol vise ; un tapis rond deja pose s'agrandit du cote vise, en prenant aussi la place du sol. */
	private InteractionResult dansLeSol(UseOnContext c) {
		if (Lot2.famille(piece) != Lot2.Famille.TAPIS || !piece.genre.plein() || c.getClickedFace() != Direction.UP) return null;
		Level monde = c.getLevel();
		Player joueur = c.getPlayer();
		BlockPos v = c.getClickedPos();
		List<BlockPos> cibles = new ArrayList<>();
		if (Lot2.rond(piece) && monde.getBlockState(v).getBlock() == getBlock() && monde.getBlockEntity(v) instanceof PieceEntite e && e.donnee().large() > 0) {
			// le rond grandit d'un bloc dans les deux sens, vers le coin vise
			int l = e.donnee().large(), h = e.donnee().coupes(), x0 = v.getX() - e.donnee().i(), z0 = v.getZ() - e.donnee().j(), x1 = x0 + l - 1, z1 = z0 + h - 1;
			if (l <= h) {
				if (c.getClickLocation().x < x0 + l / 2.0) x0--;
				else x1++;
			}
			if (h <= l) {
				if (c.getClickLocation().z < z0 + h / 2.0) z0--;
				else z1++;
			}
			for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) {
				BlockPos p = new BlockPos(x, v.getY(), z);
				if (monde.getBlockState(p).getBlock() == getBlock()) continue;
				if (!monde.getBlockState(p).canBeReplaced() && !remplacable(monde, p)) {
					if (joueur != null && !monde.isClientSide()) joueur.displayClientMessage(Component.literal("Tapis rond : pas la place de l'agrandir de ce côté."), true);
					return InteractionResult.FAIL;
				}
				cibles.add(p);
			}
		} else if (joueur != null && joueur.isShiftKeyDown() && remplacable(monde, v)) cibles.add(v);
		if (cibles.isEmpty()) return null;
		boolean libre = joueur == null || joueur.getAbilities().instabuild;
		if (!libre && c.getItemInHand().getCount() < cibles.size()) {
			if (!monde.isClientSide()) joueur.displayClientMessage(Component.literal("Tapis rond : il faut " + cibles.size() + " blocs pour l'agrandir."), true);
			return InteractionResult.FAIL;
		}
		if (joueur != null) for (BlockPos p : cibles) if (!joueur.mayUseItemAt(p, c.getClickedFace(), c.getItemInHand())) return InteractionResult.FAIL;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		for (BlockPos p : cibles) {
			BlockState avant = monde.getBlockState(p);
			if (!libre && !avant.isAir()) Block.dropResources(avant, monde, p, monde.getBlockEntity(p));
			monde.setBlock(p, getBlock().defaultBlockState().setValue(PieceBloc.FINITION, finition()), Block.UPDATE_ALL);
			getBlock().setPlacedBy(monde, p, monde.getBlockState(p), joueur, c.getItemInHand());
		}
		if (!libre) c.getItemInHand().shrink(cibles.size());
		monde.playSound(null, cibles.get(0), SoundType.WOOL.getPlaceSound(), SoundSource.BLOCKS, 1, 0.8f);
		return InteractionResult.SUCCESS;
	}

	private static boolean remplacable(Level monde, BlockPos p) {
		PieceEntite.Rendu r = PieceBloc.rendu(monde, p);
		BlockState e = monde.getBlockState(p);
		return e.getDestroySpeed(monde, p) >= 0 && (r != null ? Lot2.sousTapis(r.donnee().piece()) || Lot2.famille(r.donnee().piece()) == Lot2.Famille.TAPIS && r.donnee().piece().genre.plein() : matiere(monde, p, e));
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

	/** Orientation d'une toile posee a la main : tour, et 1 si elle est contre un mur. */
	private static int[] sens(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece) {
		boolean contre = face.getAxis().isHorizontal() && matiere(monde, pos.relative(face.getOpposite()), monde.getBlockState(pos.relative(face.getOpposite())));
		Lot2.Famille f = Lot2.famille(piece);
		PieceEntite voisine = null;
		for (Direction d : Direction.values()) if (monde.getBlockEntity(pos.relative(d)) instanceof PieceEntite e && e.donnee() != null && (f == null ? e.donnee().piece() == piece : Lot2.ensemble(e.donnee().piece(), piece))) {
			// la voisine doit etre dans le meme plan
			boolean plan = d.getAxis().isVertical() || SENS[e.donnee().tour()].getAxis() == d.getAxis();
			if (plan || voisine == null && f == Lot2.Famille.CORNICHE) voisine = e;
		}
		int large = regard.getAxis() == Direction.Axis.Z ? 0 : 1;
		if (f == null) return switch (piece) {
			case SOL_HONGRIE -> new int[2];
			case CORNICHE_LEGERE -> new int[] {face(regard.getOpposite()), 0};
			case CADRE_PERLES -> new int[] {murale(monde, pos, face, regard, piece, contre, voisine), 0};
			default -> new int[] {voisine != null && piece == Piece.FENETRE_GOTHIQUE ? voisine.donnee().tour() : large, 0};
		};
		return switch (f) {
			case CORNICHE -> new int[] {face(regard.getOpposite()), 0};
			case CADRE, ENTIER, MIROIR, ECHELLE, ATRE, RAMPANT -> new int[] {murale(monde, pos, face, regard, piece, contre, voisine), 0};
			case BIBLIO -> new int[] {voisine != null ? voisine.donnee().tour() : face(regard.getOpposite()), 0};
			case RIDEAU, PLAT, COLONNE -> contre ? new int[] {face(face), 1} : voisine != null ? new int[] {voisine.donnee().tour(), Lot2.mur(voisine.donnee()) ? 1 : 0} : new int[] {f == Lot2.Famille.COLONNE ? 0 : large, 0};
			case BALUSTRADE, ARCHE -> new int[] {large, 0};
			default -> new int[2];
		};
	}

	/** Contre le mur vise ; sinon dans le prolongement d'une piece semblable ; sinon contre le mur qui est devant soi, ou a cote. */
	private static int murale(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, boolean contre, PieceEntite voisine) {
		if (contre) return face(face);
		if (voisine != null) return voisine.donnee().tour();
		if (!matiere(monde, pos.relative(regard), monde.getBlockState(pos.relative(regard)))) for (Direction d : Direction.Plane.HORIZONTAL) if (matiere(monde, pos.relative(d), monde.getBlockState(pos.relative(d)))) return face(d.getOpposite());
		return face(regard.getOpposite());
	}

	/** Etat de bloc a poser, sans rien changer au monde. */
	static BlockState etat(BlockState base, BlockPlaceContext c, Piece piece) {
		Level monde = c.getLevel();
		Direction face = c.replacingClickedOnBlock() ? Direction.UP : c.getClickedFace(), regard = c.getHorizontalDirection();
		int n = c.getItemInHand().getItem() instanceof PieceObjet o && o.piece == piece ? o.finition() : 0;
		int[] s = Toiles.est(piece) ? sens(monde, c.getClickedPos(), face, regard, piece) : new int[] {switch (piece.genre) {
			case SOL, FRISE -> 0;
			default -> face(regard.getOpposite());
		}, 0};
		return base.setValue(Voute.TOUR, s[0]).setValue(Voute.MIROIR, s[1] == 1).setValue(PieceBloc.FINITION, n);
	}

	static final BlockState[] SECOURS = {Blocks.OAK_PLANKS.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), Blocks.OAK_PLANKS.defaultBlockState(), Blocks.GLASS.defaultBlockState()};
	private static final Map<Piece, List<List<String>>> FINITIONS = new ConcurrentHashMap<>();

	private static List<List<String>> finitions(Piece p) {
		return FINITIONS.computeIfAbsent(p, k -> TOUS.stream().filter(o -> o.piece == p).map(o -> List.of(o.noms)).distinct().limit(32).toList());
	}

	/** Numero de la finition de cet objet, ecrit dans l'etat du bloc. */
	private int finition() {
		return Math.max(0, finitions(piece).indexOf(List.of(noms)));
	}

	private static final Map<Integer, BlockState[]> FINIES = new ConcurrentHashMap<>();

	/** Matieres d'une finition. Lu a chaque bloc dessine : garde en memoire. Ne pas modifier le tableau. */
	static BlockState[] finition(Piece p, int n) {
		BlockState[] r = FINIES.get(p.ordinal() * 32 + n);
		if (r == null) {
			r = chercher(p, n);
			if (r != SECOURS) FINIES.put(p.ordinal() * 32 + n, r);
		}
		return r;
	}

	private static BlockState[] chercher(Piece p, int n) {
		List<List<String>> l = finitions(p);
		if (l.isEmpty()) return SECOURS;
		return l.get(Math.min(n, l.size() - 1)).stream().map(x -> BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(x)).defaultBlockState()).toArray(BlockState[]::new);
	}

	/** Pose bloc par bloc, comme n'importe quel bloc du jeu : le client la montre tout de suite. Les arches et le remplissage d'une ouverture restent a part. */
	private boolean simple(Player joueur) {
		if (!Toiles.est(piece) || piece == Piece.ARCHE_CINTRE || Lot2.famille(piece) == Lot2.Famille.ARCHE) return false;
		return joueur == null || !joueur.isShiftKeyDown() || piece != Piece.FENETRE_GOTHIQUE && Lot2.famille(piece) != Lot2.Famille.RIDEAU;
	}

	/** Clic sur le plat d'une piece semblable : on la prolonge du cote vise, au lieu de poser devant elle. */
	@Override
	public BlockPlaceContext updatePlacementContext(BlockPlaceContext c) {
		if (!simple(c.getPlayer()) || c.replacingClickedOnBlock() || piece.genre.plein() && !piece.id.startsWith("tapis_rond_")) return c;
		Level monde = c.getLevel();
		Direction f = c.getClickedFace();
		BlockPos v = c.getClickedPos().relative(f.getOpposite());
		if (!(monde.getBlockEntity(v) instanceof PieceEntite e) || e.donnee() == null || !(Lot2.famille(piece) == null ? e.donnee().piece() == piece : Lot2.ensemble(e.donnee().piece(), piece))) return c;
		boolean sol = Lot2.famille(piece) == Lot2.Famille.TAPIS;
		Lot2.Famille q = Lot2.famille(piece);
		if (q == Lot2.Famille.COLONNE) return ColonneObjet.monter(c, p -> monde.getBlockEntity(p) instanceof PieceEntite w && w.donnee() != null && Lot2.famille(w.donnee().piece()) == Lot2.Famille.COLONNE);
		if (q == Lot2.Famille.TETE || q == Lot2.Famille.POTEAU || q == Lot2.Famille.BALUSTRADE) return c;
		Direction droite = SENS[e.donnee().tour()];
		if (sol ? f != Direction.UP : f.getAxis().isVertical() || f.getAxis() == droite.getAxis()) return c;
		Vec3 h = c.getClickLocation().subtract(Vec3.atCenterOf(v));
		Direction a = sol ? Direction.EAST : droite, b = sol ? Direction.SOUTH : Direction.UP;
		double x = h.x * a.getStepX() + h.z * a.getStepZ(), y = sol ? h.z : h.y;
		Direction da = x >= 0 ? a : a.getOpposite(), db = y >= 0 ? b : b.getOpposite();
		Direction[] ordre = Math.abs(x) >= Math.abs(y) ? new Direction[] {da, db, db.getOpposite(), da.getOpposite()} : new Direction[] {db, da, da.getOpposite(), db.getOpposite()};
		for (Direction d : ordre) if (monde.getBlockState(v.relative(d)).canBeReplaced()) return BlockPlaceContext.at(c, v.relative(d), d);
		return c;
	}

	/** Pose par le programme : essais, arches, remplissage d'une ouverture par un rideau. */
	private static String lot2(Level monde, BlockPos pos, Direction face, Direction regard, Piece piece, BlockState[] m, boolean accroupi, int variante) {
		if (Lot2.famille(piece) == Lot2.Famille.ARCHE) return arche(monde, pos, regard, piece, m);
		int[] s = sens(monde, pos, face, regard, piece);
		if (Lot2.famille(piece) == Lot2.Famille.RIDEAU && accroupi && s[1] == 0) {
			Direction d = SENS[s[0]];
			int o = OUVERTURE_MAX, g = libre(monde, pos, d.getOpposite(), o), r = libre(monde, pos, d, o), h = libre(monde, pos, Direction.UP, o), b = libre(monde, pos, Direction.DOWN, o);
			if (g < 0 || r < 0 || h < 0 || b < 0) return piece.nom + " : pour remplir d'un coup, l'ouverture doit être fermée des quatre côtés.";
			for (int y = piece == Piece.RIDEAU_FESTON ? h : -b; y <= h; y++) for (int x = -g; x <= r; x++) {
				BlockPos p = pos.relative(d, x).above(y);
				if (monde.getBlockState(p).canBeReplaced()) mettre(monde, p, piece, s[0], m, 1, 0, 0, 0);
			}
			return null;
		}
		mettre(monde, pos, piece, s[0], m, s[1] == 1 ? 2 : 1, 0, piece.variantes() > 1 ? variante : 0, 0);
		return null;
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

	private static int numero(Piece piece, BlockState[] m) {
		return Math.max(0, finitions(piece).indexOf(java.util.Arrays.stream(m).map(x -> BuiltInRegistries.BLOCK.getKey(x.getBlock()).getPath()).toList()));
	}

	private static void mettre(Level monde, BlockPos pos, Piece piece, int tour, BlockState[] m, int cotes, int large, int i, int j) {
		boolean repeint = Lot2.leger(piece) && !java.util.Arrays.equals(m, finition(piece, numero(piece, m)));
		monde.setBlock(pos, Ateliers1896.PIECES.get(piece).defaultBlockState().setValue(Voute.TOUR, tour).setValue(Voute.MIROIR, repeint || Lot2.murale(piece) && cotes == 2).setValue(PieceBloc.FINITION, numero(piece, m)), Block.UPDATE_ALL);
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
