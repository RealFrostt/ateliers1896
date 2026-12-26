package fr.ateliers1896;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import fr.ateliers1896.blocs.Courbe;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Clic droit sous un linteau : un arc en plein cintre, a la largeur de l'ouverture.
 * Accroupi : une voute, d'aretes si la travee est carree, sinon en berceau. Clic sur un arc : l'enlever.
 */
public class Compas extends Item {
	private static final int LARGEUR_MAX = 8, LONGUEUR_MAX = 64, MEMOIRE = 40;
	private static final Deque<Map<BlockPos, BlockState>> JOURNAL = new ArrayDeque<>();

	public Compas(Properties proprietes) {
		super(proprietes);
	}

	/** Une ouverture : premier bloc vide du cote ouest ou nord, et largeur. */
	private record Portee(int debut, int largeur) {
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		Player joueur = contexte.getPlayer();
		if (joueur == null || !joueur.getAbilities().instabuild) return InteractionResult.PASS;
		Level monde = contexte.getLevel();
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		BlockPos pos = contexte.getClickedPos();
		String message;
		if (monde.getBlockState(pos).getBlock() instanceof Courbe) message = enlever(monde, pos);
		else if (contexte.getClickedFace() != Direction.DOWN) message = "Compas : vise le dessous du plafond ou du linteau.";
		else message = tracer(monde, pos, joueur.getDirection(), joueur.isShiftKeyDown());
		joueur.displayClientMessage(Component.literal(message), true);
		return InteractionResult.SUCCESS;
	}

	/** Construit sous ce bloc et dit ce qui a ete fait. */
	public static String tracer(Level monde, BlockPos linteau, Direction regard, boolean voute) {
		Block plein = Equerre.forme(monde.getBlockState(linteau).getBlock(), "plein");
		Block arc = plein == null ? null : Equerre.forme(plein, "arc");
		Block aretes = plein == null ? null : Equerre.forme(plein, "voute");
		if (aretes == null && plein != null) aretes = Equerre.forme(plein, "voute_gres");
		BlockPos haut = linteau.below();
		if (!monde.getBlockState(haut).canBeReplaced()) return "Compas : il n'y a pas de vide ici.";
		Portee x = portee(monde, haut, Direction.Axis.X), z = portee(monde, haut, Direction.Axis.Z);
		if (voute && x != null && z != null && x.largeur == z.largeur && x.largeur >= 3) {
			if (aretes == null) return "Compas : ce matériau n'a pas de voûte d'arêtes.";
			return poser(monde, aretes(haut, x, z, (Courbe) aretes, plein), "Voûte d'arêtes de " + x.largeur + " blocs");
		}
		if (arc == null) return "Compas : ce matériau n'a pas d'arc.";
		// de preference l'ouverture que l'on regarde de face
		Direction.Axis axe = regard.getClockWise().getAxis();
		Portee ici = axe == Direction.Axis.X ? x : z, autre = axe == Direction.Axis.X ? z : x;
		if (ici == null || ici.largeur < 2 || voute && autre != null && autre.largeur >= 2 && autre.largeur < ici.largeur) {
			ici = autre;
			axe = axe == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X;
		}
		if (ici == null || ici.largeur < 2) return "Compas : il faut une ouverture de 2 à " + LARGEUR_MAX + " blocs entre deux appuis.";
		Map<BlockPos, BlockState> plan = new LinkedHashMap<>();
		int longueur = 0;
		if (!voute) {
			arc(plan, haut, axe, ici, (Courbe) arc, plein);
			return poser(monde, plan, "Arc de " + ici.largeur + " blocs");
		}
		Direction avant = axe == Direction.Axis.X ? Direction.SOUTH : Direction.EAST;
		for (Direction d : new Direction[] {avant, avant.getOpposite()}) {
			for (BlockPos p = d == avant ? haut : haut.relative(d); longueur < LONGUEUR_MAX; p = p.relative(d)) {
				if (!monde.getBlockState(p).canBeReplaced() || monde.getBlockState(p.above()).canBeReplaced() || !ici.equals(portee(monde, p, axe))) break;
				arc(plan, p, axe, ici, (Courbe) arc, plein);
				longueur++;
			}
		}
		return poser(monde, plan, "Voûte en berceau de " + ici.largeur + " blocs sur " + longueur);
	}

