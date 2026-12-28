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
	private static final IntegerProperty[] PARTIES = new IntegerProperty[16];
	private static Meubles.Desc enCours;

	public final Meubles.Desc desc;
	private final IntegerProperty partie;
	private final Volumes volumes;
	private final Map<BlockState, VoxelShape> formes = new HashMap<>();

	private Meuble(Properties proprietes, Meubles.Desc d) {
		super(proprietes);
		desc = d;
		partie = partie(d);
		volumes = new Volumes(d.volumes);
		BlockState e = defaultBlockState().setValue(FACE, Direction.NORTH).setValue(TEINT, false);
		if (d.bout()) e = e.setValue(PLACE, Banc.Place.SEUL);
		if (partie != null) e = e.setValue(partie, 0);
		registerDefaultState(e);
	}

	/** Le jeu demande les proprietes avant la fin de la construction : on lui passe la description par ici. */
	public static Meuble creer(Properties p, Meubles.Desc d) {
		enCours = d;
		return new Meuble(p, d);
	}

	private static IntegerProperty partie(Meubles.Desc d) {
		int n = d.cases.length;
		if (n < 2) return null;
		if (PARTIES[n] == null) PARTIES[n] = IntegerProperty.create("partie", 0, n - 1);
		return PARTIES[n];
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> liste) {
		liste.add(FACE, TEINT);
		if (enCours.bout()) liste.add(PLACE);
		if (partie(enCours) != null) liste.add(partie(enCours));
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

	/** Case qui porte le dessin. */
	public BlockPos base(BlockState e, BlockPos pos) {
		return pos.subtract(tourner(desc.cases[partie(e)], tour(e)));
	}

	private boolean mien(BlockState e, BlockState modele) {
		return e.is(this) && e.getValue(FACE) == modele.getValue(FACE);
	}

	@Override
	protected VoxelShape getShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		synchronized (formes) {
			return formes.computeIfAbsent(e, k -> {
				if (desc.mou == 1) return Shapes.box(1 / 16., 0, 1 / 16., 15 / 16., desc.id.startsWith("tapis") || desc.id.startsWith("feuilles") ? 1 / 16. : 14 / 16., 15 / 16.);
				VoxelShape v = volumes.lire(desc.bout() ? k.getValue(PLACE).getSerializedName() : "p" + partie(k), tour(k));
				return v.isEmpty() ? Shapes.box(6 / 16., 0, 6 / 16., 10 / 16., 4 / 16., 10 / 16.) : v;
			});
		}
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext contexte) {
		if (desc.mou == 1) return Shapes.empty();
		return desc.bout() ? getShape(e, monde, pos, contexte) : volumes.lire("p" + partie(e), tour(e));
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext c) {
		Direction f = desc.sorte.equals("mur") && c.getClickedFace().getAxis().isHorizontal() ? c.getClickedFace() : c.getHorizontalDirection().getOpposite();
		BlockState e = defaultBlockState().setValue(FACE, f);
		Level monde = c.getLevel();
		BlockPos pos = c.getClickedPos();
		if (desc.bout()) return raccorder(e, monde, pos);
		// la case visee, ou une autre case du bas si le meuble ne tient pas
		for (int i = 0; i < desc.cases.length; i++) {
			if (desc.cases[i][1] != 0) continue;
			BlockPos b = pos.subtract(tourner(desc.cases[i], tour(e)));
			boolean libre = true;
			for (int[] k : desc.cases) {
				BlockPos p = b.offset(tourner(k, tour(e)));
				libre &= p.equals(pos) || monde.isInWorldBounds(p) && monde.getBlockState(p).canBeReplaced();
			}
			if (libre) return partie == null ? e : e.setValue(partie, i);
		}
		if (c.getPlayer() != null && !monde.isClientSide()) c.getPlayer().displayClientMessage(Component.literal("Pas assez de place pour ce meuble."), true);
		return null;
	}

	@Override
	public void setPlacedBy(Level monde, BlockPos pos, BlockState e, LivingEntity qui, ItemStack pile) {
		completer(monde, pos, e);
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
		return desc.bout() ? raccorder(e, monde, pos) : e;
	}

	@Override
	protected void tick(BlockState e, ServerLevel monde, BlockPos pos, RandomSource hasard) {
		if (partie(e) == 0) return;
		BlockPos b = base(e, pos);
		if (monde.isLoaded(b) && (!mien(monde.getBlockState(b), e) || partie(monde.getBlockState(b)) != 0)) monde.removeBlock(pos, false);
	}

	/** Canape, banc, table : les bouts restent aux deux extremites. */
	private BlockState raccorder(BlockState e, LevelReader monde, BlockPos pos) {
		Direction gauche = e.getValue(FACE).getClockWise();
		boolean g = mien(monde.getBlockState(pos.relative(gauche)), e), d = mien(monde.getBlockState(pos.relative(gauche.getOpposite())), e);
		return e.setValue(PLACE, g ? d ? Banc.Place.MILIEU : Banc.Place.DROITE : d ? Banc.Place.GAUCHE : Banc.Place.SEUL);
	}

	@Override
	protected BlockState rotate(BlockState e, Rotation r) {
		return e.setValue(FACE, r.rotate(e.getValue(FACE)));
	}

	@Override
	protected BlockState mirror(BlockState e, Mirror m) {
		BlockState r = m == Mirror.NONE ? e : e.setValue(FACE, m.mirror(e.getValue(FACE)));
		if (m == Mirror.NONE || !desc.bout()) return r;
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
		if (!desc.bout()) return Arrays.asList(desc.modeles);
		List<Meubles.Modele> r = new ArrayList<>();
		String p = e.getValue(PLACE).getSerializedName();
		for (Meubles.Modele m : desc.modeles) if (m.nom.endsWith("_" + p) || p.equals("seul") && !m.nom.endsWith("_milieu")) r.add(m);
		return r;
	}

	/** Matiere visee, ou -1. */
	public int viser(BlockState e, BlockPos b, Vec3 oeil, Vec3 regard) {
		double[] o = {oeil.x - b.getX() - 0.5, oeil.y - b.getY(), oeil.z - b.getZ() - 0.5}, d = {regard.x, regard.y, regard.z};
		// on tourne le regard au lieu du meuble
		for (int i = 0; i < tour(e); i++) for (double[] v : new double[][] {o, d}) {
			double x = v[0];
			v[0] = v[2];
			v[2] = -x;
		}
		double loin = Double.POSITIVE_INFINITY;
		int r = -1;
		for (Meubles.Modele m : modeles(e)) {
			double[] t = Meubles.toucher(m.nom, new double[] {o[0] + 0.5 - m.place[0], o[1] - m.place[1], o[2] + 0.5 - m.place[2]}, d);
			if (t == null || t[0] > loin + 1e-6) continue;
			loin = t[0];
			r = (int) t[1];
		}
		return r;
	}

	/** teinte -1 : couleur d'origine. */
	public void teindre(Level monde, BlockPos b, int m, int teinte) {
		BlockState e = monde.getBlockState(b);
		if (!e.is(this)) return;
		int[] t = new int[desc.matieres.length];
		Arrays.fill(t, -1);
		if (monde.getBlockEntity(b) instanceof MeubleEntite v) for (int i = 0; i < t.length; i++) t[i] = v.teinte(i);
		t[m] = teinte;
		boolean teint = Arrays.stream(t).anyMatch(x -> x >= 0);
		// les joueurs recoivent d'abord les couleurs d'origine, puis les donnees disparaissent
		if (!teint && monde.getBlockEntity(b) instanceof MeubleEntite v) v.teindre(t);
		if (e.getValue(TEINT) != teint) monde.setBlock(b, e.setValue(TEINT, teint), Block.UPDATE_CLIENTS);
		if (!teint) monde.removeBlockEntity(b);
		if (teint && monde.getBlockEntity(b) instanceof MeubleEntite v) v.teindre(t);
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
		int n = f.is(m) ? m.viser(f, b, joueur.getEyePosition(), joueur.getLookAngle()) : -1;
		if (n < 0 || m.desc.noms[n].isEmpty()) {
			joueur.displayClientMessage(Component.literal(n < 0 ? "Équerre : vise une partie du meuble." : "Équerre : cette partie ne se teint pas."), true);
			return true;
		}
		DyeColor d = Teinture.enMain(c);
		int avant = monde.getBlockEntity(b) instanceof MeubleEntite v ? v.teinte(n) : -1, t;
		String nom;
		if (d != null) {
			t = Teinture.clair(d);
			nom = Teinture.nom(d);
		} else if (bloc != null) {
			t = couleurBloc;
			nom = "couleur de " + bloc.getBlock().getName().getString();
		} else if (joueur.isShiftKeyDown()) {
			t = -1;
			nom = "d'origine";
		} else {
			d = avant < 0 ? DyeColor.byId(0) : Teinture.suivante(avant);
			t = d == null ? -1 : Teinture.clair(d);
			nom = d == null ? "d'origine" : Teinture.nom(d);
		}
		m.teindre(monde, b, n, t);
		// un canape ou un banc se teint sur toute sa longueur ; ses morceaux ont les memes matieres
		if (m.desc.bout()) for (Direction s : new Direction[] {f.getValue(FACE).getClockWise(), f.getValue(FACE).getCounterClockWise()}) {
			BlockPos p = b.relative(s);
			for (int i = 0; i < 64 && m.mien(monde.getBlockState(p), f); i++, p = p.relative(s)) m.teindre(monde, p, n, t);
		}
		joueur.displayClientMessage(Component.literal(m.desc.noms[n] + " : " + nom + "."), true);
		return true;
	}
}
