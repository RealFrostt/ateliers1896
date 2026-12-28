package fr.ateliers1896.pieces;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.forme.Toiles;
import fr.ateliers1896.forme.Voisinage;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Une piece a poser. Sa forme depend de ses voisines, ses matieres sont dans son entite. */
public class PieceBloc extends Block implements EntityBlock {
	private static final Map<List<Facette>, VoxelShape> VOLUMES = new ConcurrentHashMap<>();
	private static final Direction[] SENS = {Direction.EAST, Direction.SOUTH, Direction.WEST, Direction.NORTH};
	/** Numero de la finition dans les objets de cette piece : un outil qui ne connait que l'etat du bloc garde ainsi la bonne matiere. */
	public static final IntegerProperty FINITION = IntegerProperty.create("finition", 0, 31);
	public final Piece piece;

	public PieceBloc(Piece piece, Properties proprietes) {
		super(proprietes);
		this.piece = piece;
		registerDefaultState(defaultBlockState().setValue(Voute.TOUR, 0).setValue(Voute.MIROIR, false).setValue(FINITION, 0));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(Voute.TOUR, Voute.MIROIR, FINITION);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState etat) {
		return Lot2.leger(piece) && !etat.getValue(Voute.MIROIR) ? null : new PieceEntite(pos, etat);
	}

	/** Toutes les facons de poser passent par ici : a la main, Effortless Building, Axiom. */
	@Override
	public BlockState getStateForPlacement(BlockPlaceContext c) {
		return PieceObjet.etat(defaultBlockState(), c, piece);
	}

	@Override
	public void setPlacedBy(Level monde, BlockPos pos, BlockState etat, LivingEntity poseur, ItemStack pile) {
		if (monde.getBlockEntity(pos) instanceof PieceEntite e && pile.getItem() instanceof PieceObjet o && o.piece == piece) e.poser(o, monde, pos);
		if (!monde.isClientSide()) rafraichir(monde, pos);
	}

	/** Clic droit sur un rideau : tout le rideau s'ouvre ou se ferme. */
	@Override
	protected InteractionResult useItemOn(ItemStack pile, BlockState etat, Level monde, BlockPos pos, Player joueur, InteractionHand main, BlockHitResult touche) {
		if (Lot2.famille(piece) != Lot2.Famille.RIDEAU || piece == Piece.RIDEAU_FESTON || pile.getItem() instanceof PieceObjet || pile.is(fr.ateliers1896.Ateliers1896.EQUERRE)) return InteractionResult.PASS;
		return super.useItemOn(pile, etat, monde, pos, joueur, main, touche);
	}

	@Override
	protected InteractionResult useWithoutItem(BlockState etat, Level monde, BlockPos pos, Player joueur, BlockHitResult touche) {
		if (Lot2.famille(piece) != Lot2.Famille.RIDEAU || piece == Piece.RIDEAU_FESTON || !(monde.getBlockEntity(pos) instanceof PieceEntite e)) return InteractionResult.PASS;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		int f = Lot2.ferme(e.donnee()) ? 0 : 4;
		java.util.Set<BlockPos> vus = new java.util.HashSet<>(java.util.Set.of(pos));
		java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>(vus);
		while (!file.isEmpty() && vus.size() < 4096) {
			BlockPos p = file.poll();
			if (monde.getBlockEntity(p) instanceof PieceEntite w) w.tirer(f);
			for (Direction d : Direction.values()) {
				BlockPos q = p.relative(d);
				if (monde.getBlockState(q).getBlock() == this && monde.getBlockState(q).getValue(Voute.TOUR).equals(etat.getValue(Voute.TOUR)) && vus.add(q)) file.add(q);
			}
		}
		monde.playSound(null, pos, SoundEvents.WOOL_PLACE, SoundSource.BLOCKS, 1, f == 0 ? 0.9f : 0.7f);
		return InteractionResult.SUCCESS;
	}