	private static Portee portee(Level monde, BlockPos p, Direction.Axis axe) {
		Direction moins = axe == Direction.Axis.X ? Direction.WEST : Direction.NORTH;
		int a = 0, b = 0;
		while (a <= LARGEUR_MAX && monde.getBlockState(p.relative(moins, a + 1)).canBeReplaced()) a++;
		while (b <= LARGEUR_MAX && monde.getBlockState(p.relative(moins.getOpposite(), b + 1)).canBeReplaced()) b++;
		int largeur = a + b + 1;
		return largeur > LARGEUR_MAX ? null : new Portee((axe == Direction.Axis.X ? p.getX() : p.getZ()) - a, largeur);
	}

	private static void arc(Map<BlockPos, BlockState> plan, BlockPos haut, Direction.Axis axe, Portee o, Courbe arc, Block plein) {
		int l = o.largeur, h = (l + 1) / 2;
		boolean x = axe == Direction.Axis.X;
		for (int n = 0; n < l; n++) for (int j = 0; j < h; j++) {
			boolean droite = n > l - 1 - n;
			int i = droite ? l - 1 - n : n;
			BlockState etat = arc.etat(l + "_" + i + "_" + j, (x ? 0 : 1) + (droite ? 2 : 0));
			if (etat == null && Math.hypot(i * 16 + 8 - l * 8, j * 16 + 8) > l * 8) etat = plein.defaultBlockState();
			int y = haut.getY() - (h - 1) + j;
			if (etat != null) plan.put(x ? new BlockPos(o.debut + n, y, haut.getZ()) : new BlockPos(haut.getX(), y, o.debut + n), etat);
		}
	}

	private static Map<BlockPos, BlockState> aretes(BlockPos haut, Portee px, Portee pz, Courbe voute, Block plein) {
		Map<BlockPos, BlockState> plan = new LinkedHashMap<>();
		int l = px.largeur, h = (l + 1) / 2;
		for (int nx = 0; nx < l; nx++) for (int nz = 0; nz < l; nz++) for (int j = 0; j < h; j++) {
			boolean est = nx > l - 1 - nx, sud = nz > l - 1 - nz;
			int i = est ? l - 1 - nx : nx, k = sud ? l - 1 - nz : nz;
			int tour = sud ? (est ? 2 : 3) : (est ? 1 : 0);
			// un quart de tour echange les deux colonnes
			BlockState etat = voute.etat(l + "_" + (tour % 2 == 0 ? i + "_" + k : k + "_" + i) + "_" + j, tour);
			if (etat == null && Math.max(courbe(i, l), courbe(k, l)) <= j * 16 + 8) etat = plein.defaultBlockState();
			if (etat != null) plan.put(new BlockPos(px.debut + nx, haut.getY() - (h - 1) + j, pz.debut + nz), etat);
		}
		return plan;
	}

	private static double courbe(int colonne, int largeur) {
		double r = largeur * 8, d = colonne * 16 + 8 - r;
		return Math.sqrt(r * r - d * d);
	}

	/** Ne remplace que le vide. */
	private static String poser(Level monde, Map<BlockPos, BlockState> plan, String quoi) {
		Map<BlockPos, BlockState> fait = new LinkedHashMap<>();
		plan.forEach((p, etat) -> {
			if (monde.getBlockState(p).canBeReplaced()) fait.put(p, etat);
		});
		fait.forEach((p, etat) -> monde.setBlock(p, etat, Block.UPDATE_ALL));
		if (fait.isEmpty()) return "Compas : pas de place.";
		JOURNAL.push(fait);
		if (JOURNAL.size() > MEMOIRE) JOURNAL.removeLast();
		return quoi + ". Clique dessus avec le compas pour l'enlever.";
	}

	/** Tout l'arc pose d'un coup, ou les morceaux qui se touchent si le jeu a ete relance depuis. */
	private static String enlever(Level monde, BlockPos pos) {
		for (Map<BlockPos, BlockState> fait : JOURNAL) {
			if (fait.get(pos) != monde.getBlockState(pos)) continue;
			fait.forEach((p, etat) -> {
				if (monde.getBlockState(p) == etat) monde.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
			});
			JOURNAL.remove(fait);
			return "Compas : enlevé.";
		}
		Block bloc = monde.getBlockState(pos).getBlock();
		Set<BlockPos> vus = new HashSet<>(Set.of(pos));
		List<BlockPos> file = new ArrayList<>(vus);
		for (int i = 0; i < file.size() && file.size() < 256; i++) {
			for (Direction d : Direction.values()) {
				BlockPos p = file.get(i).relative(d);
				if (monde.getBlockState(p).is(bloc) && vus.add(p)) file.add(p);
			}
		}
		for (BlockPos p : file) monde.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		return "Compas : morceaux enlevés.";
	}
}
