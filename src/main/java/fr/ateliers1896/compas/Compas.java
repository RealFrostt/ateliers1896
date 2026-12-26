package fr.ateliers1896.compas;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.Equerre;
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
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;

/**
 * Clic dans le vide : le menu des formes. Clic sur un plafond, un mur, un linteau ou un escalier : construit.
 * Accroupi : choisit deux coins. Clic sur un ouvrage : l'enlever. Le bloc de l'autre main fait les nervures, ou les vitres si c'est du verre.
 */
public class Compas extends Item {
	public static final int TAILLE_MAX = 48;
	public static final int[] HAUTEURS = {100, 75, 50, 130};
	public static final String[] NOMS_HAUTEURS = {"normale", "basse", "très basse", "élancée"};
	/** Longueur de chaine des lustres, pour les memes quatre reglages. */
	private static final int[] CHAINES = {1, 3, 6, 0};
	private static final Map<UUID, Reglage> REGLAGES = new HashMap<>();
	/** Ouvre le menu ; rempli par le client. */
	public static Runnable menu = () -> { };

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

	/** Le joueur a choisi dans le menu. */
	public static void choisir(Player joueur, String forme, int hauteur) {
		Reglage r = reglage(joueur);
		r.forme = Dessin.Forme.lire(forme);
		r.hauteur = Math.clamp(hauteur, 0, HAUTEURS.length - 1);
		r.coin = null;
		dire(joueur, r.forme.nom + " : clic droit sur " + r.forme.famille.cible + ".");
	}

	private static void dire(Player joueur, String texte) {
		joueur.displayClientMessage(Component.literal(texte), true);
	}

	@Override
	public InteractionResult use(Level monde, Player joueur, InteractionHand main) {
		if (!joueur.getAbilities().instabuild) return InteractionResult.PASS;
		if (monde.isClientSide()) menu.run();
		return InteractionResult.SUCCESS;
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		Player joueur = contexte.getPlayer();
		if (joueur == null || !joueur.getAbilities().instabuild) return InteractionResult.PASS;
		Level monde = contexte.getLevel();
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		BlockPos pos = contexte.getClickedPos();
		Direction face = contexte.getClickedFace();
		Reglage r = reglage(joueur);
		if (monde.getBlockEntity(pos) instanceof VouteEntite v) {
			dire(joueur, "Compas : " + enlever(monde, pos, v.ouvrage()) + " blocs enlevés.");
			return InteractionResult.SUCCESS;
		}
		Dessin.Famille famille = r.forme.famille;
		boolean bon = switch (famille) {
			case MUR -> face.getAxis().isHorizontal();
			case ESCALIER -> monde.getBlockState(pos).getBlock() instanceof StairBlock;
			default -> face == Direction.DOWN;
		};
		if (!bon) {
			dire(joueur, r.forme.nom + " : vise " + famille.cible + ". Clic dans le vide pour changer de forme.");
			return InteractionResult.SUCCESS;
		}
		BlockState autre = joueur.getItemInHand(contexte.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND).getItem() instanceof BlockItem b ? b.getBlock().defaultBlockState() : null;
		BlockPos coin = null;
		if (joueur.isShiftKeyDown() && (famille == Dessin.Famille.PLAFOND || famille == Dessin.Famille.MUR && r.forme != Dessin.Forme.APPLIQUE)) {
			if (r.coin == null || !r.coin.closerThan(pos, TAILLE_MAX * 2)) {
				r.coin = pos;
				dire(joueur, "Compas : premier coin. Toujours accroupi, clique sur le coin opposé.");
				return InteractionResult.SUCCESS;
			}
			coin = r.coin;
		}
		r.coin = null;
		dire(joueur, construire(monde, pos, face, contexte.getHorizontalDirection(), r.forme, r.hauteur, autre, coin));
		return InteractionResult.SUCCESS;
	}

	/** Construit la forme a l'endroit vise et dit ce qui a ete fait. coin : second angle choisi a la main, ou null. */
	public static String construire(Level monde, BlockPos vise, Direction face, Direction regard, Dessin.Forme forme, int reglage, BlockState autre, BlockPos coin) {
		return switch (forme.famille) {
			case PLAFOND -> construire(monde, vise, coin == null ? plafond(monde, vise.below()) : new Emprise(Math.min(coin.getX(), vise.getX()), Math.min(coin.getZ(), vise.getZ()), Math.max(coin.getX(), vise.getX()), Math.max(coin.getZ(), vise.getZ())), forme, HAUTEURS[reglage], autre);
			case LUMIERE -> lumiere(monde, vise, forme, reglage, autre);
			case OUVERTURE -> ouverture(monde, vise, regard, forme, autre);
			case MUR -> mur(monde, vise, face, forme, autre, coin);
			case ESCALIER -> escalier(monde, vise, face, forme, autre);
		};
	}

