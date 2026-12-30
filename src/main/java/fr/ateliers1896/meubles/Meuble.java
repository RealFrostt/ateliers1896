package fr.ateliers1896.meubles;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import fr.ateliers1896.blocs.Banc;
import fr.ateliers1896.blocs.Volumes;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Un meuble : la case 0 porte tout le dessin, les autres ne servent qu'a la collision. */
public class Meuble extends Block implements EntityBlock {
	public static final EnumProperty<Direction> FACE = BlockStateProperties.HORIZONTAL_FACING;
	public static final EnumProperty<Banc.Place> PLACE = Banc.PLACE;
	public static final BooleanProperty TEINT = BooleanProperty.create("teint");
	/** Decale d'un demi-bloc sur le cote : un bureau de deux blocs se centre sur un seul, une chaise se met a cheval sur deux. */
	public static final BooleanProperty CENTRE = BooleanProperty.create("centre");
	private static final IntegerProperty[] PARTIES = new IntegerProperty[16];
	private static Meubles.Desc enCours;

	public final Meubles.Desc desc;
	private final IntegerProperty partie;
	private final Volumes volumes;
	private final Map<BlockState, VoxelShape> formes = new HashMap<>();
	private final Map<Banc.Place, List<Meubles.Modele>> places = new java.util.concurrent.ConcurrentHashMap<>();

	private Meuble(Properties proprietes, Meubles.Desc d) {
		super(proprietes);
		desc = d;
		partie = partie(d);
		volumes = new Volumes(d.volumes);
		BlockState e = defaultBlockState().setValue(FACE, Direction.NORTH).setValue(TEINT, false).setValue(CENTRE, false);
		if (d.place()) e = e.setValue(PLACE, Banc.Place.SEUL);
		if (partie != null) e = e.setValue(partie, 0);
		registerDefaultState(e);
	}

	/** Le jeu demande les proprietes avant la fin de la construction : on lui passe la description par ici. */
	public static Meuble creer(Properties p, Meubles.Desc d) {
		enCours = d;
		return new Meuble(p, d);
	}

	private static IntegerProperty partie(Meubles.Desc d) {
		int n = Math.max(d.cases.length, d.ancien);
		if (n < 2) return null;
		if (PARTIES[n] == null) PARTIES[n] = IntegerProperty.create("partie", 0, n - 1);
		return PARTIES[n];
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(FACE, TEINT, CENTRE);
		if (enCours.place()) liste.add(PLACE);
		if (partie(enCours) != null) liste.add(partie(enCours));
	}

	/** Une pile n'eclaire que par sa lampe. */
	public static int lumiere(Meubles.Desc d, BlockState e) {
		if (!d.pile()) return d.lumiere;
		String p = e.getValue(PLACE).getSerializedName();
		return p.equals("seul") || p.equals(d.lampe()) ? d.lumiere : 0;
	}

	/** Quarts de tour horaires depuis le nord. */
	public static int tour(BlockState e) {
		return switch (e.getValue(FACE)) {
			case EAST -> 1;
			case SOUTH -> 2;
			case WEST -> 3;
			default -> 0;
		};
	}

	private static BlockPos tourner(int[] c, int t) {
		int x = c[0], z = c[2];
		for (int i = 0; i < t; i++) {
			int n = -z;
			z = x;
			x = n;
		}
		return new BlockPos(x, c[1], z);
	}

	public int partie(BlockState e) {
		return partie == null ? 0 : e.getValue(partie);
	}

	/** Case d'une ancienne version du meuble, plus haute : vide, elle laisse la place. */
	private boolean perimee(BlockState e) {
		return partie(e) >= desc.cases.length;
	}

	@Override
	protected boolean canBeReplaced(BlockState e, BlockPlaceContext c) {
		return perimee(e) || super.canBeReplaced(e, c);
	}

	/** Case qui porte le dessin. */
	public BlockPos base(BlockState e, BlockPos pos) {
		if (perimee(e)) return pos;
		return pos.subtract(tourner(desc.cases[partie(e)], tour(e)));
	}

	private boolean mien(BlockState e, BlockState modele) {
		return e.is(this) && e.getValue(FACE) == modele.getValue(FACE);
	}

