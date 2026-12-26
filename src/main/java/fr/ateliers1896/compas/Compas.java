package fr.ateliers1896.compas;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import fr.ateliers1896.Ateliers1896;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Clic dans le vide : forme suivante. Accroupi dans le vide : hauteur suivante.
 * Clic sous un plafond ou un linteau : construit sur toute sa surface. Accroupi : choisit deux coins.
 * Clic sur une voute : l'enlever. Le bloc tenu dans l'autre main fait les nervures.
 */
public class Compas extends Item {
	public static final int TAILLE_MAX = 48;
	private static final int[] HAUTEURS = {100, 75, 50, 130};
	private static final String[] NOMS_HAUTEURS = {"normale", "basse", "très basse", "élancée"};
	private static final Map<UUID, Reglage> REGLAGES = new HashMap<>();

	private static class Reglage {
		Dessin.Forme forme = Dessin.Forme.CINTRE;
		int hauteur;
		BlockPos coin;
	}

	public Compas(Properties proprietes) {
		super(proprietes);
	}

	private static Reglage reglage(Player joueur) {
		return REGLAGES.computeIfAbsent(joueur.getUUID(), u -> new Reglage());
	}

	private static void dire(Player joueur, String texte) {
		joueur.displayClientMessage(Component.literal(texte), true);
	}

	@Override
	public InteractionResult use(Level monde, Player joueur, InteractionHand main) {
		if (!joueur.getAbilities().instabuild) return InteractionResult.PASS;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		Reglage r = reglage(joueur);
		if (joueur.isShiftKeyDown()) r.hauteur = (r.hauteur + 1) % HAUTEURS.length;
		else r.forme = Dessin.Forme.values()[(r.forme.ordinal() + 1) % Dessin.Forme.values().length];
		dire(joueur, "Compas : " + r.forme.nom + ", hauteur " + NOMS_HAUTEURS[r.hauteur]);
		return InteractionResult.SUCCESS;
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		Player joueur = contexte.getPlayer();
		if (joueur == null || !joueur.getAbilities().instabuild) return InteractionResult.PASS;
		Level monde = contexte.getLevel();
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		BlockPos pos = contexte.getClickedPos();
		Reglage r = reglage(joueur);
		if (monde.getBlockEntity(pos) instanceof VouteEntite v) {
			dire(joueur, "Compas : " + enlever(monde, pos, v.ouvrage()) + " blocs enlevés.");
			return InteractionResult.SUCCESS;
		}
		if (contexte.getClickedFace() != Direction.DOWN) {
			dire(joueur, "Compas (" + r.forme.nom + ") : vise le dessous d'un plafond ou d'un linteau.");
			return InteractionResult.SUCCESS;
		}
		BlockState autre = joueur.getItemInHand(contexte.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND).getItem() instanceof BlockItem b ? b.getBlock().defaultBlockState() : null;
		if (joueur.isShiftKeyDown()) {
			if (r.coin == null || !r.coin.closerThan(pos, TAILLE_MAX * 2)) {
				r.coin = pos;
				dire(joueur, "Compas : premier coin. Accroupi, clique sous le coin opposé.");
				return InteractionResult.SUCCESS;
			}
			BlockPos a = r.coin.below();
			r.coin = null;
			dire(joueur, construire(monde, pos, new Emprise(Math.min(a.getX(), pos.getX()), Math.min(a.getZ(), pos.getZ()), Math.max(a.getX(), pos.getX()), Math.max(a.getZ(), pos.getZ())), r.forme, HAUTEURS[r.hauteur], autre));
			return InteractionResult.SUCCESS;
		}
		r.coin = null;
		dire(joueur, construire(monde, pos, plafond(monde, pos.below()), r.forme, HAUTEURS[r.hauteur], autre));
		return InteractionResult.SUCCESS;
	}

	/** Rectangle couvert, bornes comprises. */
	public record Emprise(int x0, int z0, int x1, int z1) {
	}

	/** Le vide sous un plafond plat, borne par les murs ou par la fin du plafond. */
	public static Emprise plafond(Level monde, BlockPos p) {
		return new Emprise(p.getX() - portee(monde, p, Direction.WEST), p.getZ() - portee(monde, p, Direction.NORTH), p.getX() + portee(monde, p, Direction.EAST), p.getZ() + portee(monde, p, Direction.SOUTH));
	}