	private static int quarts(Direction depart, Direction arrivee) {
		int t = 0;
		for (Direction d = depart; d != arrivee; d = d.getClockWise()) t++;
		return t;
	}

	/** Pose les morceaux. x du dessin suit l'est tourne de tour quarts, z suit le sud tourne de meme. */
	private static String batir(Level monde, Dessin d, BlockPos origine, int tour, boolean miroir, BlockState[] matieres) {
		Direction x = Direction.EAST, z = Direction.SOUTH;
		for (int t = 0; t < tour; t++) {
			x = x.getClockWise();
			z = z.getClockWise();
		}
		if (miroir) x = x.getOpposite();
		if (origine.getY() < monde.getMinY() || origine.getY() + d.rangs > monde.getMaxY()) return "Compas : pas assez de hauteur.";
		long ouvrage = monde.getGameTime() << 24 ^ origine.asLong();
		int poses = 0;
		for (int i = 0; i < d.lx; i++) for (int k = 0; k < d.lz; k++) for (int j = 0; j < d.rangs; j++) {
			BlockPos p = origine.relative(x, i).relative(z, k).above(j);
			if (!monde.getBlockState(p).canBeReplaced()) continue;
			Morceau m = new Morceau(d, i, k, j, matieres);
			if (m.vide()) continue;
			monde.setBlock(p, Ateliers1896.VOUTE.defaultBlockState().setValue(Voute.TOUR, tour).setValue(Voute.MIROIR, miroir).setValue(Voute.LUMIERE, m.eclaire()), Block.UPDATE_CLIENTS);
			if (monde.getBlockEntity(p) instanceof VouteEntite v) v.definir(m, ouvrage);
			poses++;
		}
		if (poses == 0) return "Compas : pas de place.";
		return d.forme.nom + " : " + d.lx + " × " + (d.lz > 1 ? d.lz + ", " : "") + d.rangs + (d.lz > 1 ? " de haut" : "") + ". Clique dessus pour l'enlever.";
	}

	private static boolean verre(BlockState etat) {
		return etat != null && !etat.canOcclude();
	}

	private static BlockState[] matieres(BlockState champ, BlockState nervure, BlockState filet, BlockState autre) {
		return new BlockState[] {champ, nervure, bloc("enduit_canard", champ), filet, verre(autre) ? autre : bloc("verre_ambre", Blocks.YELLOW_STAINED_GLASS.defaultBlockState())};
	}

	/** Le bloc de l'autre main s'il est plein et opaque, sinon rien. */
	private static BlockState choisi(Level monde, BlockPos p, BlockState autre) {
		return autre != null && !verre(autre) && autre.isCollisionShapeFullBlock(monde, p) ? autre : null;
	}

	private static String lumiere(Level monde, BlockPos vise, Dessin.Forme forme, int reglage, BlockState autre) {
		int cote = forme == Dessin.Forme.LANTERNE ? 1 : forme == Dessin.Forme.LUSTRE_ROUE ? 3 : 5, ly = (cote + 1) / 2 + CHAINES[reglage];
		BlockState metal = choisi(monde, vise, autre), defaut = bloc("laiton_vieilli", Blocks.GOLD_BLOCK.defaultBlockState());
		if (metal == null) metal = defaut;
		return batir(monde, new Dessin(forme, cote, ly, cote, 100, 0), vise.offset(-cote / 2, -ly, -cote / 2), 0, false, matieres(metal, metal, bloc("laiton", defaut), autre));
	}