	/** Donnees et matieres de la piece a cet endroit, ou null. */
	public static PieceEntite.Rendu rendu(BlockGetter vue, BlockPos p) {
		BlockState e = vue.getBlockState(p);
		if (!(e.getBlock() instanceof PieceBloc b)) return null;
		PieceEntite.Rendu r;
		if (vue instanceof Level || !(vue instanceof BlockAndTintGetter v)) r = vue.getBlockEntity(p) instanceof PieceEntite w && w.getRenderData() instanceof PieceEntite.Rendu q ? q : null;
		else r = v.getBlockEntityRenderData(p) instanceof PieceEntite.Rendu q ? q : null;
		return r != null ? r : PieceEntite.simple(e);
	}

	/** Les donnees d'une piece qu'on va repeindre ; un sol ordinaire les recoit a ce moment-la. */
	public static PieceEntite entite(Level monde, BlockPos p) {
		if (monde.getBlockEntity(p) instanceof PieceEntite e) return e;
		BlockState e = monde.getBlockState(p);
		if (!(e.getBlock() instanceof PieceBloc b) || !Lot2.leger(b.piece)) return null;
		monde.setBlock(p, e.setValue(Voute.MIROIR, true), UPDATE_CLIENTS);
		return monde.getBlockEntity(p) instanceof PieceEntite w ? w : null;
	}

	/** Regarde le monde par les entites, ou par leurs copies de rendu quand il y en a. */
	public static Voisinage.Monde monde(BlockGetter vue) {
		return new Voisinage.Monde() {
			@Override
			public Voisinage.Donnee lire(int x, int y, int z) {
				BlockPos p = new BlockPos(x, y, z);
				PieceEntite.Rendu r = rendu(vue, p);
				return r == null ? null : r.donnee();
			}

			@Override
			public int marche(int x, int y, int z) {
				BlockState e = vue.getBlockState(new BlockPos(x, y, z));
				if (!(e.getBlock() instanceof StairBlock) || e.getValue(StairBlock.HALF) != Half.BOTTOM) return -1;
				for (int s = 0; s < 4; s++) if (SENS[s] == e.getValue(StairBlock.FACING)) return s;
				return -1;
			}

			@Override
			public boolean plein(int x, int y, int z) {
				BlockPos p = new BlockPos(x, y, z);
				return vue.getBlockState(p).isSolidRender();
			}
		};
	}

	public static List<Facette> facettes(BlockGetter vue, BlockPos pos) {
		Voisinage.Site s = Voisinage.lire(monde(vue), pos.getX(), pos.getY(), pos.getZ());
		return s == null ? List.of() : s.facettes();
	}

	private static final VoxelShape TAPIS = Shapes.box(0, 0, 0, 1, 1 / 16.0, 1);

	private boolean tapis() {
		return piece == Piece.TAPIS || piece == Piece.TAPIS_MOTIF;
	}

	/** On passe a travers un rideau. */
	private boolean tissu() {
		return piece == Piece.RIDEAU || piece == Piece.RIDEAU_RETENU || piece == Piece.LAMBREQUIN;
	}

	private VoxelShape volume(BlockGetter monde, BlockPos pos) {
		List<Facette> f = facettes(monde, pos);
		if (VOLUMES.size() > 5000) VOLUMES.clear();
		return VOLUMES.computeIfAbsent(f, Volume::autour);
	}

	/** Boite donnee face au sud, tournee comme la piece. */
	private static VoxelShape boite(double x0, double y0, double z0, double x1, double y1, double z1, int tour) {
		for (int t = 0; t < tour; t++) {
			double a = x0, b = x1;
			x0 = 1 - z1;
			x1 = 1 - z0;
			z0 = a;
			z1 = b;
		}
		return Shapes.box(x0, y0, z0, x1, y1, z1);
	}

