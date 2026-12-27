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
			});
			jeu.runOnClient(client -> client.options.hideGui = true);
			photo(jeu, solo, "v1-eventail", 1006.5, SOL + 0.6, 12.3, 180, -38);
			photo(jeu, solo, "v2-coupole", 1045.5, SOL + 0.6, 10.3, 180, -48);
			photo(jeu, solo, "v3-caissons", 1084, SOL + 0.6, 15.3, 180, -25);
			photo(jeu, solo, "v4-aretes", 1124.5, SOL + 0.6, 17.3, 180, -25);
			photo(jeu, solo, "p1-murs", 1210.5, SOL + 2, 14, 180, -4);
			photo(jeu, solo, "p2-au-mur", 1242, SOL + 3, 16, 180, -4);
			photo(jeu, solo, "p3-sols", 1234.5, SOL + 5, 20, 180, 28);
			photo(jeu, solo, "p4-escaliers", 1270, SOL + 4, 17, 180, 2);
			photo(jeu, solo, "p5-charpente", 1310.5, SOL + 0.5, 18.5, 180, -22);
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

	private static void oriente(ServerLevel monde, int x, int y, int z, String id, Direction face) {
		poser(monde, x, y, z, bloc(id).defaultBlockState().setValue(BlocOriente.FACE, face));
	}
}
