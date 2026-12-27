package fr.ateliers1896.essais;

import java.util.Random;

import fr.ateliers1896.Ateliers1896;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import fr.ateliers1896.blocs.BlocOriente;
import fr.ateliers1896.forme.Piece;

/** Construit de petites scenes dans le vrai jeu et les photographie. */
public class CapturesClient implements FabricClientGameTest {
	private static final int SOL = 100;
	private static final String[] USURES = {"lisse", "patinee", "usee", "moellons_assises", "moellons", "tout_venant", "cobble", "roche"};

	@Override
	public void runTest(ClientGameTestContext jeu) {
		try (TestSingleplayerContext solo = jeu.worldBuilder().create()) {
			solo.getServer().runCommand("gamemode spectator @a");
			solo.getServer().runCommand("time set 3000");
			solo.getServer().runOnServer(serveur -> {
				ServerLevel monde = serveur.overworld();
				mur(monde);
				formes(monde);
				salon(monde);
				comparer(monde);
				pavillon(monde);
				nuancier(monde);
				voutes(monde);
				ouvrages(monde);
				kits(monde);
				toiles(monde);
			});
			jeu.runOnClient(client -> client.options.hideGui = true);
			// comme un joueur : des fenetres montees bloc par bloc, puis les autres pieces ; rien ne doit sortir sans dessin
			for (int k = 0; k < 14; k++) {
				int rang = k;
				solo.getServer().runOnServer(serveur -> monter(serveur.overworld(), rang));
				if (k == 0) photo(jeu, solo, "u0-chantier", 1716, SOL + 7, 22, 180, -4);
				jeu.waitTicks(15);
			}
			jeu.waitTicks(60);
			photo(jeu, solo, "u1-grandes", 1716, SOL + 7, 22, 180, -4);
			photo(jeu, solo, "u2-large", 1745, SOL + 9, 22, 180, -4);
			photo(jeu, solo, "u3-biais", 1726, SOL + 2, 6, 130, -18);
			// deborder expres la reserve d'images : le menage doit rendre les places, et tout ce qui suit garder son dessin
			for (int k = 0; k < 17; k++) {
				int rang = k;
				solo.getServer().runOnServer(serveur -> {
					if (rang == 0) ouvrir(serveur.overworld(), 1723, 1, 12, 17);
					for (int l = 0; l < 12; l++) piece(serveur.overworld(), Piece.FENETRE_GOTHIQUE, 1723 + l, 1 + rang, -1, Direction.NORTH, fini("fenetre_gothique_pierre"));
				});
				jeu.waitTicks(15);
			}
			jeu.waitTicks(100);
			photo(jeu, solo, "u4-debordement", 1729, SOL + 9, 24, 180, -4);
			photo(jeu, solo, "t1-sol", 1607, SOL + 2.2, 11.5, 180, 24);
			photo(jeu, solo, "t2-fenetre-face", 1622.5, SOL + 2, 9, 180, -6);
			photo(jeu, solo, "t3-fenetre-biais", 1627, SOL + 1.2, 4, 125, -12);
			photo(jeu, solo, "t4-fenetre-haute", 1634.5, SOL + 7, 17, 180, -3);
			photo(jeu, solo, "t5-corniche", 1649, SOL + 2.2, 7, 145, -20);
			photo(jeu, solo, "t6-cadres", 1660, SOL + 1.5, 8, 180, 0);
			photo(jeu, solo, "t7-arches", 1677, SOL + 1.5, 12, 180, -5);
			photo(jeu, solo, "t8-arche-biais", 1673, SOL + 0.6, 4, 140, -14);
			photo(jeu, solo, "v1-eventail", 1006.5, SOL + 0.6, 12.3, 180, -38);
			photo(jeu, solo, "v2-coupole", 1045.5, SOL + 0.6, 10.3, 180, -48);
			photo(jeu, solo, "v3-caissons", 1084, SOL + 0.6, 15.3, 180, -25);
			photo(jeu, solo, "v4-aretes", 1124.5, SOL + 0.6, 17.3, 180, -25);
			photo(jeu, solo, "p1-murs", 1210.5, SOL + 2, 14, 180, -4);
			photo(jeu, solo, "p2-au-mur", 1242, SOL + 3, 16, 180, -4);
			photo(jeu, solo, "p3-sols", 1234.5, SOL + 5, 20, 180, 28);
			photo(jeu, solo, "p4-escaliers", 1270, SOL + 4, 17, 180, 2);
			photo(jeu, solo, "p5-charpente", 1310.5, SOL + 0.5, 18.5, 180, -22);
			photo(jeu, solo, "k1-salon", 1411, SOL + 1.8, 12.5, 180, 0);
			photo(jeu, solo, "k2-gothique", 1450.5, SOL + 0.6, 7, 180, 0);
			photo(jeu, solo, "k3-arches", 1492, SOL + 3, 24, 180, -4);
			photo(jeu, solo, "k4-plafonds", 1530, SOL + 0.2, 13, 180, -38);
			photo(jeu, solo, "k5-vitrail", 1408.5, SOL + 1.6, 4.5, 180, -8);
			photo(jeu, solo, "k6-galerie", 1551, SOL + 1.2, 11, 180, -14);
			String[] kits = {"tapis_rouge", "tapis_motif_bleu", "rideau_bordeaux", "rideau_retenu_vert", "lambrequin_ocre", "vitrail_lancette_brun_sobre", "vitrail_rosace_creme", "bibliotheque_brun", "bibliotheque_objet_globe_brun", "cheminee_cle_rose", "niche_platre", "trumeau_noyer", "encadrement_angle_brun", "colonne_murale_rose", "colonne_cannelee_brun", "plafond_solives_brun", "plafond_platre_platre", "arche_angle_grand_brun", "arche_oeil_rose", "troncon_coude_haut_noyer", "arche_lobes_pierre", "console_galerie_noyer", "cheminee_tablette_noir", "mur_gothique_brun_sobre"};
			for (int i = 0; i < kits.length; i++) solo.getServer().runCommand("summon minecraft:item_display " + (1304.5 + i % 8 * 1.6) + " " + (SOL + 18 - i / 8 * 1.6) + " 26 {item:{id:\"ateliers1896:" + kits[i] + "\"},transformation:{left_rotation:{axis:[0,1,0],angle:0.6f},right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.2f,1.2f,1.2f]},brightness:{sky:15,block:15}}");
			photo(jeu, solo, "k7-objets", 1310.1, SOL + 14.8, 34, 180, 0);
			String[] objets = {"panneau_mural_brun", "mur_incruste_miel", "mur_gothique_brun", "mur_plinthe_rose", "mur_cimaise_creme", "mur_corniche_brun", "mur_pilastre_rose", "mur_demi_lune_miel", "panneau_mural_incline_brun", "mur_moulure_incline_brun_cire", "mur_encadre_incline_campan_vert_dore", "colonne_en_faisceau_rose_bronze", "chapiteau_seul_rose_bronze", "dentelle_brun", "claustra_brun", "epis_brun", "crete_noyer", "rampe_brun", "balustrade_a_arcades_rose", "sol_losanges_dalles", "frise_entrelacs_frise_brune", "medaillon_frise_brune", "arc_vitre_brun", "poutre_noyer"};
			for (int i = 0; i < objets.length; i++) solo.getServer().runCommand("summon minecraft:item_display " + (1204.5 + i % 12 * 1.2) + " " + (SOL + 11 - i / 12 * 1.4) + " 12 {item:{id:\"ateliers1896:" + objets[i] + "\"},transformation:{left_rotation:{axis:[0,1,0],angle:0.6},right_rotation:[0,0,0,1],translation:[0,0,0],scale:[0.8,0.8,0.8]},brightness:{sky:15,block:15}}");
			photo(jeu, solo, "p7-objets", 1211.1, SOL + 9.2, 20, 180, 3);
			jeu.setScreen(fr.ateliers1896.client.MenuCompas::new);
			jeu.waitTicks(5);
			jeu.takeScreenshot("p6-menu");
			jeu.setScreen(() -> null);
		}
	}