	private static String ouverture(Level monde, BlockPos vise, Direction regard, Dessin.Forme forme, BlockState autre) {
		BlockPos p = vise.below();
		Direction droite = regard.getAxis() == Direction.Axis.Z ? Direction.EAST : Direction.SOUTH;
		int avant = portee(monde, p, droite.getOpposite()), lx = avant + portee(monde, p, droite) + 1, ly = 0;
		while (ly < TAILLE_MAX && monde.getBlockState(p.below(ly)).canBeReplaced()) ly++;
		boolean porte = forme == Dessin.Forme.CLOISON || forme == Dessin.Forme.PORTAIL || forme == Dessin.Forme.VERRIERE_PORTE;
		int l = forme == Dessin.Forme.VERRIERE_PORTE ? 5 : porte ? 3 : 1, h = forme == Dessin.Forme.VERRIERE_PORTE ? 4 : porte ? 3 : 2;
		if (lx < l || ly < h) return forme.nom + " : il faut une ouverture d'au moins " + l + " × " + h + " (ici " + lx + " × " + ly + ").";
		if (lx > TAILLE_MAX) return "Compas : " + TAILLE_MAX + " blocs de côté au plus.";
		BlockState mur = monde.getBlockState(vise), bois = choisi(monde, vise, autre);
		if (bois == null) bois = bloc("brun_cire", Blocks.DARK_OAK_PLANKS.defaultBlockState());
		if (forme == Dessin.Forme.CLOISON || forme == Dessin.Forme.PORTAIL || !mur.isCollisionShapeFullBlock(monde, vise)) mur = bois;
		return batir(monde, new Dessin(forme, lx, ly, 1, 100, 0), p.below(ly - 1).relative(droite, -avant), quarts(Direction.EAST, droite), false, matieres(mur, bois, bloc("dorure", bois), autre));
	}

	private static boolean adosse(Level monde, BlockPos p, Direction face) {
		return monde.getBlockState(p).canBeReplaced() && !monde.getBlockState(p.relative(face.getOpposite())).canBeReplaced();
	}

	private static String mur(Level monde, BlockPos vise, Direction face, Dessin.Forme forme, BlockState autre, BlockPos coin) {
		BlockState champ = monde.getBlockState(vise), bois = choisi(monde, vise, autre);
		if (!champ.isCollisionShapeFullBlock(monde, vise)) return "Compas : vise un bloc plein.";
		int tour = quarts(Direction.SOUTH, face);
		Direction droite = face.getCounterClockWise();
		BlockPos p = vise.relative(face);
		if (forme == Dessin.Forme.APPLIQUE) {
			BlockState metal = bois == null ? bloc("laiton_vieilli", Blocks.GOLD_BLOCK.defaultBlockState()) : bois;
			return batir(monde, new Dessin(forme, 1, 1, 1, 100, 0), p, tour, false, matieres(metal, metal, bloc("laiton", metal), autre));
		}
		int gauche = 0, large = 0, bas = 0, haut = 0;
		if (coin != null) {
			BlockPos ecart = coin.subtract(vise);
			if (ecart.get(face.getAxis()) != 0) return "Compas : les deux coins doivent être sur le même mur.";
			int u = ecart.get(droite.getAxis()) * droite.getAxisDirection().getStep(), v = ecart.getY();
			gauche = Math.max(0, -u);
			large = Math.max(0, u);
			bas = Math.max(0, -v);
			haut = Math.max(0, v);
		} else {
			while (large < TAILLE_MAX && adosse(monde, p.relative(droite, large + 1), face)) large++;
			while (gauche < TAILLE_MAX && adosse(monde, p.relative(droite, -gauche - 1), face)) gauche++;
			while (haut < TAILLE_MAX && rangee(monde, p.above(haut + 1), droite, gauche, large, face)) haut++;
			while (bas < TAILLE_MAX && rangee(monde, p.below(bas + 1), droite, gauche, large, face)) bas++;
		}
		int lx = gauche + large + 1, ly = bas + haut + 1;
		if (lx > TAILLE_MAX || ly > TAILLE_MAX) return "Compas : " + TAILLE_MAX + " blocs de côté au plus. Accroupi, choisis deux coins.";
		if (lx < 2 || ly < 2) return forme.nom + " : il faut un mur d'au moins 2 × 2 (ici " + lx + " × " + ly + ").";
		if (bois == null) bois = bloc("brun_cire", champ);
		return batir(monde, new Dessin(forme, lx, ly, 1, 100, 0), p.below(bas).relative(droite, -gauche), tour, false, matieres(champ, bois, bloc("dorure", bois), autre));
	}

	private static boolean rangee(Level monde, BlockPos p, Direction droite, int gauche, int large, Direction face) {
		for (int u = -gauche; u <= large; u++) if (!adosse(monde, p.relative(droite, u), face)) return false;
		return true;
	}

