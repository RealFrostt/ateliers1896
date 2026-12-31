package fr.ateliers1896.meubles;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.meubles.CompositionEntite.Objet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Regle un seul petit objet sans toucher aux autres. Fleches : un pixel. Accroupi : hauteur et rotation.
 * Clic droit : le prendre, puis le poser ailleurs. Clic gauche : l'enlever.
 */
public class Pincette extends Item {
	/** Un objet precis : sur un bloc, ou range dans un meuble (alors dans le repere du meuble). */
	private record Cible(Level monde, BlockPos pos, Objet objet, long quand, float lacet, float tangage) {
	}

	private static final Map<UUID, Cible> REGLES = new ConcurrentHashMap<>(), PRIS = new ConcurrentHashMap<>();

	public Pincette(Properties p) {
		super(p);
	}

	public static void oublier(UUID joueur) {
		REGLES.remove(joueur);
		PRIS.remove(joueur);
	}

	/** Case qui porte les objets : celle d'un meuble a etageres, ou le bloc lui-meme. */
	private static BlockPos porteur(Level monde, BlockPos pos) {
		BlockState e = monde.getBlockState(pos);
		return e.getBlock() instanceof Meuble m && m.desc.garni == 1 ? m.base(e, pos) : pos;
	}

	private static List<Objet> lire(Level monde, BlockPos p) {
		if (monde.getBlockState(p).getBlock() instanceof Meuble m && m.desc.garni == 1) return new ArrayList<>(Meuble.objets(monde, p));
		return Composition.lire(monde, p);
	}

	private static void ecrire(Level monde, BlockPos p, List<Objet> l) {
		if (monde.getBlockState(p).getBlock() instanceof Meuble m && m.desc.garni == 1) m.contenir(monde, p, l);
		else Composition.ecrire(monde, p, l);
	}

	private static Cible viser(Player j, BlockPos vise) {
		Level monde = j.level();
		BlockPos p = porteur(monde, vise);
		List<Objet> l = lire(monde, p);
		if (l == null || l.isEmpty()) return null;
		int n = monde.getBlockState(p).getBlock() instanceof Meuble m ? m.desc.garni == 1 ? m.viserObjet(monde, p, j) : 0 : Composition.viser(monde, p, j);
		return n < 0 ? null : new Cible(monde, p, l.get(n), monde.getGameTime(), j.getYRot(), j.getXRot());
	}

	/** Une fleche : on garde le meme objet tant que le regard ne bouge pas, meme s'il sort du viseur. */
	public static void geste(Player j, int sens) {
		if (!j.getMainHandItem().is(Ateliers1896.PINCETTE) || j.isSpectator() || !j.mayBuild()) return;
		Cible c = REGLES.get(j.getUUID());
		if (c == null || c.monde != j.level() || j.level().getGameTime() - c.quand > 60 || Math.abs(c.lacet - j.getYRot()) > 1.5f || Math.abs(c.tangage - j.getXRot()) > 1.5f) c = j.pick(j.blockInteractionRange(), 0, false) instanceof BlockHitResult r ? viser(j, r.getBlockPos()) : null;
		if (c == null) {
			dire(j, "Pincette : vise un petit objet.");
			return;
		}
		if (!j.level().mayInteract(j, c.pos)) return;
		Objet o = bouger(c.monde, c.pos, c.objet, j.getDirection(), sens);
		if (o == null) REGLES.remove(j.getUUID());
		else REGLES.put(j.getUUID(), new Cible(c.monde, c.pos, o, c.monde.getGameTime(), j.getYRot(), j.getXRot()));
	}

	/** Un pas. devant : ou regarde le joueur. Renvoie l'objet regle, ou null s'il n'est plus la. */
	public static Objet bouger(Level monde, BlockPos p, Objet o, Direction devant, int sens) {
		List<Objet> l = lire(monde, p);
		int n = l == null ? -1 : l.indexOf(o);
		if (n < 0) return null;
		Direction d = switch (sens) {
			case 1 -> devant.getOpposite();
			case 2 -> devant.getCounterClockWise();
			case 3 -> devant.getClockWise();
			default -> devant;
		};
		int x = sens < 4 ? d.getStepX() : 0, z = sens < 4 ? d.getStepZ() : 0, y = sens == 4 ? 1 : sens == 5 ? -1 : 0, t = sens == 6 ? -1 : sens == 7 ? 1 : 0;
		float[] e = {0, 1, 0, 99, 0, 1};
		BlockState b = monde.getBlockState(p);
		if (b.getBlock() instanceof Meuble m && m.desc.garni == 1) {
			e = m.planche(b, o);
			for (int i = 0; i < Meuble.tour(b); i++) {
				int k = x;
				x = z;
				z = -k;
			}
		}
		Objet r = Composition.pas(o, x, y, z, t, e);
		if (e[3] > 50 && r.y() > 1) r = r.place(r.x(), 1, r.z());
		l.set(n, r);
		ecrire(monde, p, l);
		return r;
	}

	@Override
	public InteractionResult useOn(UseOnContext c) {
		Player j = c.getPlayer();
		Level monde = c.getLevel();
		if (j == null || !j.mayBuild()) return InteractionResult.PASS;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		Cible pris = PRIS.remove(j.getUUID());
		if (pris == null || pris.monde != monde || j.isShiftKeyDown()) {
			Cible n = viser(j, c.getClickedPos());
			if (n == null) dire(j, "Pincette : vise un petit objet.");
			else {
				PRIS.put(j.getUUID(), n);
				dire(j, n.objet.desc().nom + " : clic droit là où le poser.");
			}
			return InteractionResult.SUCCESS;
		}
		List<Objet> l = lire(monde, pris.pos);
		if (l == null || !l.contains(pris.objet) || !monde.mayInteract(j, pris.pos)) {
			dire(j, "Pincette : cet objet n'est plus là.");
			return InteractionResult.SUCCESS;
		}
		// on l'enleve d'abord : il peut se reposer tout pres de sa place
		List<Objet> reste = new ArrayList<>(l);
		reste.remove(pris.objet);
		ecrire(monde, pris.pos, reste);
		boolean range = monde.getBlockState(pris.pos).getBlock() instanceof Meuble m && m.desc.garni == 1;
		int tour = pris.objet.tour() + (range ? 4 * Meuble.tour(monde.getBlockState(pris.pos)) : 0) & 15;
		BlockPos vise = c.getClickedPos();
		String non = !range && vise.equals(pris.pos) ? Composition.ajouter(monde, vise, pris.objet.desc(), c.getClickLocation().x - vise.getX(), c.getClickLocation().z - vise.getZ(), tour) : PetitObjet.poser(c, pris.objet.desc(), tour);
		if (non != null) ecrire(monde, pris.pos, l);
		dire(j, non != null ? non : pris.objet.desc().nom + " : posé.");
		return InteractionResult.SUCCESS;
	}

	private static void dire(Player j, String t) {
		j.displayClientMessage(Component.literal(t), true);
	}
}