	private static void photo(ClientGameTestContext jeu, TestSingleplayerContext solo, String nom, double x, double y, double z, float lacet, float tangage) {
		solo.getServer().runCommand("tp @a " + x + " " + y + " " + z + " " + lacet + " " + tangage);
		jeu.waitTicks(40);
		solo.getClientWorld().waitForChunksRender();
		jeu.takeScreenshot(TestScreenshotOptions.of(nom).withSize(1600, 1000).disableCounterPrefix());
	}

	private static Block bloc(String id) {
		return BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(id));
	}

	private static void poser(ServerLevel monde, int x, int y, int z, BlockState etat) {
		monde.setBlock(new BlockPos(x, y, z), etat, Block.UPDATE_ALL);
	}

	private static void mur(ServerLevel monde) {
		Random hasard = new Random(4);
		for (int x = 0; x < 44; x++) {
			double colonne = hasard.nextGaussian() * 0.25;
			for (int y = 0; y < 20; y++) {
				double h = y / 19.0;
				int teinte = borne(3 + h * 8 + colonne + hasard.nextGaussian() * 0.5, 1, 13);
				int usure = borne(5.3 - h * 5 + hasard.nextGaussian() * 0.45, 0, 5);
				poser(monde, x, SOL + y, 0, bloc("pierre_" + USURES[usure] + "_" + teinte).defaultBlockState());
			}
			for (int z = 1; z < 10; z++) poser(monde, x, SOL - 1, z, Blocks.GRASS_BLOCK.defaultBlockState());
		}
	}

	/** Nos pierres et la brique de pierre vanilla, cote a cote. */
	private static void comparer(ServerLevel monde) {
		String[] ids = {"pierre_lisse_7", "pierre_patinee_6", "pierre_usee_5", "pierre_moellons_4"};
		for (int x = 0; x < 15; x++) for (int y = 0; y < 4; y++) {
			poser(monde, 300 + x, SOL + y, 0, x % 6 < 3 && x < 12 || x >= 12 ? bloc(ids[x / 3 % 4]).defaultBlockState() : Blocks.STONE_BRICKS.defaultBlockState());
			if (y == 0) for (int z = 1; z < 5; z++) poser(monde, 300 + x, SOL - 1, z, Blocks.GRASS_BLOCK.defaultBlockState());
		}
	}

	private static int borne(double v, int min, int max) {
		return (int) Math.max(min, Math.min(max, Math.round(v)));
	}

	private static void formes(ServerLevel monde) {
		String[] noms = {"pierre_lisse_8", "pierre_moellons_6", "languedoc_rouge", "brun_cire", "menuiserie_bleue"};
		String[] formes = {"", "_escalier", "_dalle", "_dalle_v", "_muret", "_barriere", "_pilier", "_panneau", "_couches", "_quart", "_corniche", "_plinthe", "_colonne", "_balustrade", "_lambris", "_fenetre"};
		for (int x = 98; x < 132; x++) for (int z = -9; z < 5; z++) poser(monde, x, SOL - 1, z, Blocks.SMOOTH_STONE.defaultBlockState());
		for (int m = 0; m < noms.length; m++) {
			int x = 100;
			for (String forme : formes) {
				Block b = bloc(noms[m] + forme);
				if (b != Blocks.AIR) poser(monde, x, SOL, 2 - m * 2, b.defaultBlockState());
				x += 2;
			}
		}
	}

	private static void salon(ServerLevel monde) {
		int x0 = 200, l = 15, p = 13, h = 9;
		BlockState pierre = bloc("pierre_lisse_9").defaultBlockState(), parquet = bloc("parquet_brun").defaultBlockState(), bois = bloc("brun_cire").defaultBlockState(), boiserie = bloc("brun_cire_lambris").defaultBlockState();
		for (int x = -1; x <= l; x++) {
			for (int z = -1; z <= p; z++) {
				poser(monde, x0 + x, SOL - 1, z, parquet);
				poser(monde, x0 + x, SOL + h, z, bois);
			}
			for (int y = 0; y < h; y++) {
				boolean baie = x >= 5 && x < 10 && y >= 1 && y < 6;
				poser(monde, x0 + x, SOL + y, -1, baie ? bloc("brun_cire_fenetre").defaultBlockState() : pierre);
			}
		}
		for (int z = 0; z < p; z++) for (int y = 0; y < h; y++) {
			boolean baie = y >= 1 && y < 6 && (z >= 2 && z < 5 || z >= 8 && z < 11);
			poser(monde, x0 - 1, SOL + y, z, pierre);
			poser(monde, x0 + l, SOL + y, z, baie ? bloc("brun_cire_fenetre").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_AXIS, Direction.Axis.Z) : pierre);
		}
		for (int x = 0; x < l; x++) {
			for (int y = 0; y < 2 && (x < 5 || x >= 10); y++) poser(monde, x0 + x, SOL + y, -1, boiserie);
			oriente(monde, x0 + x, SOL + h - 1, 0, "pierre_lisse_9_corniche", Direction.SOUTH);
		}
		for (int z = 1; z < p; z++) {
			// mur de gauche : papier peint au-dessus du lambris
			for (int y = 0; y < h; y++) poser(monde, x0 - 1, SOL + y, z, y < 2 ? boiserie : bloc(z < 5 ? "papier_ovale_bleu" : z < 9 ? "papier_ovale_prune" : "papier_ovale_vert_or").defaultBlockState());
			for (int y = 0; y < 2; y++) if (z < 2 || z > 11 || z > 4 && z < 8) poser(monde, x0 + l, SOL + y, z, boiserie);
			oriente(monde, x0, SOL + h - 1, z, "pierre_lisse_9_corniche", Direction.EAST);
			oriente(monde, x0 + l - 1, SOL + h - 1, z, "pierre_lisse_9_corniche", Direction.WEST);
		}
		for (int x : new int[] {4, 10}) for (int y = 0; y < h; y++) poser(monde, x0 + x, SOL + y, 3, bloc("campan_vert_colonne").defaultBlockState());
		for (int x : new int[] {1, 2, 3, 11, 12, 13, 14}) poser(monde, x0 + x, SOL, 3, bloc("campan_vert_balustrade").defaultBlockState());
		for (int x = 1; x < l; x += 3) for (int z = 1; z < p; z += 3) poser(monde, x0 + x, SOL + h - 1, z, Blocks.LIGHT.defaultBlockState());
		// un banc de trois blocs contre le mur de gauche, un autre au milieu
		for (int z = 7; z < 10; z++) oriente(monde, x0 + 1, SOL, z, "banc_1900", Direction.EAST);
		for (int x = 6; x < 9; x++) oriente(monde, x0 + x, SOL, 6, "banc_1900", Direction.SOUTH);
		// une mise a jour generale raccorde bases, chapiteaux et angles
		for (BlockPos pos : BlockPos.betweenClosed(x0, SOL, 0, x0 + l - 1, SOL + h - 1, p - 1)) {
			BlockState etat = monde.getBlockState(pos);
			monde.setBlock(pos, Block.updateFromNeighbourShapes(etat, monde, pos), Block.UPDATE_ALL);
		}
	}

	/** Un pavillon de brique, chaine de pierre, toit d'ardoise et fenetres bleues. */
	private static void pavillon(ServerLevel monde) {
		int x0 = 400, l = 13, p = 7, h = 7;
		for (int x = -6; x < l + 6; x++) for (int z = -2; z < p + 9; z++) poser(monde, x0 + x, SOL - 1, z, bloc(z > p + 4 ? "pierre_cobble_6" : "pierre_cobble_8").defaultBlockState());
		for (int x = 0; x < l; x++) for (int z = 0; z < p; z++) for (int y = 0; y < h; y++) {
			if (x > 0 && x < l - 1 && z > 0 && z < p - 1) continue;
			boolean angle = (x < 1 + y % 2 || x >= l - 1 - y % 2) && (z == p - 1 || z == 0) || (x == 0 || x == l - 1) && (z < 1 + (y + 1) % 2 || z >= p - 1 - (y + 1) % 2);
			boolean baie = z == p - 1 && y >= 1 && y < 5 && (x >= 3 && x < 5 || x >= 8 && x < 10);
			boolean cadre = z == p - 1 && y >= 0 && y < 6 && (x >= 2 && x < 6 || x >= 7 && x < 11);
			String id = baie ? "menuiserie_bleue_fenetre" : y == 0 ? "pierre_grand_appareil_8" : angle || cadre ? "pierre_lisse_10" : x < 6 ? "brique_7" : "brique_5";
			poser(monde, x0 + x, SOL + y, z, bloc(id).defaultBlockState());
		}
		for (int x = 0; x < l; x++) oriente(monde, x0 + x, SOL + h - 1, p, "pierre_unie_10_corniche", Direction.SOUTH);
		for (int k = 0; k < 4; k++) for (int x = -1; x <= l; x++) {
			String id = x < 6 ? "toit_bleue_droite_4" : "toit_rouge_ecaille_6";
			poser(monde, x0 + x, SOL + h + k * 2, p - k, bloc(id).defaultBlockState());
			poser(monde, x0 + x, SOL + h + k * 2 + 1, p - k, bloc(id + "_escalier").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH));
		}
		for (int x = 0; x < 13; x++) for (int z = p + 5; z < p + 8; z++) poser(monde, x0 + x, SOL - 1, z, bloc("pierre_roche_7").defaultBlockState());
		// un mur echantillon par matiere
		String[] ids = {"pierre_unie_8", "pierre_grand_appareil_8", "pierre_lisse_8", "pierre_patinee_8", "pierre_usee_8", "pierre_moellons_assises_8", "pierre_moellons_8", "pierre_tout_venant_8", "pierre_cobble_8", "pierre_roche_8"};
		String[] ids2 = {"campan_vert", "languedoc_rouge", "marbre_pourpre", "toit_verte_droite_6", "toit_ocre_ecaille_8", "brique_3", "brique_7", "brique_11", "toit_prune_droite_6", "menuiserie_bleue"};
		for (int k = 0; k < 10; k++) for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) {
			poser(monde, 500 + k * 3 + x, SOL + y + 4, 0, bloc(ids[k]).defaultBlockState());
			poser(monde, 500 + k * 3 + x, SOL + y, 0, bloc(ids2[k]).defaultBlockState());
		}
	}

	/** Toutes les teintes, puis tous les papiers. */
	private static void nuancier(ServerLevel monde) {
		String[] lignes = {"pierre_lisse_", "pierre_cobble_", "pierre_roche_", "brique_", "toit_bleue_droite_", "toit_grise_droite_", "toit_verte_ecaille_", "toit_prune_droite_", "toit_rouge_ecaille_", "toit_ocre_droite_"};
		for (int k = 0; k < lignes.length; k++) for (int t = 0; t < 13; t++) for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++)
			poser(monde, 600 + t * 2 + x, SOL + (lignes.length - 1 - k) * 2 + y, 0, bloc(lignes[k] + (t + 1)).defaultBlockState());
		String[] couleurs = {"prune", "bleu", "vert", "rouge", "brun", "noir", "gris", "creme", "ocre", "rose", "turquoise", "bleu_or", "vert_or", "rouge_or", "noir_or", "creme_bleu"};
		for (int k = 0; k < 16; k++) for (int x = 0; x < 3; x++) for (int y = 0; y < 4; y++) for (int m = 0; m < 2; m++)
			poser(monde, 700 + k % 8 * 3 + x, SOL + 12 - k / 8 * 8 - m * 4 + y, 0, bloc("papier_ovale_" + couleurs[k]).defaultBlockState());
		for (int x = 0; x < 6; x++) for (int y = 0; y < 5; y++) poser(monde, 800 + x, SOL + y, 0, bloc("pierre_cobble_7").defaultBlockState());
		for (int x = 0; x < 4; x++) poser(monde, 800 + x, SOL, 3, bloc("pierre_patinee_8_balustrade").defaultBlockState());
		for (int y = 0; y < 4; y++) poser(monde, 805, SOL + y, 2, bloc("pierre_patinee_8_colonne").defaultBlockState());
		for (int x = -2; x < 9; x++) for (int z = 1; z < 8; z++) poser(monde, 800 + x, SOL - 1, z, bloc("pierre_cobble_5").defaultBlockState());
	}

	/** Une salle par forme, construite par le compas. */
	private static void voutes(ServerLevel monde) {
		String[] plafonds = {"brun_cire", "enduit_creme", "noyer_dore", "enduit_vert_de_gris"}, murs = {"marbre_breche_doree", "pierre_lisse_9", "marbre_rouge_royal", "marbre_breche_doree"};
		fr.ateliers1896.compas.Dessin.Forme[] formes = {fr.ateliers1896.compas.Dessin.Forme.EVENTAIL, fr.ateliers1896.compas.Dessin.Forme.COUPOLE, fr.ateliers1896.compas.Dessin.Forme.CAISSONS, fr.ateliers1896.compas.Dessin.Forme.ARETES};
		int[][] t = {{13, 13}, {11, 11}, {8, 16}, {9, 18}};
		for (int n = 0; n < 4; n++) {
			int x0 = 1000 + n * 40, lx = t[n][0], lz = t[n][1];
			for (int x = -1; x <= lx; x++) for (int z = -1; z <= lz; z++) for (int y = -1; y <= 11; y++) {
				boolean mur = x == -1 || z == -1 || x == lx || z == lz;
				if (y == -1) poser(monde, x0 + x, SOL + y, z, bloc("parquet_brun").defaultBlockState());
				else if (y == 11) poser(monde, x0 + x, SOL + y, z, bloc(plafonds[n]).defaultBlockState());
				else if (mur) poser(monde, x0 + x, SOL + y, z, bloc(murs[n]).defaultBlockState());
			}
			for (int x = 1; x < lx; x += 3) for (int z = 1; z < lz; z += 3) for (int y : new int[] {2, 6}) poser(monde, x0 + x, SOL + y, z, Blocks.LIGHT.defaultBlockState());
			BlockPos vise = new BlockPos(x0 + lx / 2, SOL + 11, lz / 2);
			Ateliers1896.JOURNAL.info(fr.ateliers1896.compas.Compas.construire(monde, vise, new fr.ateliers1896.compas.Compas.Emprise(x0, 0, x0 + lx - 1, lz - 1), formes[n], 100, null));
		}
	}

	private static BlockState[] mat(String... id) {
		BlockState[] m = new BlockState[4];
		for (int n = 0; n < 4; n++) m[n] = bloc(n < id.length ? id[n] : n == 3 ? "verre_nuit" : id[0]).defaultBlockState();
		return m;
	}

	private static void piece(ServerLevel monde, Piece p, int x, int y, int z, Direction regard, BlockState[] m) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, z), Direction.UP, regard, p, m);
		if (e != null) Ateliers1896.JOURNAL.warn("Piece refusee : {}", e);
	}

	private static BlockState[] fini(String id) {
		for (var o : fr.ateliers1896.pieces.PieceObjet.TOUS) if (BuiltInRegistries.ITEM.getKey(o).getPath().equals(id)) return o.matieres();
		throw new IllegalArgumentException(id);
	}

	private static void mural(ServerLevel monde, Piece p, int x, int y, BlockState[] m) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, 0), Direction.SOUTH, Direction.NORTH, p, m);
		if (e != null) Ateliers1896.JOURNAL.warn("Piece refusee : {}", e);
	}

	private static void rampant(ServerLevel monde, Piece p, int x, int y, BlockState[] m) {
		fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, -1), Direction.UP, Direction.NORTH, p, m, true, false);
	}

	/** Les memes scenes que les rendus : murs, pieces au mur, escalier, sols, charpente. */
	private static void ouvrages(ServerLevel monde) {
		BlockState pierre = bloc("pierre_lisse_9").defaultBlockState(), air = Blocks.AIR.defaultBlockState();
		BlockState[] b = fini("panneau_mural_brun"), bb = fini("panneau_mural_brun_sobre"), br = fini("panneau_mural_brun_bordeaux"), r = fini("panneau_mural_rose"), mi = fini("panneau_mural_miel"), co = fini("colonne_en_faisceau_rose_bronze"), an = fini("mur_moulure_incline_brun_cire"), en = fini("mur_encadre_incline_marbre_rouge_royal_dore"), da = fini("sol_losanges_dalles"), fi = fini("frise_entrelacs_frise_brune");
		Direction n = Direction.NORTH;
		for (int x = 1195; x < 1330; x++) for (int z = -8; z < 18; z++) piece(monde, Piece.SOL_LOSANGES, x, -1, z, n, da);
		// murs
		for (int x = 1200; x < 1221; x++) for (int y = 0; y < 7; y++) {
			int u = x - 1200, t = u / 5;
			var p = u % 5 == 0 ? Piece.PILASTRE : y == 0 ? Piece.PLINTHE : y == 6 ? Piece.CORNICHE : t == 0 ? y == 3 ? Piece.CIMAISE : Piece.PANNEAU : t == 1 ? Piece.GOTHIQUE : t == 2 ? y < 4 ? Piece.INCRUSTE : Piece.DEMI_LUNE : Piece.PANNEAU;
			piece(monde, p, x, y, 0, n, t == 2 ? u % 5 == 0 || y == 0 || y == 6 || y == 1 ? r : mi : b);
		}
		for (int x = 1200; x < 1206; x++) piece(monde, Piece.EPIS, x, 7, 0, n, bb);
		for (int x = 1215; x < 1221; x++) piece(monde, Piece.CRETE, x, 7, 0, n, bb);
		// pieces collees au mur
		for (int x = 1230; x < 1254; x++) for (int y = 0; y < 12; y++) poser(monde, x, SOL + y, -1, pierre);
		for (int x : new int[] {1230, 1237, 1244, 1253}) for (int y = 0; y < 8; y++) mural(monde, Piece.COLONNE, x, y, x > 1240 ? co : b);
		mural(monde, Piece.DENTELLE, 1233, 5, b);
		mural(monde, Piece.ACCOLADE, 1240, 4, b);
		mural(monde, Piece.DENTELLE, 1248, 4, co);
		for (int x = 1238; x < 1244; x++) for (int y = 1; y < 4; y++) mural(monde, Piece.CLAUSTRA, x, y, b);
		for (int x = 1230; x < 1254; x++) {
			mural(monde, Piece.FRISE_CERCLES, x, 8, b);
			mural(monde, x < 1244 ? Piece.EPIS : Piece.CRETE, x, 9, b);
		}
		for (int x : new int[] {1232, 1235}) mural(monde, Piece.CULOT, x, 2, b);
		for (int x : new int[] {1247, 1250}) mural(monde, Piece.CHAPITEAU_SUSPENDU, x, 2, co);
		// deux escaliers : panneaux nouveaux, puis anciens
		for (int e = 0; e < 2; e++) {
			int x0 = 1264 + e * 12;
			for (int i = -4; i < 7; i++) {
				int h = Math.max(0, i), x = x0 + i;
				for (int y = 0; y < 12; y++) poser(monde, x, SOL + y, -1, pierre);
				if (i >= 0) for (int z = 0; z < 3; z++) {
					for (int y = 0; y < i; y++) poser(monde, x, SOL + y, z, pierre);
					poser(monde, x, SOL + i, z, bloc("pierre_lisse_9_escalier").defaultBlockState().setValue(net.minecraft.world.level.block.StairBlock.FACING, Direction.EAST));
				}
				Piece[] l = e == 0 ? new Piece[] {Piece.PLINTHE, Piece.PANNEAU, Piece.PANNEAU, Piece.CIMAISE} : new Piece[] {Piece.PLINTHE, Piece.LAMBRIS, Piece.LAMBRIS, Piece.ENCADRE, Piece.ENCADRE};
				for (int k = 0; k < l.length; k++) {
					BlockState[] m = l[k] == Piece.CIMAISE ? br : l[k] == Piece.LAMBRIS ? an : l[k] == Piece.ENCADRE ? en : b;
					if (i >= 0) rampant(monde, l[k], x, h + k, m);
					// a plat, les vrais anciens blocs
					else if (l[k] == Piece.LAMBRIS) poser(monde, x, SOL + k, -1, bloc("brun_cire_lambris").defaultBlockState());
					else if (l[k] == Piece.ENCADRE) poser(monde, x, SOL + k, -1, bloc("marbre_rouge_royal_dore_cadre").defaultBlockState());
					else piece(monde, l[k], x, k, -1, n, m);
				}
				if (i >= 0) piece(monde, e == 0 ? Piece.RAMPE : Piece.BALUSTRADE, x, i + 1, 2, n, e == 0 ? b : co);
			}
		}
		// sols
		for (int x = 1225; x < 1245; x++) for (int z = 2; z < 18; z++) {
			int u = x - 1227, w = z - 4;
			boolean a = u >= 0 && u < 6 && w >= 0 && w < 9, bord = a && (u == 0 || u == 5 || w == 0 || w == 8), o = u >= 8 && u < 15 && w >= 1 && w < 6;
			if (a || o) {
				poser(monde, x, SOL - 1, z, air);
				piece(monde, bord ? Piece.FRISE_ENTRELACS : a ? Piece.SOL_OPUS : Piece.MEDAILLON, x, -1, z, n, a && !bord ? da : fi);
			}
		}
		// charpente
		for (int x = 0; x < 13; x++) for (int z = 0; z < 20; z++) for (int y = 0; y < 11; y++) if (x == 0 || x == 12 || z == 0) poser(monde, 1304 + x, SOL + y, z, pierre);
		for (int x = 1305; x < 1316; x++) for (int z = 1; z < 20; z++) {
			piece(monde, Piece.PLANCHER, x, 10, z, n, bb);
			if (z % 5 == 3) piece(monde, Piece.POUTRE, x, 9, z, Direction.EAST, bb);
		}
		for (int z = 3; z < 20; z += 5) for (int x : new int[] {1305, 1315}) {
			for (int y = 0; y < 9; y++) piece(monde, y == 4 || y == 8 ? Piece.COLLIER : Piece.POTEAU, x, y, z, n, bb);
			piece(monde, Piece.ARC_CHARPENTE, x == 1305 ? 1307 : 1313, 5, z, n, bb);
		}
	}

	private static void kit(ServerLevel monde, Piece p, int x, int y, int z, Direction face, BlockState[] m) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, z), face, face.getAxis().isHorizontal() ? face : Direction.NORTH, p, m);
		if (e != null) Ateliers1896.JOURNAL.warn("Kit refuse : {}", e);
	}

	private static void variante(ServerLevel monde, Piece p, int x, int y, int z, Direction regard, BlockState[] m, boolean sens, int v) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, z), Direction.UP, regard, p, m, false, sens, v);
		if (e != null) Ateliers1896.JOURNAL.warn("Piece refusee : {}", e);
	}

	/** Le salon des rendus, un mur gothique, des arches en kit, six plafonds, une galerie. */
	private static void kits(ServerLevel monde) {
		Direction n = Direction.NORTH;
		BlockState papier = bloc("papier_ovale_vert").defaultBlockState(), pierre = bloc("pierre_lisse_9").defaultBlockState(), parquet = bloc("parquet_brun").defaultBlockState(), lampe = Blocks.LIGHT.defaultBlockState();
		BlockState[] b = fini("encadrement_pied_brun_sobre"), o = fini("encadrement_pied_brun"), rose = fini("cheminee_pied_rose"), pl = fini("niche_platre"), t = fini("colonne_murale_brun"), k = fini("arche_angle_brun");
		int x0 = 1400, l = 22, h = 8, p = 13;
		for (int x = -1; x <= l; x++) for (int z = -1; z <= p; z++) {
			poser(monde, x0 + x, SOL - 1, z, parquet);
			if (z < p) piece(monde, Piece.PLAFOND_SOLIVES, x0 + x, h, z, n, b);
		}
		for (int x = 0; x < l; x++) for (int y = 0; y < h; y++) {
			boolean baie = x > 6 && x < 10 && y > 1 && y < 6, montant = (x == 6 || x == 10) && y < 7, niche = (x == 18 || x == 19) && y > 0 && y < 5, foyer = x > 12 && x < 16 && y < 2;
			if (baie) continue;
			if (foyer) piece(monde, Piece.FOYER, x0 + x, y, -1, n, rose);
			else if (montant) piece(monde, y == 0 ? Piece.ENCADREMENT_PIED : y == 6 ? Piece.ENCADREMENT_ANGLE : Piece.ENCADREMENT_MONTANT, x0 + x, y, -1, n, o);
			else if (x > 6 && x < 10 && (y == 6 || y == 1)) piece(monde, y == 1 ? Piece.ENCADREMENT_APPUI : x == 8 ? Piece.ENCADREMENT_CLE : Piece.ENCADREMENT_LINTEAU, x0 + x, y, -1, n, o);
			else if (niche) piece(monde, Piece.NICHE, x0 + x, y, -1, n, pl);
			else if (y == h - 1) piece(monde, Piece.CORNICHE, x0 + x, y, -1, n, b);
			else if (y < 2) poser(monde, x0 + x, SOL + y, -1, bloc("brun_cire_lambris").defaultBlockState());
			else poser(monde, x0 + x, SOL + y, -1, papier);
		}
		for (int z = 0; z < p; z++) for (int y = 0; y < h; y++) for (int s = 0; s < 2; s++) {
			int x = s == 0 ? x0 - 1 : x0 + l;
			if (y == h - 1) piece(monde, Piece.CORNICHE, x, y, z, s == 0 ? Direction.WEST : Direction.EAST, b);
			else poser(monde, x, SOL + y, z, y < 2 ? bloc("brun_cire_lambris").defaultBlockState() : papier);
		}
		// colonnes logees dans le mur : deux dans les angles, une au milieu
		for (int x : new int[] {0, 11, l - 1}) for (int y = 0; y < h - 1; y++) {
			poser(monde, x0 + x, SOL + y, -1, Blocks.AIR.defaultBlockState());
			piece(monde, x == 11 ? Piece.COLONNE_MURALE : Piece.COLONNE_MURALE_CARREE, x0 + x, y, -1, n, t);
		}
		for (int x = 7; x < 10; x++) for (int y = 2; y < 6; y++) piece(monde, x < 9 && y > 3 ? Piece.VITRAIL_ROSACE : Piece.VITRAIL_LANCETTE, x0 + x, y, -1, n, b);
		for (int x = 1; x < 5; x++) for (int y = 0; y < 7; y++) {
			boolean objet = x == 2 && y == 3 || x == 4 && y == 5 || x == 3 && y == 1;
			variante(monde, y == 0 ? Piece.PLACARD : y == 6 ? Piece.CORNICHE : objet ? Piece.BIBLIOTHEQUE_OBJET : Piece.BIBLIOTHEQUE, x0 + x, y, 0, n, b, false, (x + y) % 3);
		}
		for (int y = 5; y >= 0; y--) for (int s = 0; s < 2; s++) variante(monde, y < 2 ? Piece.RIDEAU_RETENU : Piece.RIDEAU, x0 + 6 + 4 * s, y, 0, n, o, s == 1, 0);
		for (int x = 6; x < 11; x++) variante(monde, Piece.LAMBREQUIN, x0 + x, 6, 0, n, o, false, 0);
		for (int x : new int[] {12, 16}) for (int y = 0; y < 3; y++) piece(monde, y == 0 ? Piece.CHEMINEE_PIED : y == 1 ? Piece.CHEMINEE_JAMBAGE : Piece.CHEMINEE_TETE, x0 + x, y, 0, n, rose);
		for (int x = 13; x < 16; x++) {
			piece(monde, x == 14 ? Piece.CHEMINEE_CLE : Piece.CHEMINEE_LINTEAU, x0 + x, 2, 0, n, rose);
			for (int y = 4; y < 7; y++) piece(monde, Piece.TRUMEAU, x0 + x, y, -1, n, o);
		}
		for (int x = 12; x < 17; x++) piece(monde, Piece.CHEMINEE_TABLETTE, x0 + x, 3, 0, n, rose);
		piece(monde, Piece.SOCLE, x0 + 18, 0, 0, n, rose);
		for (int x = 5; x < 17; x++) for (int z = 3; z < 9; z++) piece(monde, (x == 10 || x == 11) && (z == 5 || z == 6) ? Piece.TAPIS_MOTIF : Piece.TAPIS, x0 + x, 0, z, n, b);
		for (int x = 1; x < l; x += 4) for (int z = 2; z < p; z += 4) poser(monde, x0 + x, SOL + 5, z, lampe);
		// mur gothique entre deux lambris, puis en creme
		for (int x = 0; x < 16; x++) for (int y = 0; y < 5; y++) {
			if (x < 3 || x > 6 && x < 9) poser(monde, 1443 + x, SOL + y, 0, bloc("brun_cire_lambris").defaultBlockState());
			else piece(monde, Piece.GOTHIQUE, 1443 + x, y, 0, n, x < 9 ? b : fini("mur_gothique_creme"));
		}
		for (int x = 1440; x < 1465; x++) for (int z = 0; z < 10; z++) poser(monde, x, SOL - 1, z, parquet);
		// arches : anse de panier, lobes, grande arche
		for (int x = 1470; x < 1515; x++) for (int z = -2; z < 14; z++) poser(monde, x, SOL - 1, z, pierre);
		int[] piliers = {1472, 1479, 1484, 1501};
		for (int x : piliers) for (int y = 0; y < (x < 1484 ? 6 : 11); y++) poser(monde, x, SOL + y, 0, pierre);
		for (int s = 0; s < 2; s++) {
			Direction d = s == 0 ? Direction.EAST : Direction.WEST;
			int u = s == 0 ? 1 : -1, a = s == 0 ? 1473 : 1478, c = s == 0 ? 1480 : 1483, g = s == 0 ? 1485 : 1500;
			kit(monde, Piece.ARCHE_MONTANT, a, 2, 0, d, k);
			kit(monde, Piece.ARCHE_ANGLE_GRAND, a, 3, 0, d, k);
			kit(monde, Piece.ARCHE_LINTEAU, a + 2 * u, 4, 0, d, k);
			kit(monde, Piece.ARCHE_LOBES, c, 3, 0, d, k);
			kit(monde, Piece.TRONCON_MONTANT, g, 0, 0, d, k);
			kit(monde, Piece.TRONCON_DEPART, g, 1, 0, Direction.UP, k);
			kit(monde, Piece.TRONCON_COUDE_HAUT, g + u, 1, 0, d, k);
			kit(monde, Piece.TRONCON_COUDE_BAS, g + 2 * u, 3, 0, d, k);
			kit(monde, Piece.TRONCON_ARRIVEE, g + 6 * u, 7, 0, d, k);
		}
		// plafonds
		Piece[] f = {Piece.PLAFOND_GRANDS, Piece.PLAFOND_PETITS, Piece.PLAFOND_VOLIGES, Piece.PLAFOND_LOSANGES, Piece.PLAFOND_PLATRE};
		for (int x = 0; x < 30; x++) for (int z = 0; z < 9; z++) piece(monde, f[x / 6], 1515 + x, 5, z, n, x < 24 ? b : pl);
		for (int x = 1515; x < 1545; x += 3) for (int z = 0; z < 9; z += 3) poser(monde, x, SOL + 1, z, lampe);
		// galerie
		for (int x = 0; x < 10; x++) {
			for (int y = 0; y < 8; y++) poser(monde, 1546 + x, SOL + y, -1, papier);
			piece(monde, Piece.RIVE_GALERIE, 1546 + x, 4, 0, n, o);
			piece(monde, Piece.RAMPE, 1546 + x, 5, 0, n, o);
			if (x % 3 == 0) piece(monde, Piece.CONSOLE_GALERIE, 1546 + x, 3, 0, n, o);
			for (int z = 0; z < 8; z++) poser(monde, 1546 + x, SOL - 1, z, parquet);
		}
	}

	/** Les pieces de la 0.13 : une image composee par face. */
	private static void toiles(ServerLevel monde) {
		Direction n = Direction.NORTH;
		BlockState[] parquet = fini("sol_hongrie_parquet"), noyer = fini("sol_hongrie_noyer"), brun = fini("fenetre_gothique_brun_sobre"), pierre = fini("arche_cintre_pierre"), or = fini("cadre_perles_dore");
		BlockState mur = bloc("papier_ovale_vert").defaultBlockState(), blond = bloc("pierre_grand_appareil_5").defaultBlockState(), panneau = bloc("brun_cire_lambris").defaultBlockState(), sol = bloc("parquet_brun").defaultBlockState();
		for (int x = 1599; x < 1690; x++) for (int z = 0; z < 14; z++) poser(monde, x, SOL - 1, z, sol);
		// sol : renfoncement et pilier, puis noyer
		for (int x = 0; x < 14; x++) for (int z = 0; z < 10; z++) {
			boolean trou = x > 9 && z < 3 || x == 4 && z == 4 || x == 5 && z == 4;
			if (trou) poser(monde, 1600 + x, SOL - 1, z, blond);
			else piece(monde, Piece.SOL_HONGRIE, 1600 + x, -1, z, n, x < 9 || z < 6 ? parquet : noyer);
		}
		for (int x = 1599; x < 1690; x++) for (int y = 0; y < (x > 1630 && x < 1640 ? 23 : 9); y++) poser(monde, x, SOL + y, -1, x < 1618 || x > 1640 && x < 1668 ? y == 0 ? panneau : mur : x < 1641 ? x < 1626 ? panneau : blond : blond);
		// fenetres : 3 x 5 dans un mur de panneaux, 5 x 20, peinte en pierre
		ouvrir(monde, 1621, 1, 3, 5);
		piece(monde, Piece.FENETRE_GOTHIQUE, 1622, 2, -1, n, brun, true);
		ouvrir(monde, 1632, 1, 5, 20);
		piece(monde, Piece.FENETRE_GOTHIQUE, 1634, 2, -1, n, fini("fenetre_gothique_pierre"), true);
		// corniche : angle rentrant et angle saillant
		for (int x = 1643; x < 1652; x++) for (int z = 0; z < 8; z++) poser(monde, x, SOL + 5, z, bloc("brun_cire_champ").defaultBlockState());
		for (int y = 0; y < 5; y++) {
			for (int z = 0; z < 8; z++) poser(monde, 1642, SOL + y, z, mur);
			for (int x = 1647; x < 1652; x++) poser(monde, x, SOL + y, 0, mur);
		}
		for (int z = 0; z < 7; z++) piece(monde, Piece.CORNICHE_LEGERE, 1643, 4, z, n, fini("corniche_legere_brun_sobre"));
		for (int x = 1644; x < 1652; x++) piece(monde, Piece.CORNICHE_LEGERE, x, 4, x < 1647 ? 0 : 1, n, fini("corniche_legere_brun_sobre"));
		piece(monde, Piece.CORNICHE_LEGERE, 1646, 4, 1, n, fini("corniche_legere_brun_sobre"));
		for (int x = 1644; x < 1652; x += 3) poser(monde, x, SOL, 6, Blocks.SEA_LANTERN.defaultBlockState());
		// cadres vides
		int[][] c = {{1654, 1, 1, 1}, {1656, 1, 2, 3}, {1660, 2, 4, 2}, {1666, 1, 1, 4}};
		for (int[] q : c) for (int x = 0; x < q[2]; x++) for (int y = 0; y < q[3]; y++) mural(monde, Piece.CADRE_PERLES, q[0] + x, q[1] + y, or);
		// arches de 3, 5 et 8
		int[][] a = {{1670, 3, 4}, {1674, 5, 6}, {1680, 8, 7}};
		for (int[] q : a) {
			ouvrir(monde, q[0], 0, q[1], q[2]);
			piece(monde, Piece.ARCHE_CINTRE, q[0] + 1, 0, -1, n, q[1] == 5 ? fini("arche_cintre_brun_sobre") : pierre);
		}
	}

	/** Deux fenetres de 5 et 9 de large montees d'une rangee a la fois, et une de 12 x 18 d'un coup. */
	private static void monter(ServerLevel monde, int k) {
		Direction n = Direction.NORTH;
		if (k == 0) {
			BlockState mur = bloc("brun_cire_lambris").defaultBlockState();
			for (int x = 1700; x < 1760; x++) for (int y = -1; y < 21; y++) for (int z = y < 0 ? 0 : -1; z < (y < 0 ? 14 : 0); z++) poser(monde, x, SOL + y, z, mur);
			ouvrir(monde, 1704, 1, 5, 14);
			ouvrir(monde, 1712, 1, 9, 14);
			ouvrir(monde, 1739, 1, 12, 18);
			piece(monde, Piece.FENETRE_GOTHIQUE, 1744, 3, -1, n, fini("fenetre_gothique_brun_sobre"), true);
		}
		for (int l = 0; l < 14; l++) if (l < 5 || l > 7 && l < 17) piece(monde, Piece.FENETRE_GOTHIQUE, 1704 + l, 1 + k, -1, n, fini(l < 5 ? "fenetre_gothique_pierre" : "fenetre_gothique_brun_sobre"));
		for (int l = 14; l < 17; l++) piece(monde, Piece.FENETRE_GOTHIQUE, 1704 + l, 1 + k, -1, n, fini("fenetre_gothique_brun_sobre"));
	}

	private static void ouvrir(ServerLevel monde, int x0, int y0, int l, int h) {
		for (int x = 0; x < l; x++) for (int y = 0; y < h; y++) poser(monde, x0 + x, SOL + y0 + y, -1, Blocks.AIR.defaultBlockState());
	}

	private static void piece(ServerLevel monde, Piece p, int x, int y, int z, Direction regard, BlockState[] m, boolean accroupi) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, z), Direction.UP, regard, p, m, false, accroupi);
		if (e != null) Ateliers1896.JOURNAL.warn("Piece refusee : {}", e);
	}

	private static void oriente(ServerLevel monde, int x, int y, int z, String id, Direction face) {
		poser(monde, x, y, z, bloc(id).defaultBlockState().setValue(BlocOriente.FACE, face));
	}
}