	@Override
	protected VoxelShape getShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (perimee(e)) return Shapes.empty();
		VoxelShape v = forme(e);
		if (desc.pose == 0) return v;
		float[] d = decalage(monde, pos);
		return v.move(d[0], d[1], d[2]);
	}

	private VoxelShape forme(BlockState e) {
		synchronized (formes) {
			return formes.computeIfAbsent(e, k -> {
				VoxelShape v = desc.mou == 1 && !desc.sorte.equals("mur") ? Shapes.box(1 / 16., 0, 1 / 16., 15 / 16., desc.id.startsWith("feuilles") ? 1 / 16. : 14 / 16., 15 / 16.) : volumes.lire(desc.pile() ? k.getValue(PLACE).getSerializedName() : "p" + partie(k), tour(k));
				Direction d = k.getValue(FACE).getCounterClockWise();
				if (!k.getValue(CENTRE)) return v;
				Direction f = k.getValue(FACE).getOpposite();
				return v.move((d.getStepX() + f.getStepX() * desc.quatre) / 2., 0, (d.getStepZ() + f.getStepZ() * desc.quatre) / 2.);
			});
		}
	}

	/** Place exacte d'un petit objet : il descend sur un meuble bas, et avance devant le gradin d'un bureau. */
	public float[] decalage(BlockGetter monde, BlockPos pos) {
		if (desc.pose == 0) return new float[3];
		BlockPos p = pos.below();
		BlockState e = monde.getBlockState(p);
		while (e.getBlock() instanceof Meuble v && v.desc.pose == 1) {
			p = p.below();
			e = monde.getBlockState(p);
		}
		float a = e.getBlock() instanceof Meuble v ? v.desc.avance / 16 : 0;
		Direction d = a == 0 ? Direction.NORTH : e.getValue(FACE);
		return new float[] {d.getStepX() * a, descente(monde, pos), d.getStepZ() * a};
	}

	/** Un petit objet descend sur un meuble bas, un bouquet dans le vase du dessous. */
	public float descente(BlockGetter monde, BlockPos pos) {
		if (desc.pose == 0 || !(monde.getBlockState(pos.below()).getBlock() instanceof Meuble v)) return 0;
		float h = desc.fleurs == 1 && v.desc.vase > 0 ? v.desc.vase : v.desc.dessus;
		if (h == 0) return v.desc.pose == 1 ? v.descente(monde, pos.below()) : 0;
		return h / 16 - 1 + (v.desc.pose == 1 ? v.descente(monde, pos.below()) : 0);
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (desc.mou > 0) return Shapes.empty();
		return getShape(e, monde, pos, contexte);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext c) {
		Direction f = desc.sorte.equals("mur") && c.getClickedFace().getAxis().isHorizontal() ? c.getClickedFace() : c.getHorizontalDirection().getOpposite();
		BlockState e = defaultBlockState().setValue(FACE, f);
		Level monde = c.getLevel();
		BlockPos pos = c.getClickedPos();
		e = e.setValue(FACE, aligner(monde, pos, f));
		if (desc.pile()) {
			BlockState v = dessous(monde, pos);
			if (v != null) e = e.setValue(CENTRE, v.getValue(CENTRE));
			return raccorder(e, monde, pos);
		}
		// la case visee, ou une autre case du bas si le meuble ne tient pas
		for (int i = 0; i < desc.cases.length; i++) {
			if (desc.cases[i][1] != 0) continue;
			BlockPos b = pos.subtract(tourner(desc.cases[i], tour(e)));
			boolean libre = true;
			for (int[] k : desc.cases) {
				BlockPos p = b.offset(tourner(k, tour(e)));
				libre &= p.equals(pos) || monde.isInWorldBounds(p) && monde.getBlockState(p).canBeReplaced();
			}
			if (libre) {
				e = partie == null ? e : e.setValue(partie, i);
				if (desc.joint == 1) for (Direction s : new Direction[] {e.getValue(FACE).getClockWise(), e.getValue(FACE).getCounterClockWise()}) {
					BlockState v = monde.getBlockState(pos.relative(s));
					if (mien(v, e)) e = e.setValue(CENTRE, v.getValue(CENTRE));
				}
				return raccorder(e, monde, pos);
			}
		}
		if (c.getPlayer() != null && !monde.isClientSide()) c.getPlayer().displayClientMessage(Component.literal("Pas assez de place pour ce meuble."), true);
		return null;
	}

	/** Le meme luminaire juste au-dessous ou au-dessus, ou null. */
	private BlockState dessous(BlockGetter monde, BlockPos pos) {
		BlockState v = monde.getBlockState(pos.below());
		if (!v.is(this)) v = monde.getBlockState(pos.above());
		return v.is(this) ? v : null;
	}

	/** A cote du meme meuble, on prend son sens : la rangee continue meme si l'on regarde d'ailleurs. */
	private Direction aligner(Level monde, BlockPos pos, Direction f) {
		if (desc.pile()) return dessous(monde, pos) instanceof BlockState v ? v.getValue(FACE) : f;
		if (desc.joint == 0) return f;
		for (Direction s : new Direction[] {f.getClockWise(), f.getCounterClockWise(), f, f.getOpposite()}) {
			BlockState v = monde.getBlockState(pos.relative(s));
			if (v.is(this) && v.getValue(FACE).getAxis() != s.getAxis()) return v.getValue(FACE);
		}
		// une table seule tourne pour suivre la nouvelle
		if (desc.id.equals("table_ronde")) for (Direction s : Direction.Plane.HORIZONTAL) {
			BlockState v = monde.getBlockState(pos.relative(s));
			if (v.is(this) && v.getValue(PLACE) == Banc.Place.SEUL) return s.getClockWise();
		}
		return f;
	}

	@Override
	public void setPlacedBy(Level monde, BlockPos pos, BlockState e, LivingEntity qui, ItemStack pile) {
		if (!monde.isClientSide() && desc.id.equals("table_ronde")) for (Direction s : new Direction[] {e.getValue(FACE).getClockWise(), e.getValue(FACE).getCounterClockWise()}) {
			BlockPos p = pos.relative(s);
			BlockState v = monde.getBlockState(p);
			if (v.is(this) && !mien(v, e) && v.getValue(PLACE) == Banc.Place.SEUL) {
				monde.setBlock(p, raccorder(v.setValue(FACE, e.getValue(FACE)).setValue(CENTRE, e.getValue(CENTRE)), monde, p), Block.UPDATE_ALL);
				monde.setBlock(pos, raccorder(monde.getBlockState(pos), monde, pos), Block.UPDATE_ALL);
			}
		}
		completer(monde, pos, e);
		// un ensemble qui grandit garde ses couleurs
		if (monde.isClientSide() || !desc.place()) return;
		BlockPos b = base(e, pos);
		Direction g = desc.pile() ? Direction.UP : e.getValue(FACE).getClockWise();
		for (Direction s : new Direction[] {g, g.getOpposite()}) if (mien(monde.getBlockState(b.relative(s)), e) && monde.getBlockEntity(b.relative(s)) instanceof MeubleEntite v) {
			for (int i = 0; i < desc.matieres.length; i++) if (v.teinte(i) >= 0) teindre(monde, b, i, v.teinte(i));
			return;
		}
	}

	/** Pose les autres cases. */
	public void completer(Level monde, BlockPos pos, BlockState e) {
		if (monde.isClientSide() || partie == null) return;
		BlockPos b = base(e, pos);
		for (int i = 0; i < desc.cases.length; i++) {
			BlockPos p = b.offset(tourner(desc.cases[i], tour(e)));
			if (!p.equals(pos)) monde.setBlock(p, e.setValue(partie, i), Block.UPDATE_ALL);
		}
	}

	@Override
	public BlockState playerWillDestroy(Level monde, BlockPos pos, BlockState e, Player joueur) {
		if (!monde.isClientSide() && partie != null) {
			BlockPos b = base(e, pos);
			for (int i = 0; i < desc.cases.length; i++) {
				BlockPos p = b.offset(tourner(desc.cases[i], tour(e)));
				BlockState q = monde.getBlockState(p);
				if (!p.equals(pos) && mien(q, e) && partie(q) == i) monde.setBlock(p, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
			}
		}
		return super.playerWillDestroy(monde, pos, e, joueur);
	}

	@Override
	protected BlockState updateShape(BlockState e, LevelReader monde, ScheduledTickAccess horloge, BlockPos pos, Direction cote, BlockPos voisinPos, BlockState voisin, RandomSource hasard) {
		// une case de collision ne reste pas sans son meuble : verifie apres coup, pour laisser un outil finir sa pose
		if (partie(e) != 0) horloge.scheduleTick(pos, this, 4);
		return raccorder(e, monde, pos);
	}

	@Override
	protected void tick(BlockState e, ServerLevel monde, BlockPos pos, RandomSource hasard) {
		if (partie(e) == 0) return;
		if (perimee(e)) {
			monde.removeBlock(pos, false);
			return;
		}
		BlockPos b = base(e, pos);
		if (monde.isLoaded(b) && (!mien(monde.getBlockState(b), e) || partie(monde.getBlockState(b)) != 0)) monde.removeBlock(pos, false);
	}

	/** Les bouts restent aux deux extremites de la rangee. */
	private BlockState raccorder(BlockState e, LevelReader monde, BlockPos pos) {
		if (!desc.place() || perimee(e)) return e;
		if (desc.pile()) {
			BlockState h = monde.getBlockState(pos.above()), b = monde.getBlockState(pos.below());
			return place(e, mien(h, e) && h.getValue(CENTRE) == e.getValue(CENTRE), mien(b, e) && b.getValue(CENTRE) == e.getValue(CENTRE));
		}
		// chaque case regarde les deux modules d'a cote, a la case de sol du meuble
		BlockPos b = base(e, pos);
		Direction g = e.getValue(FACE).getClockWise();
		return place(e, voisin(monde, b.relative(g), e), voisin(monde, b.relative(g.getOpposite()), e));
	}

	private static BlockState place(BlockState e, boolean g, boolean d) {
		return e.setValue(PLACE, g ? d ? Banc.Place.MILIEU : Banc.Place.DROITE : d ? Banc.Place.GAUCHE : Banc.Place.SEUL);
	}

	/** Le meme meuble, dans le meme sens et le meme decalage. */
	private boolean voisin(LevelReader monde, BlockPos p, BlockState e) {
		BlockState v = monde.getBlockState(p);
		return mien(v, e) && partie(v) == 0 && v.getValue(CENTRE) == e.getValue(CENTRE);
	}

	/** Recalcule les raccords d'un meuble et de ses deux voisins. */
	private void rejoindre(Level monde, BlockPos b, BlockState e) {
		if (desc.joint == 0) return;
		for (int k = -1; k <= 1; k++) for (int[] c : desc.cases) {
			BlockPos p = b.offset(tourner(new int[] {c[0] + k, c[1], c[2]}, tour(e)));
			BlockState v = monde.getBlockState(p);
			if (mien(v, e)) monde.setBlock(p, raccorder(v, monde, p), Block.UPDATE_CLIENTS);
		}
	}

	@Override
	protected BlockState rotate(BlockState e, Rotation r) {
		return e.setValue(FACE, r.rotate(e.getValue(FACE)));
	}

	@Override
	protected BlockState mirror(BlockState e, Mirror m) {
		BlockState r = m == Mirror.NONE ? e : e.setValue(FACE, m.mirror(e.getValue(FACE)));
		if (m == Mirror.NONE || desc.joint == 0) return r;
		Banc.Place p = e.getValue(PLACE);
		return r.setValue(PLACE, p == Banc.Place.GAUCHE ? Banc.Place.DROITE : p == Banc.Place.DROITE ? Banc.Place.GAUCHE : p);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState e) {
		return e.getValue(TEINT) ? new MeubleEntite(pos, e) : null;
	}

	/** Modeles a dessiner pour cet etat. */
	public List<Meubles.Modele> modeles(BlockState e) {
		if (partie(e) != 0) return List.of();
		if (!desc.place()) return Arrays.asList(desc.modeles);
		return places.computeIfAbsent(e.getValue(PLACE), k -> {
			String n = desc.id + "_" + k.getSerializedName();
			return Arrays.stream(desc.modeles).filter(m -> m.nom.equals(n) || m.nom.startsWith(n + "_")).toList();
		});
	}

	/** Matiere visee, ou -1. */
	public int viser(BlockState e, BlockPos b, Vec3 oeil, Vec3 regard, float[] ecart) {
		double[] o = {oeil.x - b.getX() - 0.5 - ecart[0], oeil.y - b.getY() - ecart[1], oeil.z - b.getZ() - 0.5 - ecart[2]}, d = {regard.x, regard.y, regard.z};
		// on tourne le regard au lieu du meuble
		for (int i = 0; i < tour(e); i++) for (double[] v : new double[][] {o, d}) {
			double x = v[0];
			v[0] = v[2];
			v[2] = -x;
		}
		double loin = Double.POSITIVE_INFINITY;
		int r = -1;
		for (Meubles.Modele m : modeles(e)) {
			double[] t = Meubles.toucher(m.nom, new double[] {o[0] + 0.5 + (e.getValue(CENTRE) ? 0.5 : 0) - m.place[0], o[1] - m.place[1], o[2] + 0.5 - (e.getValue(CENTRE) ? 0.5 * desc.quatre : 0) - m.place[2]}, d);
			if (t == null || t[0] > loin + 1e-6) continue;
			loin = t[0];
			r = (int) t[1];
		}
		return r;
	}

	/** teinte -1 : couleur d'origine. */
	public void teindre(Level monde, BlockPos b, int m, int teinte) {
		if (!monde.getBlockState(b).is(this)) return;
		int[] t = new int[desc.matieres.length];
		Arrays.fill(t, -1);
		int g = 0;
		if (monde.getBlockEntity(b) instanceof MeubleEntite v) {
			for (int i = 0; i < t.length; i++) t[i] = v.teinte(i);
			g = v.garni();
		}
		t[m] = teinte;
		noter(monde, b, t, g);
	}

	/** Remplit les etageres : 0 les vide. */
	public void garnir(Level monde, BlockPos b, int garni) {
		if (!monde.getBlockState(b).is(this)) return;
		int[] t = new int[desc.matieres.length];
		Arrays.fill(t, -1);
		if (monde.getBlockEntity(b) instanceof MeubleEntite v) for (int i = 0; i < t.length; i++) t[i] = v.teinte(i);
		noter(monde, b, t, garni);
	}

	private void noter(Level monde, BlockPos b, int[] t, int garni) {
		BlockState e = monde.getBlockState(b);
		boolean garde = garni > 0 || Arrays.stream(t).anyMatch(x -> x >= 0);
		// les joueurs recoivent d'abord l'etat d'origine, puis les donnees disparaissent
		if (!garde && monde.getBlockEntity(b) instanceof MeubleEntite v) v.teindre(t, 0);
		if (e.getValue(TEINT) != garde) monde.setBlock(b, e.setValue(TEINT, garde), Block.UPDATE_CLIENTS);
		if (!garde) monde.removeBlockEntity(b);
		if (garde && monde.getBlockEntity(b) instanceof MeubleEntite v) v.teindre(t, garni);
	}

	/** A main nue, un meuble ouvert change de contenu ; accroupi, toute la rangee. */
	@Override
	protected net.minecraft.world.InteractionResult useWithoutItem(BlockState e, Level monde, BlockPos pos, Player joueur, net.minecraft.world.phys.BlockHitResult touche) {
		if (desc.garni == 0 || !joueur.getMainHandItem().isEmpty() || !joueur.mayBuild()) return net.minecraft.world.InteractionResult.PASS;
		if (monde.isClientSide()) return net.minecraft.world.InteractionResult.SUCCESS;
		BlockPos b = base(e, pos);
		List<Meubles.Assortiment> l = Meubles.TOUS.contenus;
		int g = ((monde.getBlockEntity(b) instanceof MeubleEntite v ? v.garni() : 0) + 1) % (l.size() + 1);
		for (BlockPos p : joueur.isShiftKeyDown() ? rangee(monde, b, monde.getBlockState(b)) : List.of(b)) garnir(monde, p, g);
		joueur.displayClientMessage(Component.literal(desc.nom + " : " + (g == 0 ? "vide" : l.get(g - 1).nom.toLowerCase(java.util.Locale.ROOT)) + "."), true);
		return net.minecraft.world.InteractionResult.SUCCESS;
	}

	/** Hauteur, en blocs, d'un objet pose librement au-dessus d'un meuble bas : 0 sur un bloc entier. */
	public static float appui(BlockGetter monde, BlockPos pos) {
		return monde.getBlockState(pos.below()).getBlock() instanceof Meuble v && v.desc.dessus > 0 ? v.desc.dessus / 16 - 1 : 0;
	}

	/** Toutes les matieres reprennent leur couleur. */
	public void origine(Level monde, BlockPos b) {
		for (int i = 0; i < desc.matieres.length; i++) teindre(monde, b, i, -1);
	}

	/** Toutes les cases du meuble glissent ensemble ; les couleurs restent. */
	public void decaler(Level monde, BlockPos b, boolean centre) {
		BlockState e = monde.getBlockState(b);
		for (int[] c : desc.cases) {
			BlockPos p = b.offset(tourner(c, tour(e)));
			BlockState q = monde.getBlockState(p);
			if (mien(q, e)) monde.setBlock(p, q.setValue(CENTRE, centre), Block.UPDATE_CLIENTS);
		}
		rejoindre(monde, b, monde.getBlockState(b));
	}

	/** Un meuble allonge se regle sur toute sa longueur : ses modules ont les memes matieres. */
	private List<BlockPos> rangee(Level monde, BlockPos b, BlockState e) {
		List<BlockPos> r = new ArrayList<>(List.of(b));
		if (!desc.place()) return r;
		Direction g = desc.pile() ? Direction.UP : e.getValue(FACE).getClockWise();
		int max = desc.pile() ? 400 : 64;
		for (Direction s : new Direction[] {g, g.getOpposite()}) {
			BlockPos p = b.relative(s);
			for (int i = 0; i < max && mien(monde.getBlockState(p), e); i++, p = p.relative(s)) r.add(p);
		}
		return r;
	}

	/** Equerre : vrai si le bloc vise est un meuble. */
	public static boolean cliquer(UseOnContext c, BlockState bloc, int couleurBloc) {
		Level monde = c.getLevel();
		BlockPos pos = c.getClickedPos();
		Player joueur = c.getPlayer();
		BlockState e = monde.getBlockState(pos);
		if (joueur == null || !(e.getBlock() instanceof Meuble m)) return false;
		if (monde.isClientSide()) return true;
		BlockPos b = m.base(e, pos);
		BlockState f = monde.getBlockState(b);
		int n = f.is(m) ? m.viser(f, b, joueur.getEyePosition(), joueur.getLookAngle(), m.decalage(monde, b)) : -1;
		DyeColor d = Teinture.enMain(c);
		// l'equerre seule : decaler, ou rendre les couleurs d'origine
		if (d == null && bloc == null && f.is(m)) {
			boolean origine = joueur.isShiftKeyDown(), centre = !f.getValue(CENTRE);
			for (BlockPos p : m.rangee(monde, b, f)) {
				if (origine) m.origine(monde, p);
				else m.decaler(monde, p, centre);
			}
			joueur.displayClientMessage(Component.literal(origine ? "Équerre : couleurs d'origine." : m.desc.quatre == 1 ? centre ? "Équerre : centré sur quatre blocs." : "Équerre : centré sur un bloc." : centre ? "Équerre : décalé d'un demi-bloc." : "Équerre : remis dans le bloc."), true);
			return true;
		}
		if (n < 0 || m.desc.noms[n].isEmpty()) {
			joueur.displayClientMessage(Component.literal(n < 0 ? "Équerre : vise une partie du meuble." : "Équerre : cette partie ne se teint pas."), true);
			return true;
		}
		int t;
		String nom;
		if (d != null) {
			t = Teinture.clair(d);
			nom = Teinture.nom(d);
		} else {
			t = couleurBloc;
			nom = "couleur de " + bloc.getBlock().getName().getString();
		}
		for (BlockPos p : m.rangee(monde, b, f)) m.teindre(monde, p, n, t);
		joueur.displayClientMessage(Component.literal(m.desc.noms[n] + " : " + nom + "."), true);
		return true;
	}
}
