package fr.ateliers1896.meubles;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.meubles.CompositionEntite.Objet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Plusieurs petits objets dans un seul bloc, chacun a l'endroit vise. */
public class Composition extends Block implements EntityBlock {
	public static final int MAX = 8;
	/** Tourne avec le monde quand un outil de construction tourne la zone ; nord a la pose. */
	public static final EnumProperty<Direction> FACE = BlockStateProperties.HORIZONTAL_FACING;
	public static final IntegerProperty LUMIERE = IntegerProperty.create("lumiere", 0, 15);

	public Composition(Properties p) {
		super(p);
		registerDefaultState(defaultBlockState().setValue(FACE, Direction.NORTH).setValue(LUMIERE, 0));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> l) {
		l.add(FACE, LUMIERE);
	}

	@Override
	public BlockEntity newBlockEntity(BlockPos pos, BlockState e) {
		return new CompositionEntite(pos, e);
	}

	@Override
	protected BlockState rotate(BlockState e, Rotation r) {
		return e.setValue(FACE, r.rotate(e.getValue(FACE)));
	}

	/** Quarts de tour du bloc. */
	public static int quarts(BlockState e) {
		return Meuble.tour(e);
	}

	/** L'objet tel qu'il est dans le monde, une fois le bloc tourne. */
	public static Objet tourne(Objet o, int quarts) {
		float x = o.x() - 0.5f, z = o.z() - 0.5f;
		for (int i = 0; i < quarts; i++) {
			float n = -z;
			z = x;
			x = n;
		}
		return new Objet(o.desc(), x + 0.5f, o.y(), z + 0.5f, o.tour() + 4 * quarts & 15);
	}

	static AABB boite(Objet o, float appui) {
		float w = o.demi(true), d = o.demi(false), y = o.y() + appui;
		return new AABB(o.x() - w, y, o.z() - d, o.x() + w, Math.max(y + 0.06f, o.haut() + appui), o.z() + d);
	}