	/** Volume vise, pour les toiles. Le milieu d'un cadre ne se vise pas : on y accroche un tableau comme sur le mur nu. */
	private VoxelShape toile(BlockGetter monde, BlockPos pos) {
		Voisinage.Site s = Voisinage.lire(monde(monde), pos.getX(), pos.getY(), pos.getZ());
		if (s == null) return Shapes.block();
		int[] a = s.a();
		VoxelShape r = Shapes.empty();
		Lot2.Famille f = Lot2.famille(piece);
		List<double[]> l = f == null || piece.genre.plein() ? null : Lot2.volume(piece, a);
		if (l != null) {
			for (double[] b : l) r = Shapes.or(r, boite(b[0], b[1], b[2], b[3], b[4], b[5], s.tour()));
			return r;
		}
		switch (f == Lot2.Famille.CORNICHE ? Piece.CORNICHE_LEGERE : f == Lot2.Famille.CADRE ? Piece.CADRE_PERLES : f == Lot2.Famille.ARCHE ? Piece.ARCHE_CINTRE : piece) {
			case FENETRE_GOTHIQUE -> r = boite(0, 0, 0.36, 1, 1, 0.64, s.tour());
			case CORNICHE_LEGERE -> {
				// parois : est, sud, ouest, nord
				int[] t = {1, 2, 3, 0};
				for (int k = 0; k < 4; k++) {
					if ((a[0] >> k & 1) == 1) r = Shapes.or(r, boite(0, 0.125, 0, 1, 1, 0.4375, t[k]));
					if ((a[1] >> k & 1) == 1) r = Shapes.or(r, boite(0, 0.125, 0, 0.4375, 1, 0.4375, (k + 2) % 4));
				}
			}
			case CADRE_PERLES -> {
				if (a[0] == 0) r = Shapes.or(r, boite(0, 0, 0, 0.125, 1, 0.09, s.tour()));
				if (a[1] == 0) r = Shapes.or(r, boite(0.875, 0, 0, 1, 1, 0.09, s.tour()));
				if (a[2] == 0) r = Shapes.or(r, boite(0, 0.875, 0, 1, 1, 0.09, s.tour()));
				if (a[3] == 0) r = Shapes.or(r, boite(0, 0, 0, 1, 0.125, 0.09, s.tour()));
			}
			case ARCHE_CINTRE -> {
				for (double[] b : Toiles.grille(piece, a[0], a[1], a[2])) r = Shapes.or(r, boite(b[0], b[1], 0, b[2], b[3], 1, s.tour()));
			}
			default -> r = Shapes.block();
		}
		return r;
	}

	@Override
	protected VoxelShape getShape(BlockState etat, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (piece.genre.plein()) return Shapes.block();
		if (tapis()) return TAPIS;
		if (Toiles.est(piece)) return toile(monde, pos);
		VoxelShape v = volume(monde, pos);
		return v.isEmpty() ? Shapes.block() : v;
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState etat, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (piece == Piece.CADRE_PERLES || piece == Piece.CORNICHE_LEGERE) return Shapes.empty();
		Lot2.Famille f = Lot2.famille(piece);
		if (f == Lot2.Famille.CADRE || f == Lot2.Famille.ENTIER || f == Lot2.Famille.CORNICHE || f == Lot2.Famille.RIDEAU || f == Lot2.Famille.MIROIR) return Shapes.empty();
		if (Toiles.est(piece) && !piece.genre.plein()) return toile(monde, pos);
		return piece.genre.plein() ? Shapes.block() : tapis() ? TAPIS : tissu() ? Shapes.empty() : volume(monde, pos);
	}

	/** Un bloc ajoure n'assombrit pas ses voisins. */
	@Override
	protected float getShadeBrightness(BlockState etat, BlockGetter monde, BlockPos pos) {
		return piece.genre.plein() ? super.getShadeBrightness(etat, monde, pos) : 1;
	}

	@Override
	protected VoxelShape getOcclusionShape(BlockState etat) {
		return piece.genre.plein() ? Shapes.block() : Shapes.empty();
	}

	@Override
	public BlockState getAppearance(BlockState etat, BlockAndTintGetter vue, BlockPos pos, Direction cote, BlockState source, BlockPos posSource) {
		PieceEntite.Rendu r = rendu(vue, pos);
		return r != null ? r.matiere(0) : etat;
	}

