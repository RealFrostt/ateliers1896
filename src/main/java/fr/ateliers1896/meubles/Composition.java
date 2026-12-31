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
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Plusieurs petits objets dans un seul bloc, chacun a l'endroit vise. */
public class Composition extends Block implements EntityBlock {
	public static final int MAX = 12;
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
		return new Objet(o.desc(), x + 0.5f, o.y(), z + 0.5f, o.tour() & ~15 | o.tour() + 4 * quarts & 15);
	}

	static AABB boite(Objet o, float appui) {
		float w = o.demi(true), d = o.demi(false), y = o.y() + appui;
		return new AABB(o.x() - w, y, o.z() - d, o.x() + w, Math.max(y + 0.06f, o.haut() + appui), o.z() + d);
	}

	/** Un joueur ne vise qu'un objet a la fois : le contour du jeu montre lequel. */
	@Override
	protected VoxelShape getShape(BlockState e, BlockGetter monde, BlockPos pos, CollisionContext c) {
		VoxelShape r = Shapes.empty();
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) {
			float a = Meuble.appui(monde, pos);
			if (c instanceof EntityCollisionContext q && q.getEntity() instanceof Player j && v.objets().size() > 1) {
				int n = viser(monde, pos, j);
				if (n >= 0) return Shapes.create(boite(tourne(v.objets().get(n), quarts(e)), a));
			}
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

	/** Les objets de ce bloc, dans le sens du monde ; un petit objet pose seul par une ancienne version compte aussi. null : il n'y en a pas. */
	static List<Objet> lire(Level monde, BlockPos pos) {
		BlockState e = monde.getBlockState(pos);
		List<Objet> l = new ArrayList<>();
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) for (Objet o : v.objets()) l.add(tourne(o, quarts(e)));
		else if (e.getBlock() instanceof Meuble m && m.desc.petit()) {
			float[] q = m.decalage(monde, pos);
			l.add(new Objet(m.desc, 0.5f + q[0], 0, 0.5f + q[2], Meuble.tour(e) * 4));
		} else return null;
		return l;
	}

	/** Remplace les objets de ce bloc ; sans objet, le bloc s'en va. */
	static void ecrire(Level monde, BlockPos pos, List<Objet> l) {
		BlockState e = monde.getBlockState(pos);
		if (l.isEmpty()) {
			monde.removeBlock(pos, false);
			return;
		}
		if (!(e.getBlock() instanceof Composition)) monde.setBlock(pos, Ateliers1896.COMPOSITION.defaultBlockState(), Block.UPDATE_ALL);
		else if (quarts(e) != 0) monde.setBlock(pos, e.setValue(FACE, Direction.NORTH), Block.UPDATE_ALL);
		if (monde.getBlockEntity(pos) instanceof CompositionEntite v) v.changer(l);
	}

	/**
	 * Ajoute un objet au point vise (dans le bloc, en blocs). Il monte sur un livre ou un coffret, et se decale un peu si la place est prise.
	 * Une pile de livres posee sur une autre la fait grandir ; pleine, elle continue dans le bloc du dessus. Un bouquet va dans le vase.
	 * Renvoie null, ou la raison du refus.
	 */
	public static String ajouter(Level monde, BlockPos pos, Meubles.Desc d, double x, double z, int tour) {
		return ajouter(monde, pos, d, x, z, tour, 0);
	}

	private static String ajouter(Level monde, BlockPos pos, Meubles.Desc d, double x, double z, int tour, float sol) {
		if (!monde.isInWorldBounds(pos)) return "Pas de place ici.";
		List<Objet> l = lire(monde, pos);
		if (l == null) {
			if (!monde.getBlockState(pos).canBeReplaced()) return "Pas de place ici.";
			l = new ArrayList<>();
		}
		if (d.joint == 1) {
			// une rangee remplit le bloc d'un cote a l'autre : la suivante la prolonge
			tour = tour + 2 & 12;
			if (tour % 8 == 0) x = 0.5;
			else z = 0.5;
		}
		if (d.niveau > 0) {
			int n = -1;
			for (int i = 0; i < l.size(); i++) if (l.get(i).desc().niveau > 0 && l.get(i).sous(x, z) && (n < 0 || l.get(i).y() > l.get(n).y())) n = i;
			if (n >= 0) {
				Objet v = l.get(n);
				x = v.x();
				z = v.z();
				tour = v.tour() & 15;
				if (v.desc().niveau + d.niveau <= 4) {
					remplacer(l, n, Meubles.pile(v.desc().niveau + d.niveau));
					ecrire(monde, pos, l);
					return null;
				}
			}
		}
		if (l.size() >= MAX) return "Déjà " + MAX + " objets dans ce bloc.";
		if (d.variantes > 1) tour |= Math.floorMod(pos.getX() + pos.getZ() + 2 * pos.getY() + (d.joint == 1 ? 0 : l.size()), d.variantes) << 4;
		if (d.fleurs == 1) for (Objet v : l) if (v.desc().vase > 0 && Math.abs(x - v.x()) < v.demi(true) + 0.3 && Math.abs(z - v.z()) < v.demi(false) + 0.3) {
			float y = v.y() + v.desc().vase / 16f;
			for (Objet o : l) if (o.desc().fleurs == 1 && Math.abs(o.x() - v.x()) < 0.02f && Math.abs(o.z() - v.z()) < 0.02f) return "Ce vase a déjà son bouquet.";
			l.add(new Objet(d, v.x(), y, v.z(), tour));
			ecrire(monde, pos, l);
			return null;
		}
		float[] bloc = {0, 1, sol, 99, 0, 1};
		Objet r = null;
		for (int n = 0; n < 5 && r == null; n++) for (int k = 0; k < (n == 0 ? 1 : 8) && r == null; k++) r = libre(l, d, x + n * Math.cos(k * Math.PI / 4) / 16, z + n * Math.sin(k * Math.PI / 4) / 16, tour, bloc, 0.8f);
		if (r == null) return "Pas de place ici.";
		if (r.y() > 0.999f) return ajouter(monde, pos.above(), d, r.x(), r.z(), tour & 15, r.y() - 1);
		l.add(r);
		ecrire(monde, pos, l);
		return null;
	}

	/** Un autre modele au meme endroit ; ce qui est pose dessus suit. */
	private static void remplacer(List<Objet> l, int n, Meubles.Desc d) {
		Objet v = l.get(n);
		float ecart = d.boite[4] - v.desc().boite[4];
		for (int i = 0; i < l.size(); i++) if (i != n && l.get(i).y() > v.haut() - 0.02f && v.sous(l.get(i).x(), l.get(i).z())) l.set(i, l.get(i).place(l.get(i).x(), l.get(i).y() + ecart, l.get(i).z()));
		l.set(n, new Objet(d, v.x(), v.y(), v.z(), v.tour() & 15 | (d.variantes > 1 ? (v.tour() >> 4) % d.variantes << 4 : 0)));
	}

	/** Equerre sur un petit objet : modele suivant, ou precedent. Renvoie ce qu'il faut dire, ou null si ce n'est pas un petit objet. */
	public static String equerre(Level monde, BlockPos pos, Player joueur) {
		int n = viser(monde, pos, joueur);
		List<Objet> l = lire(monde, pos);
		if (l == null || l.isEmpty()) return null;
		n = Math.max(0, n);
		return suivant(monde, pos, l, n, joueur.isShiftKeyDown() ? -1 : 1);
	}

	public static String suivant(Level monde, BlockPos pos, List<Objet> l, int n, int pas) {
		List<String> g = Meubles.groupe(l.get(n).desc().id);
		if (g == null) return l.get(n).desc().nom + " : un seul modèle.";
		int k = Math.floorMod(g.indexOf(l.get(n).desc().id) + pas, g.size());
		Meubles.Desc d = CompositionEntite.petit(g.get(k));
		if (d == null) return null;
		remplacer(l, n, d);
		ecrire(monde, pos, l);
		return d.nom + " (" + (k + 1) + "/" + g.size() + ").";
	}

	/** Un pas de la pincette : un pixel dans cette direction du monde, en hauteur, ou un seizieme de tour. e : gauche, droite, sol, plafond, avant, fond. */
	static Objet pas(Objet o, int dx, int dy, int dz, int tour, float[] e) {
		if (tour != 0) o = o.tourne(o.desc().joint == 1 ? 4 * tour : tour);
		float h = o.desc().boite[4];
		return o.place(Math.clamp(o.x() + dx / 16f, e[0], e[1]), Math.clamp(o.y() + dy / 16f, e[2], Math.max(e[2], Math.min(e[3], e[3] - (e[3] > 50 ? 0 : h)))), Math.clamp(o.z() + dz / 16f, e[4], e[5]));
	}

	/** Une place dans cet espace, ou null. bord : part de l'objet qui doit rester dedans ; sur un bloc, il peut deborder un peu. */
	static Objet libre(List<Objet> l, Meubles.Desc d, double x, double z, int tour, float[] e, float bord) {
		Objet o = new Objet(d, (float) x, 0, (float) z, tour);
		float w = Math.min((e[1] - e[0]) / 2, o.demi(true) * bord), p = Math.min((e[5] - e[4]) / 2, o.demi(false) * bord), a = Math.clamp((float) x, e[0] + w, e[1] - w), b = Math.clamp((float) z, e[4] + p, e[5] - p), y = e[2];
		for (Objet v : l) if (v.desc().empile == 1 && Math.abs(a - v.x()) < v.demi(true) * 0.8f && Math.abs(b - v.z()) < v.demi(false) * 0.8f) y = Math.max(y, v.haut());
		o = new Objet(d, a, y, b, tour);
		if (o.haut() > e[3]) return null;
		for (Objet v : l) {
			// une feuille ne gene personne
			if (v.desc().boite[4] < 0.03f || v.desc().fleurs == 1 || v.haut() <= y + 0.01f || v.y() >= o.haut()) continue;
			if (Math.abs(a - v.x()) < (o.demi(true) + v.demi(true)) * 0.82f && Math.abs(b - v.z()) < (o.demi(false) + v.demi(false)) * 0.82f) return null;
		}
		return o;
	}

	/** Clic gauche : retire seulement l'objet vise ; le dernier casse le bloc. */
	public static InteractionResult frapper(Player joueur, Level monde, InteractionHand main, BlockPos pos, Direction cote) {
		BlockState e = monde.getBlockState(pos);
		if (e.getBlock() instanceof Meuble m && m.desc.garni == 1) return m.retirer(joueur, monde, pos, e);
		if (!(e.getBlock() instanceof Composition) || joueur.isSpectator() || !joueur.mayBuild() || !(monde.getBlockEntity(pos) instanceof CompositionEntite v) || v.objets().size() < 2) return InteractionResult.PASS;
		int n = viser(monde, pos, joueur);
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
			if (q.desc().fleurs == 1 && o.desc().vase > 0 && Math.abs(q.x() - o.x()) < 0.02f && Math.abs(q.z() - o.z()) < 0.02f) l.set(i, q.place(q.x(), o.y(), q.z()));
			else if (q.y() >= o.haut() - 0.01f && q.y() < plafond && Math.abs(q.x() - o.x()) < 0.25f && Math.abs(q.z() - o.z()) < 0.25f) l.set(i, q.place(q.x(), Math.max(0, q.y() - o.desc().boite[4]), q.z()));
		}
	}

	/** L'objet sous le regard, ou -1. */
	static int viser(BlockGetter monde, BlockPos pos, Player joueur) {
		return monde.getBlockEntity(pos) instanceof CompositionEntite v ? viser(v.objets(), quarts(monde.getBlockState(pos)), Meuble.appui(monde, pos), joueur.getEyePosition().subtract(Vec3.atLowerCornerOf(pos)), joueur.getLookAngle()) : -1;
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