	private static boolean marche(Level monde, BlockPos p, Direction monte) {
		BlockState e = monde.getBlockState(p);
		return e.getBlock() instanceof StairBlock && e.getValue(StairBlock.HALF) == Half.BOTTOM && e.getValue(StairBlock.FACING) == monte;
	}

	private static String escalier(Level monde, BlockPos vise, Direction face, Dessin.Forme forme, BlockState autre) {
		BlockState e = monde.getBlockState(vise);
		Direction monte = e.getValue(StairBlock.FACING);
		if (!marche(monde, vise, monte)) return "Compas : vise un escalier à l'endroit.";
		boolean cote = face.getAxis().isHorizontal() && face.getAxis() != monte.getAxis();
		if (forme == Dessin.Forme.RAMPE_LAMBRIS && !cote) return forme.nom + " : vise le côté de l'escalier.";
		BlockPos p = vise;
		while (vise.getY() - p.getY() < TAILLE_MAX && marche(monde, p.relative(monte, -1).below(), monte)) p = p.relative(monte, -1).below();
		int n = 1;
		while (n < TAILLE_MAX && marche(monde, p.relative(monte, n).above(n), monte)) n++;
		if (n < 2) return "Compas : il faut au moins 2 marches qui se suivent.";
		BlockState bois = choisi(monde, vise, autre);
		if (bois == null) {
			Block plein = Equerre.plein(e.getBlock());
			bois = plein == null ? bloc("brun_cire", Blocks.DARK_OAK_PLANKS.defaultBlockState()) : plein.defaultBlockState();
		}
		int tour = cote ? quarts(Direction.SOUTH, face) : quarts(Direction.EAST, monte);
		boolean miroir = cote && face.getCounterClockWise() != monte;
		return batir(monde, new Dessin(forme, n, n + 3, 1, 100, cote ? 1 : 0), cote ? p.relative(face) : p, tour, miroir, matieres(bois, bois, bloc("dorure", bois), autre));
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
		BlockState nervure = choisi(monde, vise, autre);
		if (nervure == null) nervure = nervure(champ, forme.ordinal() >= Dessin.Forme.PLATS.ordinal());
		return batir(monde, dessin, new BlockPos(e.x0, vise.getY() - dessin.rangs, e.z0), 0, false, matieres(champ, nervure, bloc("dorure", champ), autre));
	}

	private static BlockState bloc(String id, BlockState sinon) {
		return BuiltInRegistries.BLOCK.getOptional(Ateliers1896.id(id)).map(Block::defaultBlockState).orElse(sinon);
	}

	/** Une nervure qui va avec la matiere, quand rien n'est tenu dans l'autre main. */
	private static BlockState nervure(BlockState champ, boolean charpente) {
		String id = BuiltInRegistries.BLOCK.getKey(champ.getBlock()).getPath();
		if (charpente && !id.equals("brun_cire")) return bloc("brun_cire", champ);
		if (id.startsWith("enduit")) return bloc("gres_rouge_5", champ);
		if (id.equals("noyer_dore")) return bloc("brun_cire", champ);
		if (id.equals("brun_cire")) return bloc("noyer_dore", champ);
		return champ;
	}

	/** Tout ce que le meme clic a pose, meme en plusieurs morceaux separes : la place de chaque bloc donne celle des autres. */
	public static int enlever(Level monde, BlockPos depart, long ouvrage) {
		if (!(monde.getBlockEntity(depart) instanceof VouteEntite v)) return 0;
		Morceau m = v.morceau();
		if (m == null) {
			monde.setBlock(depart, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
			return 1;
		}
		Direction x = Direction.EAST, z = Direction.SOUTH;
		for (int t = v.getBlockState().getValue(Voute.TOUR); t > 0; t--) {
			x = x.getClockWise();
			z = z.getClockWise();
		}
		if (v.getBlockState().getValue(Voute.MIROIR)) x = x.getOpposite();
		BlockPos origine = depart.relative(x, -m.i).relative(z, -m.k).below(m.j);
		int n = 0;
		for (int i = 0; i < m.dessin.lx; i++) for (int k = 0; k < m.dessin.lz; k++) for (int j = 0; j < m.dessin.rangs; j++) {
			BlockPos p = origine.relative(x, i).relative(z, k).above(j);
			if (!(monde.getBlockEntity(p) instanceof VouteEntite w) || w.ouvrage() != ouvrage) continue;
			monde.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
			n++;
		}
		return n;
	}
}