	@Override
	protected void neighborChanged(BlockState etat, Level monde, BlockPos pos, Block source, Orientation sens, boolean piston) {
		super.neighborChanged(etat, monde, pos, source, sens, piston);
		if ((source instanceof PieceBloc w && Lot2.ensemble(w.piece, piece) || Lot2.famille(piece) == Lot2.Famille.RAMPANT || Lot2.rond(piece) && source != this) && !monde.isClientSide()) rafraichir(monde, pos);
	}

	/** Une forme peut dependre de pieces lointaines : redessine toute la rangee et toute la colonne. */
	public static void rafraichir(Level monde, BlockPos pos) {
		if (!(monde.getBlockState(pos).getBlock() instanceof PieceBloc b)) return;
		boolean loin = b.piece == Piece.DEMI_LUNE || b.piece == Piece.MEDAILLON || b.piece == Piece.COLONNE || b.piece == Piece.GOTHIQUE || b.piece == Piece.PILASTRE || b.piece == Piece.EPIS || b.piece == Piece.COLONNE_CARREE || b.piece == Piece.COLONNE_MURALE || b.piece == Piece.COLONNE_MURALE_CARREE || b.piece == Piece.NICHE || b.piece == Piece.VITRAIL_ROSACE || b.piece == Piece.TAPIS_MOTIF || b.piece == Piece.RIDEAU_RETENU;
		if (b.piece == Piece.FENETRE_GOTHIQUE || Lot2.mesure(b.piece)) mesurer(monde, pos, b);
		if (Lot2.famille(b.piece) == Lot2.Famille.RAMPANT) for (Direction d : Direction.Plane.HORIZONTAL) for (int h = -1; h < 2; h++) {
			// le palier se raccorde a la marche voisine
			BlockPos p = pos.relative(d).above(h);
			if (monde.getBlockState(p).getBlock() instanceof PieceBloc w && Lot2.famille(w.piece) == Lot2.Famille.RAMPANT) mesurer(monde, p, w);
		}
		if (Lot2.famille(b.piece) == Lot2.Famille.TAPIS) tapis(monde, pos, b);
		if (Lot2.famille(b.piece) == Lot2.Famille.COLONNE && monde.getBlockEntity(pos) instanceof PieceEntite e && e.donnee().large() > 0) verifier(monde, pos, e.donnee());
		if (!loin) return;
		for (Direction d : Direction.values()) for (int n = 1; n < 16; n++) {
			BlockPos p = pos.relative(d, n);
			BlockState e = monde.getBlockState(p);
			if (e.getBlock() != b) break;
			monde.sendBlockUpdated(p, e, e, UPDATE_CLIENTS);
		}
	}

	/** Une fenetre a change ici : remesure sa rangee et sa colonne. */
	private static void mesurer(Level monde, BlockPos pos, PieceBloc b) {
		mesurer(monde, pos);
		for (Direction d : Direction.values()) for (int n = 1; n < Toiles.LOIN; n++) {
			BlockPos p = pos.relative(d, n);
			if (!(monde.getBlockState(p).getBlock() instanceof PieceBloc w) || !Lot2.ensemble(w.piece, b.piece)) break;
			mesurer(monde, p);
		}
	}

	private static boolean quart(Level monde, BlockPos p, Piece piece, int large) {
		return monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null && e.donnee().piece() == piece && e.donnee().large() == large;
	}

	/** Accroupi a l'equerre : quatre colonnes en carre n'en font plus qu'une grosse, sur toute leur hauteur ; et l'inverse. */
	static String fusionner(Level monde, BlockPos pos, Voisinage.Donnee d) {
		if (d.large() > 0) {
			BlockPos c = angle(pos, d.large());
			for (int s = -1; s < 2; s += 2) for (int y = s < 0 ? -1 : 0; Math.abs(y) < 64 && quart(monde, c.above(y), d.piece(), 4); y += s) for (int q = 0; q < 4; q++) grossir(monde, c.offset(q % 2, y, q / 2), 0);
			return "Équerre : colonnes séparées.";
		}
		for (int q = 0; q < 4; q++) {
			BlockPos c = pos.offset(-(q % 2), 0, -(q / 2));
			if (!carre(monde, c, d.piece())) continue;
			while (carre(monde, c.below(), d.piece())) c = c.below();
			for (BlockPos p = c; carre(monde, p, d.piece()); p = p.above()) for (int k = 0; k < 4; k++) grossir(monde, p.offset(k % 2, 0, k / 2), 4 - k);
			return "Équerre : une seule grosse colonne. Accroupi encore : les séparer.";
		}
		return "Équerre, accroupi : quatre colonnes en carré fusionnent. Sans s'accroupir : chapiteau suivant.";
	}