	@Override
	protected VoxelShape getShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext c) {
		VoxelShape r = Shapes.empty();
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) {
			float a = Meuble.appui(monde, pos);
			for (Objet o : v.objets()) r = Shapes.or(r, Shapes.create(boite(tourne(o, quarts(e)), a)));
		}
		return r.isEmpty() ? Shapes.box(0.3, 0, 0.3, 0.7, 0.3, 0.7) : r;
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext c) {
		return Shapes.empty();
	}

	@Override
	protected ItemStack getCloneItemStack(LevelReader monde, BlockPos pos, BlockState e, boolean donnees) {
		return monde.getBlockEntity(pos) instanceof CompositionEntite v && !v.objets().isEmpty() ? objet(v.objets().getLast().desc()) : ItemStack.EMPTY;
	}

	static ItemStack objet(Meubles.Desc d) {
		return new ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(Ateliers1896.id(d.id)));
	}

	/**
	 * Ajoute un objet au point vise (dans le bloc, en blocs). Il monte sur un livre ou un coffret, et se decale un peu si la place est prise.
	 * Renvoie null, ou la raison du refus.
	 */
	public static String ajouter(Level monde, BlockPos pos, Meubles.Desc d, double x, double z, int tour) {
		BlockState e = monde.getBlockState(pos);
		List<Objet> l = new ArrayList<>();
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) for (Objet o : v.objets()) l.add(tourne(o, quarts(e)));
		else if (e.getBlock() instanceof Meuble m && m.desc.petit()) {
			// un objet deja pose seul rejoint l'ensemble, a sa place
			float[] q = m.decalage(monde, pos);
			l.add(new Objet(m.desc, 0.5f + q[0], 0, 0.5f + q[2], Meuble.tour(e) * 4));
		} else if (!e.canBeReplaced()) return "Pas de place ici.";
		if (l.size() >= MAX) return "Déjà " + MAX + " objets dans ce bloc.";
		Objet r = null;
		for (int n = 0; n < 5 && r == null; n++) for (int k = 0; k < (n == 0 ? 1 : 8) && r == null; k++) r = libre(l, d, x + n * Math.cos(k * Math.PI / 4) / 16, z + n * Math.sin(k * Math.PI / 4) / 16, tour, BLOC, 0.8f);
		if (r == null) return "Pas de place ici.";
		l.add(r);
		if (!(e.getBlock() instanceof Composition)) monde.setBlock(pos, Ateliers1896.COMPOSITION.defaultBlockState(), Block.UPDATE_ALL);
		else if (quarts(e) != 0) monde.setBlock(pos, e.setValue(FACE, Direction.NORTH), Block.UPDATE_ALL);
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) v.changer(l);
		return null;
	}

	/** Gauche, droite, sol, plafond, avant, fond. */
	private static final float[] BLOC = {0, 1, 0, 99, 0, 1};

	/** Une place dans cet espace, ou null. bord : part de l'objet qui doit rester dedans ; sur un bloc, il peut deborder un peu. */
	static Objet libre(List<Objet> l, Meubles.Desc d, double x, double z, int tour, float[] e, float bord) {
		Objet o = new Objet(d, (float) x, 0, (float) z, tour);
		float w = Math.min((e[1] - e[0]) / 2, o.demi(true) * bord), p = Math.min((e[5] - e[4]) / 2, o.demi(false) * bord), a = Math.clamp((float) x, e[0] + w, e[1] - w), b = Math.clamp((float) z, e[4] + p, e[5] - p), y = e[2];
		for (Objet v : l) if (v.desc().empile == 1 && Math.abs(a - v.x()) < v.demi(true) * 0.8f && Math.abs(b - v.z()) < v.demi(false) * 0.8f) y = Math.max(y, v.haut());
		o = new Objet(d, a, y, b, tour);
		if (o.haut() > e[3]) return null;
		for (Objet v : l) {
			// une feuille ne gene personne
			if (v.desc().boite[4] < 0.03f || v.haut() <= y + 0.01f || v.y() >= o.haut()) continue;
			if (Math.abs(a - v.x()) < (o.demi(true) + v.demi(true)) * 0.82f && Math.abs(b - v.z()) < (o.demi(false) + v.demi(false)) * 0.82f) return null;
		}
		return o;
	}

	/** Clic gauche : retire seulement l'objet vise ; le dernier casse le bloc. */
	public static InteractionResult frapper(Player joueur, Level monde, InteractionHand main, BlockPos pos, Direction cote) {
		BlockState e = monde.getBlockState(pos);
		if (e.getBlock() instanceof Meuble m && m.desc.garni == 1) return m.retirer(joueur, monde, pos, e);
		if (!(e.getBlock() instanceof Composition) || joueur.isSpectator() || !joueur.mayBuild() || !(monde.getBlockEntity(pos) instanceof CompositionEntite v) || v.objets().size() < 2) return InteractionResult.PASS;
		int n = viser(v.objets(), quarts(e), Meuble.appui(monde, pos), joueur.getEyePosition().subtract(Vec3.atLowerCornerOf(pos)), joueur.getLookAngle());
		if (n < 0) n = v.objets().size() - 1;
		if (!monde.isClientSide()) {
			List<Objet> l = new ArrayList<>(v.objets());
			Objet o = l.remove(n);
			tomber(l, o, 99);
			v.changer(l);
			if (!joueur.getAbilities().instabuild) popResource(monde, pos, objet(o.desc()));
			monde.playSound(null, pos, net.minecraft.world.level.block.SoundType.WOOD.getHitSound(), net.minecraft.sounds.SoundSource.BLOCKS, 0.6f, 1.2f);
		}
		return InteractionResult.SUCCESS;
	}

	/** Ce qui etait pose sur l'objet retire redescend. plafond : au-dela, c'est une autre etagere. */
	static void tomber(List<Objet> l, Objet o, float plafond) {
		for (int i = 0; i < l.size(); i++) {
			Objet q = l.get(i);
			if (q.y() >= o.haut() - 0.01f && q.y() < plafond && Math.abs(q.x() - o.x()) < 0.25f && Math.abs(q.z() - o.z()) < 0.25f) l.set(i, new Objet(q.desc(), q.x(), Math.max(0, q.y() - o.desc().boite[4]), q.z(), q.tour()));
		}
	}

	private static int viser(List<Objet> l, int quarts, float appui, Vec3 o, Vec3 d) {
		int r = -1;
		double loin = Double.POSITIVE_INFINITY;
		for (int i = 0; i < l.size(); i++) {
			Optional<Vec3> p = boite(tourne(l.get(i), quarts), appui).clip(o, o.add(d.scale(8)));
			if (p.isPresent() && p.get().distanceTo(o) < loin) {
				loin = p.get().distanceTo(o);
				r = i;
			}
		}
		return r;
	}

	@Override
	public BlockState playerWillDestroy(Level monde, BlockPos pos, BlockState e, Player joueur) {
		if (!monde.isClientSide() && !joueur.getAbilities().instabuild && monde.getBlockEntity(pos) instanceof CompositionEntite v) for (Objet o : v.objets()) popResource(monde, pos, objet(o.desc()));
		return super.playerWillDestroy(monde, pos, e, joueur);
	}
}