	private static int portee(Level monde, BlockPos p, Direction d) {
		int n = 0;
		while (n < TAILLE_MAX) {
			BlockPos q = p.relative(d, n + 1);
			if (!monde.getBlockState(q).canBeReplaced() || monde.getBlockState(q.above()).canBeReplaced()) break;
			n++;
		}
		return n;
	}

	/** Construit sous le bloc vise, a sa matiere, et dit ce qui a ete fait. */
	public static String construire(Level monde, BlockPos vise, Emprise e, Dessin.Forme forme, int hauteur, BlockState autre) {
		BlockState champ = monde.getBlockState(vise);
		if (!champ.isCollisionShapeFullBlock(monde, vise)) return "Compas : vise un bloc plein.";
		int lx = e.x1 - e.x0 + 1, lz = e.z1 - e.z0 + 1;
		if (lx > TAILLE_MAX || lz > TAILLE_MAX) return "Compas : " + TAILLE_MAX + " blocs de côté au plus.";
		if (forme.surface && Math.min(lx, lz) < 3) return "Compas : " + forme.nom.toLowerCase() + ", il faut au moins 3 × 3 blocs (ici " + lx + " × " + lz + ").";
		if (Math.max(lx, lz) < 2) return "Compas : il faut une ouverture d'au moins 2 blocs.";
		Dessin dessin = new Dessin(forme, lx, lz, hauteur);
		BlockState nervure = autre != null && autre.isCollisionShapeFullBlock(monde, vise) ? autre : nervure(champ);
		BlockState accent = bloc("enduit_canard", champ), filet = bloc("dorure", champ);
		long ouvrage = monde.getGameTime() << 24 ^ vise.asLong();
		int bas = vise.getY() - dessin.rangs, poses = 0;
		if (bas < monde.getMinY()) return "Compas : pas assez de hauteur.";
		for (int i = 0; i < lx; i++) for (int k = 0; k < lz; k++) for (int j = 0; j < dessin.rangs; j++) {
			BlockPos p = new BlockPos(e.x0 + i, bas + j, e.z0 + k);
			if (!monde.getBlockState(p).canBeReplaced()) continue;
			Morceau m = new Morceau(dessin, i, k, j, champ, nervure, accent, filet);
			if (m.vide()) continue;
			monde.setBlock(p, Ateliers1896.VOUTE.defaultBlockState(), Block.UPDATE_CLIENTS);
			if (monde.getBlockEntity(p) instanceof VouteEntite v) v.definir(m, ouvrage);
			poses++;
		}
		if (poses == 0) return "Compas : pas de place.";
		return forme.nom + " de " + lx + " × " + lz + ", " + dessin.rangs + " de haut. Clique dessus pour l'enlever.";
	}

	private static BlockState bloc(String id, BlockState sinon) {
		return BuiltInRegistries.BLOCK.getOptional(Ateliers1896.id(id)).map(Block::defaultBlockState).orElse(sinon);
	}

	/** Une nervure qui va avec la matiere, quand rien n'est tenu dans l'autre main. */
	private static BlockState nervure(BlockState champ) {
		String id = BuiltInRegistries.BLOCK.getKey(champ.getBlock()).getPath();
		if (id.startsWith("enduit")) return bloc("gres_rouge_5", champ);
		if (id.equals("noyer_dore")) return bloc("brun_cire", champ);
		if (id.equals("brun_cire")) return bloc("noyer_dore", champ);
		return champ;
	}

	/** Tout ce que le meme clic a pose, de proche en proche. */
	public static int enlever(Level monde, BlockPos depart, long ouvrage) {
		Set<BlockPos> vus = new HashSet<>(Set.of(depart));
		Deque<BlockPos> file = new ArrayDeque<>(vus);
		List<BlockPos> liste = new ArrayList<>();
		while (!file.isEmpty()) {
			BlockPos p = file.poll();
			liste.add(p);
			for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, -1, -1), p.offset(1, 1, 1))) {
				BlockPos f = q.immutable();
				if (!vus.contains(f) && monde.getBlockEntity(f) instanceof VouteEntite v && v.ouvrage() == ouvrage) {
					vus.add(f);
					file.add(f);
				}
			}
		}
		for (BlockPos p : liste) monde.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		return liste.size();
	}
}