	/** Coin nord-ouest du carre de ce quart. Quart 4 au nord-ouest, 3 au nord-est, 2 au sud-ouest, 1 au sud-est. */
	private static BlockPos angle(BlockPos pos, int large) {
		int k = 4 - large;
		return pos.offset(-(k % 2), 0, -(k / 2));
	}

	private static boolean carre(Level monde, BlockPos c, Piece p) {
		for (int k = 0; k < 4; k++) if (!quart(monde, c.offset(k % 2, 0, k / 2), p, 0)) return false;
		return true;
	}

	private static void grossir(Level monde, BlockPos p, int large) {
		if (monde.getBlockEntity(p) instanceof PieceEntite e) e.grossir(large);
	}

	/** Un quart retire : les autres redeviennent des colonnes simples. */
	private static void verifier(Level monde, BlockPos pos, Voisinage.Donnee d) {
		BlockPos c = angle(pos, d.large());
		for (int k = 0; k < 4; k++) if (!quart(monde, c.offset(k % 2, 0, k / 2), d.piece(), 4 - k)) {
			grossir(monde, pos, 0);
			return;
		}
	}

	/** Un tapis rectangulaire prend medaillon et coins ; une autre forme garde le champ seul. */
	private static void tapis(Level monde, BlockPos pos, PieceBloc b) {
		java.util.Set<BlockPos> vus = new java.util.HashSet<>(java.util.Set.of(pos));
		java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>(vus);
		int x0 = pos.getX(), x1 = x0, z0 = pos.getZ(), z1 = z0;
		while (!file.isEmpty() && vus.size() < 4096) {
			BlockPos p = file.poll();
			x0 = Math.min(x0, p.getX());
			x1 = Math.max(x1, p.getX());
			z0 = Math.min(z0, p.getZ());
			z1 = Math.max(z1, p.getZ());
			for (Direction d : Direction.Plane.HORIZONTAL) {
				BlockPos q = p.relative(d);
				if (monde.getBlockState(q).getBlock() == b && vus.add(q)) file.add(q);
			}
		}
		int l = x1 - x0 + 1, h = z1 - z0 + 1;
		boolean rect = file.isEmpty() && vus.size() == l * h && l < 63 && h < 63;
		for (BlockPos p : vus) if (monde.getBlockEntity(p) instanceof PieceEntite e) e.mesurer(rect ? new int[] {l, p.getX() - x0, h, p.getZ() - z0} : new int[] {0, 1, 0, 0});
		if (Lot2.rond(b.piece)) entourer(monde, vus);
	}

	/** Glisse un sol sous tout le tapis rond vise. */
	static boolean glisser(Level monde, BlockPos pos, PieceObjet sol) {
		if (!(monde.getBlockState(pos).getBlock() instanceof PieceBloc b) || !Lot2.rond(b.piece) || !Lot2.sousTapis(sol.piece)) return false;
		if (monde.isClientSide()) return true;
		java.util.Set<BlockPos> vus = new java.util.HashSet<>(java.util.Set.of(pos));
		java.util.ArrayDeque<BlockPos> file = new java.util.ArrayDeque<>(vus);
		while (!file.isEmpty() && vus.size() < 4096) {
			BlockPos p = file.poll();
			if (monde.getBlockEntity(p) instanceof PieceEntite e) e.glisser(sol.piece, sol.matieres());
			for (Direction d : Direction.Plane.HORIZONTAL) if (monde.getBlockState(p.relative(d)).getBlock() == b && vus.add(p.relative(d))) file.add(p.relative(d));
		}
		return true;
	}

