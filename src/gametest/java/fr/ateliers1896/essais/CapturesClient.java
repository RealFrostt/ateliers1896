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
			photo(jeu, solo, "o1-verrieres", 1212, SOL + 3, 9, 180, 0);
			photo(jeu, solo, "o2-cloison", 1230, SOL + 2, 9, 180, 0);
			photo(jeu, solo, "o3-salle", 1266.5, SOL + 1, 18, 180, -15);
			photo(jeu, solo, "o4-rampes", 1312, SOL + 3, 13, 180, 0);
			photo(jeu, solo, "o5-verres", 1349, SOL + 3, 8, 180, 0);
			jeu.setScreen(fr.ateliers1896.client.MenuCompas::new);
			jeu.waitTicks(5);
			jeu.takeScreenshot("o6-menu");
			jeu.setScreen(() -> null);
			photo(jeu, solo, "1-pierre-degrade", 22, SOL + 9, 27, 180, 0);
			photo(jeu, solo, "2-pierre-de-pres", 14, SOL + 5, 9, 160, 5);
			photo(jeu, solo, "3-formes", 115, SOL + 4, 9, 180, 24);
			photo(jeu, solo, "8-comparaison", 307.5, SOL + 0.6, 7, 180, 0);
			photo(jeu, solo, "9-lambris", 211.5, SOL + 0.2, 4.5, 215, 12);
			photo(jeu, solo, "4-salon", 209, SOL + 3, 13, 160, 0);
			photo(jeu, solo, "6-papier-peint", 210, SOL + 2.6, 7, 90, 0);
			photo(jeu, solo, "7-banc", 206.5, SOL + 0.3, 9.6, 125, 20);
			photo(jeu, solo, "10-pavillon", 410, SOL + 4, 20, 165, 0);
			photo(jeu, solo, "11-echantillons", 515, SOL + 1.9, 13, 180, 0);
			photo(jeu, solo, "12-fenetre", 405.5, SOL + 1, 10.5, 150, 0);
			photo(jeu, solo, "13-teintes", 613, SOL + 8.4, 15.5, 180, 0);
			photo(jeu, solo, "14-papiers", 712, SOL + 6.4, 13.5, 180, 0);
			photo(jeu, solo, "15-cobble", 802.5, SOL + 1.4, 7, 175, 8);
			photo(jeu, solo, "5-boiserie-de-pres", 207.5, SOL + 0.8, 5.5, 145, 0);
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

	private static void compas(ServerLevel monde, int x, int y, int z, Direction face, fr.ateliers1896.compas.Dessin.Forme f, int reglage, BlockState autre) {
		Ateliers1896.JOURNAL.info(fr.ateliers1896.compas.Compas.construire(monde, new BlockPos(x, y, z), face, Direction.NORTH, f, reglage, autre, null));
	}

	/** Les formes ajourees : un mur d'ouvertures, une salle, un escalier. */
	private static void ouvrages(ServerLevel monde) {
		BlockState pierre = bloc("pierre_lisse_9").defaultBlockState(), bois = bloc("brun_cire").defaultBlockState(), breche = bloc("marbre_breche_doree").defaultBlockState(), sol = bloc("parquet_brun").defaultBlockState();
		for (int x = 1200; x < 1240; x++) for (int z = -6; z < 16; z++) poser(monde, x, SOL - 1, z, sol);
		for (int x = 1200; x < 1240; x++) for (int y = 0; y < 10; y++) poser(monde, x, SOL + y, 0, pierre);
		int[][] trous = {{1202, 9, 8}, {1213, 7, 7}, {1222, 5, 7}, {1229, 9, 4}};
		fr.ateliers1896.compas.Dessin.Forme[] f = {fr.ateliers1896.compas.Dessin.Forme.VERRIERE_PORTE, fr.ateliers1896.compas.Dessin.Forme.VERRIERE, fr.ateliers1896.compas.Dessin.Forme.LANCETTES, fr.ateliers1896.compas.Dessin.Forme.CLOISON};
		for (int n = 0; n < 4; n++) {
			for (int x = 0; x < trous[n][1]; x++) for (int y = 0; y < trous[n][2]; y++) poser(monde, trous[n][0] + x, SOL + y, 0, Blocks.AIR.defaultBlockState());
			compas(monde, trous[n][0] + 2, SOL + trous[n][2], 0, Direction.DOWN, f[n], 0, n == 2 ? bloc("verre_canard").defaultBlockState() : null);
		}
		// une salle a charpente, murs lambrisses, lustres
		for (int x = 0; x < 13; x++) for (int z = 0; z < 20; z++) for (int y = -1; y < 11; y++) {
			boolean mur = x == 0 || x == 12 || z == 0 || z == 19;
			if (y == -1 || y == 10 || mur) poser(monde, 1260 + x, SOL + y, z, y == -1 ? sol : y == 10 ? bois : breche);
		}
		compas(monde, 1266, SOL + 10, 9, Direction.DOWN, fr.ateliers1896.compas.Dessin.Forme.CHARPENTE, 1, null);
		fr.ateliers1896.compas.Compas.construire(monde, new BlockPos(1261, SOL, 0), Direction.SOUTH, Direction.NORTH, fr.ateliers1896.compas.Dessin.Forme.ARCATURE, 0, null, new BlockPos(1271, SOL + 4, 0));
		for (int z : new int[] {5, 11}) compas(monde, 1266, SOL + 10, z, Direction.DOWN, z == 5 ? fr.ateliers1896.compas.Dessin.Forme.LUSTRE_BRAS : fr.ateliers1896.compas.Dessin.Forme.LUSTRE_ROUE, 1, null);
		// un escalier, une rampe de chaque sorte
		for (int x = 1300; x < 1326; x++) for (int z = -8; z < 14; z++) poser(monde, x, SOL - 1, z, sol);
		for (int n = 0; n < 3; n++) for (int i = 0; i < 6; i++) for (int z = 0; z < 3; z++) {
			int x = 1301 + n * 8 + i;
			for (int y = 0; y < i; y++) poser(monde, x, SOL + y, -z, pierre);
			poser(monde, x, SOL + i, -z, bloc("pierre_lisse_9_escalier").defaultBlockState().setValue(net.minecraft.world.level.block.StairBlock.FACING, Direction.EAST));
		}
		compas(monde, 1303, SOL + 2, 0, Direction.UP, fr.ateliers1896.compas.Dessin.Forme.RAMPE, 0, bois);
		compas(monde, 1311, SOL + 2, 0, Direction.SOUTH, fr.ateliers1896.compas.Dessin.Forme.RAMPE_PLEINE, 0, bois);
		compas(monde, 1319, SOL + 2, 0, Direction.SOUTH, fr.ateliers1896.compas.Dessin.Forme.RAMPE_LAMBRIS, 0, bois);
		String[] verres = {"ambre", "canard", "nuit", "bouteille", "prune", "laiteux"};
		for (int n = 0; n < 6; n++) for (int k = 0; k < 3; k++) for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) poser(monde, 1340 + n * 3 + x, SOL + k * 3 + y, 0, bloc("verre_" + verres[n] + new String[] {"", "_losanges", "_carreaux"}[k]).defaultBlockState());
	}

	private static void oriente(ServerLevel monde, int x, int y, int z, String id, Direction face) {
		poser(monde, x, y, z, bloc(id).defaultBlockState().setValue(BlocOriente.FACE, face));
	}
}
