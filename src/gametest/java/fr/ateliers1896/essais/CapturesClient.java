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
	private static final String[] USURES = {"lisse", "patinee", "usee", "moellons_assises", "moellons", "tout_venant"};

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
			});
			jeu.runOnClient(client -> client.options.hideGui = true);
			photo(jeu, solo, "1-pierre-degrade", 22, SOL + 9, 27, 180, 0);
			photo(jeu, solo, "2-pierre-de-pres", 14, SOL + 5, 9, 160, 5);
			photo(jeu, solo, "3-formes", 115, SOL + 4, 9, 180, 24);
			photo(jeu, solo, "8-comparaison", 307.5, SOL + 0.6, 7, 180, 0);
			photo(jeu, solo, "9-lambris", 211.5, SOL + 0.2, 5.5, 215, 12);
			photo(jeu, solo, "4-salon", 209, SOL + 3, 13, 160, 0);
			photo(jeu, solo, "6-papier-peint", 211, SOL + 3.2, 6.5, 90, 0);
			photo(jeu, solo, "7-banc", 206.5, SOL + 0.3, 9.6, 125, 20);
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
				int teinte = borne(2.2 + h * 5.4 + colonne + hasard.nextGaussian() * 0.45, 1, 9);
				int usure = borne(4.7 - h * 4.4 + hasard.nextGaussian() * 0.45, 0, 5);
				poser(monde, x, SOL + y, 0, bloc("pierre_" + USURES[usure] + "_" + teinte).defaultBlockState());
			}
			for (int z = 1; z < 10; z++) poser(monde, x, SOL - 1, z, Blocks.GRASS_BLOCK.defaultBlockState());
		}
	}

	/** Nos pierres et la brique de pierre vanilla, cote a cote. */
	private static void comparer(ServerLevel monde) {
		String[] ids = {"pierre_lisse_5", "pierre_patinee_4", "pierre_usee_3", "pierre_moellons_2"};
		for (int x = 0; x < 15; x++) for (int y = 0; y < 4; y++) {
			poser(monde, 300 + x, SOL + y, 0, x % 6 < 3 && x < 12 || x >= 12 ? bloc(ids[x / 3 % 4]).defaultBlockState() : Blocks.STONE_BRICKS.defaultBlockState());
			if (y == 0) for (int z = 1; z < 5; z++) poser(monde, 300 + x, SOL - 1, z, Blocks.GRASS_BLOCK.defaultBlockState());
		}
	}

	private static int borne(double v, int min, int max) {
		return (int) Math.max(min, Math.min(max, Math.round(v)));
	}

	private static void formes(ServerLevel monde) {
		String[] noms = {"pierre_lisse_6", "pierre_moellons_4", "campan_vert", "brun_cire", "noyer_dore"};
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
		BlockState pierre = bloc("pierre_lisse_7").defaultBlockState(), parquet = bloc("parquet_brun").defaultBlockState(), bois = bloc("brun_cire").defaultBlockState();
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
			if (x < 5 || x >= 10) lambris(monde, x0 + x, 0, Direction.SOUTH);
			oriente(monde, x0 + x, SOL + h - 1, 0, "pierre_lisse_7_corniche", Direction.SOUTH);
		}
		for (int z = 1; z < p; z++) {
			// mur de gauche : papier peint au-dessus du lambris
			lambris(monde, x0, z, Direction.EAST);
			for (int y = 2; y < h - 1; y++) oriente(monde, x0, SOL + y, z, "papier_bleu_tenture", Direction.EAST);
			oriente(monde, x0, SOL + h - 1, z, "pierre_lisse_7_corniche", Direction.EAST);
			oriente(monde, x0 + l - 1, SOL + h - 1, z, "pierre_lisse_7_corniche", Direction.WEST);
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

	private static void lambris(ServerLevel monde, int x, int z, Direction face) {
		for (int y = 0; y < 2; y++) poser(monde, x, SOL + y, z, bloc("brun_cire_lambris").defaultBlockState().setValue(BlocOriente.FACE, face));
	}

	private static void oriente(ServerLevel monde, int x, int y, int z, String id, Direction face) {
		poser(monde, x, y, z, bloc(id).defaultBlockState().setValue(BlocOriente.FACE, face));
	}
}