	/** Autour d'un tapis rond, le sol voisin le plus present continue : ses matieres, et son motif si c'est un sol du mod. */
	private static void entourer(Level monde, java.util.Set<BlockPos> vus) {
		Map<PieceEntite.Rendu, Integer> n = new java.util.HashMap<>();
		Map<BlockState, PieceEntite.Rendu> blocs = new java.util.HashMap<>();
		for (BlockPos p : vus) for (Direction d : Direction.Plane.HORIZONTAL) {
			BlockPos q = p.relative(d);
			if (vus.contains(q)) continue;
			BlockState e = monde.getBlockState(q);
			PieceEntite.Rendu r = rendu(monde, q);
			if (r != null ? !Lot2.sousTapis(r.donnee().piece()) : !PieceObjet.matiere(monde, q, e)) continue;
			if (r == null) r = blocs.computeIfAbsent(e, k -> new PieceEntite.Rendu(null, new BlockState[] {k, k, k, k}));
			else if (monde.getBlockEntity(q) != null) {
				// un sol repeint : compare par ses matieres, pas par bloc
				PieceEntite.Rendu v = r;
				r = n.keySet().stream().filter(o -> o.donnee() != null && o.donnee().piece() == v.donnee().piece() && java.util.Arrays.equals(o.matieres(), v.matieres())).findFirst().orElse(v);
			}
			n.merge(r, 1, Integer::sum);
		}
		PieceEntite.Rendu r = n.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse(null);
		if (r != null) for (BlockPos p : vus) if (monde.getBlockEntity(p) instanceof PieceEntite e) e.entourer(r.donnee() == null ? null : r.donnee().piece(), r.matieres());
	}

	private static void mesurer(Level monde, BlockPos p) {
		if (monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee() != null) e.mesurer(Toiles.mesurer(monde(monde), e.donnee(), p.getX(), p.getY(), p.getZ()));
	}

	/** Clic du milieu : l'objet de cette piece dans la matiere la plus proche. */
	@Override
	protected ItemStack getCloneItemStack(LevelReader monde, BlockPos pos, BlockState etat, boolean donnees) {
		PieceObjet choix = null;
		int note = -1;
		PieceEntite.Rendu e = rendu(monde, pos);
		if (e != null) for (PieceObjet o : PieceObjet.TOUS) {
			if (o.piece != piece) continue;
			int n = (o.incline == e.donnee().pente() ? 1 : 0) + (piece.variantes() > 1 && o.variante == Math.floorMod(e.donnee().i(), piece.variantes()) ? 20 : 0);
			BlockState[] a = o.matieres(), b = e.matieres();
			for (int i = 0; i < 3; i++) if (a[i].equals(b[i])) n += i == 0 ? 8 : 2;
			if (n > note) {
				note = n;
				choix = o;
			}
		}
		return choix == null ? ItemStack.EMPTY : new ItemStack(choix);
	}

	@Override
	protected BlockState rotate(BlockState etat, Rotation tour) {
		int t = switch (tour) {
			case NONE -> 0;
			case CLOCKWISE_90 -> 1;
			case CLOCKWISE_180 -> 2;
			case COUNTERCLOCKWISE_90 -> 3;
		};
		return etat.setValue(Voute.TOUR, (etat.getValue(Voute.TOUR) + t) % 4);
	}

	@Override
	protected BlockState mirror(BlockState etat, Mirror miroir) {
		if (miroir == Mirror.NONE) return etat;
		// pour les toiles, le miroir de l'etat veut dire : contre un mur
		if (Toiles.est(piece)) return etat.setValue(Voute.TOUR, Math.floorMod(-etat.getValue(Voute.TOUR) + (miroir == Mirror.FRONT_BACK ? 0 : 2) , 4));
		int t = -etat.getValue(Voute.TOUR) + (miroir == Mirror.LEFT_RIGHT ? 2 : 0);
		return etat.cycle(Voute.MIROIR).setValue(Voute.TOUR, Math.floorMod(t, 4));
	}
}
