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
				toiles(monde);
				lot2(monde);
				meubles(monde);
				rattaches(monde);
				lampes(monde);
				bibliotheque(monde);
				bureau(monde);
				unie(monde);
				suite(monde);
			});
			jeu.runOnClient(client -> client.options.hideGui = true);
			solo.getServer().runOnServer(serveur -> {
				ServerLevel monde = serveur.overworld();
				BlockPos r = new BlockPos(1975, SOL + 2, 0);
				monde.getBlockState(r).useWithoutItem(monde, null, new net.minecraft.world.phys.BlockHitResult(r.getCenter(), Direction.SOUTH, r, false));
			});
			for (int i = 0; i < 4; i++) photo(jeu, solo, "m" + (i + 1) + "-meubles", 2411 + 30 * i, SOL + 5.5, 9, 180, 24);
			photo(jeu, solo, "m5-reglages", 2538, SOL + 4.2, 6.4, 180, 32);
			photo(jeu, solo, "m8-dos", 2404, SOL + 1.6, -13.2, 0, 24);
			photo(jeu, solo, "m6-teintes", 2562, SOL + 3.2, 8.4, 180, 16);
			photo(jeu, solo, "m7-murs", 2592, SOL + 6, 16, 180, 8);
			photo(jeu, solo, "n1-rattaches", 2714, SOL + 9, 25, 180, 26);
			photo(jeu, solo, "n2-tapis-rond", 2746, SOL + 8, 7, 180, 48);
			photo(jeu, solo, "n3-corniche", 2776.5, SOL + 1.6, 3.4, 150, -24);
			photo(jeu, solo, "n4-chaises", 2714, SOL + 2.6, 20, 180, 10);
			photo(jeu, solo, "n6-armoires", 2705, SOL + 2.2, -2.6, 180, 6);
			photo(jeu, solo, "n7-bureaux", 2711, SOL + 3.4, 11, 180, 18);
			photo(jeu, solo, "o3-poele", 3012.3, SOL + 2.2, 2.6, 142, 26);
			photo(jeu, solo, "o4-lits", 3041.5, SOL + 1.9, 4.2, 180, 26);
			photo(jeu, solo, "o5-banquier", 3009.2, SOL + 1.9, 0.6, 180, 16);
			photo(jeu, solo, "n8-pieds", 2722, SOL + 0.6, 14, 172, -4);
			photo(jeu, solo, "p1-bureau", 3404.5, SOL + 2.6, 8.4, 180, 6);
			photo(jeu, solo, "s1-boiseries", 3444, SOL + .2, 4.4, 180, 0);
			photo(jeu, solo, "s2-boiseries", 3452, SOL + .2, 4.4, 180, 0);
			photo(jeu, solo, "t1-unie", 3603.6, SOL + .4, 4.9, 180, 3);
			photo(jeu, solo, "t2-unie", 3602.7, SOL + .1, 2.9, 150, 8);
			photo(jeu, solo, "t3-lampes", 3625, SOL + .5, 2.9, 180, 8);
			photo(jeu, solo, "t4-cadres", 3626, SOL + 1.2, 6.5, 180, 0);
			photo(jeu, solo, "t7-blocs", 3612, SOL + .6, 5.2, 180, 2);
			photo(jeu, solo, "u1-livres", 3664.6, SOL + .5, 3.6, 180, 14);
			photo(jeu, solo, "u2-vitrines", 3672.6, SOL + .3, 4.4, 180, 2);
			photo(jeu, solo, "u3-cheminee", 3681, SOL + .3, 5.2, 180, 2);
			photo(jeu, solo, "u4-biblio", 3688, SOL + .9, 2.6, 160, 14);
			photo(jeu, solo, "u5-biblio", 3688.5, SOL + .5, 5.4, 180, 0);
			photo(jeu, solo, "u6-decor", 3668.4, SOL + .5, 2.6, 180, 16);
			photo(jeu, solo, "p2-table", 3404.7, SOL + 2.0, 5.0, 176, 32);
			photo(jeu, solo, "r1-ranges", 3417.5, SOL + 0.3, 14.4, 0, 4);
			photo(jeu, solo, "r2-ranges", 3421.5, SOL + 0.3, 14.4, 0, 4);
			photo(jeu, solo, "p3-vitrines", 3407.4, SOL + 1.4, 3.0, 190, 6);
			photo(jeu, solo, "p4-the", 3405.8, SOL + 1.8, 4.6, 262, 16);
			photo(jeu, solo, "p5-corniche", 3404.6, SOL + 1.8, 4.2, 145, -36);
			photo(jeu, solo, "p6-livres", 3404.6, SOL + 1.8, 4.6, 112, 14);
			for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) photo(jeu, solo, "q" + (i * 3 + k + 1) + "-objets", 3416 + 4 * k, SOL + .6, 2.0 + 2 * i, 180, 24);
			photo(jeu, solo, "b1-nef", 3193.5, SOL + 3.2, 0.5, -90, -6);
			photo(jeu, solo, "b2-galerie", 3201.5, SOL + 9.6, 8.6, -118, 8);
			photo(jeu, solo, "b3-bas-cote", 3201, SOL + 1.8, -6.6, -112, 2);
			photo(jeu, solo, "b4-table", 3201.5, SOL + 1.6, 3.6, -122, 12);
			photo(jeu, solo, "b5-plafond", 3207.5, SOL + 1.2, -7, -150, -48);
			photo(jeu, solo, "b6-pupitres", 3209.6, SOL + 2.2, 4.4, -128, 16);
			solo.getServer().runCommand("time set 18000");
			photo(jeu, solo, "q0-lampes", 3416.5, SOL + .6, 2.4, 180, 14);
			photo(jeu, solo, "u7-nuit", 3681, SOL + .3, 5.2, 180, 2);
			photo(jeu, solo, "u8-nuit", 3694.6, SOL + .5, 3.2, 180, 12);
			photo(jeu, solo, "t5-nuit", 3603.6, SOL + .4, 4.9, 180, 3);
			photo(jeu, solo, "p8-nuit", 3404.5, SOL + 2.4, 8, 180, 8);
			photo(jeu, solo, "b7-nuit", 3194.5, SOL + 2.6, 0.5, -90, -4);
			photo(jeu, solo, "b8-nuit-lecture", 3203.4, SOL + 1.7, -5.4, 160, 8);
			photo(jeu, solo, "o1-lampes", 3007, SOL + 2.6, 5.5, 180, 8);
			photo(jeu, solo, "o2-reverberes", 3027, SOL + 2.8, 9, 180, 2);
			solo.getServer().runCommand("time set 3000");
			solo.getServer().runOnServer(serveur -> {
				ServerLevel monde = serveur.overworld();
				Block sol = Ateliers1896.PIECES.get(Piece.SOL_HONGRIE);
				for (int x = 0; x < 96; x++) for (int z = 0; z < 96; z++) monde.setBlock(new BlockPos(2850 + x, SOL - 1, z - 80), sol.defaultBlockState(), Block.UPDATE_CLIENTS);
				long t = System.nanoTime();
				int n = 0;
				for (int k = 0; k < 5; k++) for (int x = 0; x < 96; x++) for (int z = 0; z < 96; z++) n += fr.ateliers1896.pieces.PieceBloc.facettes(monde, new BlockPos(2850 + x, SOL - 1, z - 80)).size();
				Ateliers1896.JOURNAL.info("CHARGE SOL : 9216 blocs lus en {} ms, {} faces", (System.nanoTime() - t) / 5e6, n / 5);
			});
			photo(jeu, solo, "n5-grand-sol", 2898, SOL + 14, 24, 180, 28);
			// le grand sol contre le meme en planches du jeu, puis on degage la vue
			jeu.waitTicks(80);
			int hongrie = jeu.computeOnClient(c -> c.getFps());
			for (Block b : new Block[] {Blocks.OAK_PLANKS, Blocks.AIR}) {
				solo.getServer().runOnServer(serveur -> {
					for (int x = 0; x < 96; x++) for (int z = 0; z < 96; z++) serveur.overworld().setBlock(new BlockPos(2850 + x, SOL - 1, z - 80), b.defaultBlockState(), Block.UPDATE_CLIENTS);
				});
				jeu.waitTicks(120);
				int f = jeu.computeOnClient(c -> c.getFps());
				Ateliers1896.JOURNAL.info("CHARGE SOL : {} images par seconde en point de Hongrie, {} avec {}", hongrie, f, b);
			}
			charge(jeu, solo);
			photo(jeu, solo, "w1-tapis", 1817, SOL + 17, 22, 180, 58);
			photo(jeu, solo, "w2-balustrades", 1866, SOL + 4, 13, 180, 14);
			photo(jeu, solo, "w3-colonnes", 1908, SOL + 3.4, 11, 180, 2);
			photo(jeu, solo, "y1-colonnes", 2158, SOL + 3, 13, 180, 4);
			photo(jeu, solo, "y2-tapis-plats", 2172, SOL + 3.5, 14, 180, 4);
			photo(jeu, solo, "y3-cheminee", 1965, SOL + 1, 4.2, 180, -12);
			photo(jeu, solo, "y4-escalier", 1936.5, SOL + 5, 4.4, 160, 24);
			photo(jeu, solo, "x4-colonnade", 1884, SOL + 3, 12, 180, 2);
			photo(jeu, solo, "x5-dessus", 1882.5, SOL + 8, 3.2, 180, 42);
			photo(jeu, solo, "x6-plafond", 2047, SOL + 2.5, 6, 90, -48);
			photo(jeu, solo, "x1-chapiteau", 1906.5, SOL + 5.4, 6.2, 180, 28);
			photo(jeu, solo, "x2-escalier", 1936, SOL + 4, 12, 180, 4);
			photo(jeu, solo, "x3-escalier-gothique", 1937.5, SOL + 6.5, 6.5, 180, 14);
			photo(jeu, solo, "w4-meubles", 1962, SOL + 3.4, 10, 180, 0);
			photo(jeu, solo, "w5-cadres-rideaux", 1990, SOL + 3.4, 11, 180, 0);
			photo(jeu, solo, "w6-plafonds", 2031, SOL + 1, 9, 180, -40);
			photo(jeu, solo, "w7-arches", 2080, SOL + 4, 19, 180, 0);
			photo(jeu, solo, "w8-sols", 2128, SOL + 9, 17, 180, 42);
			photo(jeu, solo, "t6-cadres", 1660, SOL + 1.5, 8, 180, 0);
		}
	}

	private static BlockState tourne(Block b, Direction f) {
		return b.defaultBlockState().setValue(fr.ateliers1896.meubles.Meuble.FACE, f);
	}

	/** Tous les meubles en rangs, face a la camera, puis des meubles teints et des murs en grande texture. */
	private static void meubles(ServerLevel monde) {
		int x = 2400, z = 0;
		for (int i = 2395; i < 2620; i++) for (int k = -16; k < 24; k++) poser(monde, i, SOL - 1, k, bloc("parquet_brun").defaultBlockState());
		for (int i = 2395; i < 2550; i++) for (int k = 0; k < 7; k++) poser(monde, i, SOL + k, -14, bloc("papier_ovale_creme").defaultBlockState());
		int rang = 0;
		for (fr.ateliers1896.meubles.Meuble m : Ateliers1896.MEUBLES) {
			if (m.desc.onglet == 4) continue;
			int l = m.desc.joint == 1 || m.desc.sorte.equals("centre") ? 3 : 1, pas = m.desc.id.startsWith("tapis") ? 6 : l + 1;
			if (x + pas > 2400 + 30 * (rang / 3) + 25) {
				rang++;
				x = 2400 + 30 * (rang / 3);
				z = -10 + 6 * (rang % 3);
			}
			if (rang == 0) z = -10;
			for (int i = 0; i < (m.desc.joint == 1 ? 3 : 1); i++) {
				BlockPos p = new BlockPos(x + i + (m.desc.sorte.equals("centre") ? 1 : 0), SOL + (m.desc.sorte.equals("mur") ? 1 : 0), z);
				monde.setBlock(p, tourne(m, Direction.SOUTH), Block.UPDATE_ALL);
				m.completer(monde, p, tourne(m, Direction.SOUTH));
			}
			x += pas;
		}
		String[] noms = {"canape_sculpte", "chaise_velours", "fauteuil_club", "banquette", "commode"};
		int[] c = {0x7288ae, 0xb05a4e, 0xd6b870, 0x8a749c, 0x504a48};
		for (int i = 2550; i < 2575; i++) for (int k = 0; k < 7; k++) poser(monde, i, SOL + k, -3, bloc("velours_green").defaultBlockState());
		for (int r = 0; r < 2; r++) for (int i = 0; i < 5; i++) {
			fr.ateliers1896.meubles.Meuble m = (fr.ateliers1896.meubles.Meuble) bloc(noms[i]);
			BlockPos p = new BlockPos(2553 + 4 * i, SOL, 4 * r);
			for (int k = 0; k < (m.desc.joint == 1 ? 2 : 1); k++) monde.setBlock(p.offset(k, 0, 0), tourne(m, Direction.SOUTH), Block.UPDATE_ALL);
			for (int k = 0; k < (m.desc.joint == 1 ? 2 : 1); k++) for (int n = 0; n < m.desc.matieres.length; n++) if (!m.desc.noms[n].isEmpty() && !m.desc.matieres[n].equals("or")) m.teindre(monde, p.offset(k, 0, 0), n, m.desc.matieres[n].equals("bois") ? r == 0 ? -1 : c[(i + 2) % 5] : c[(i + r) % 5]);
		}
		monde.setBlock(new BlockPos(2571, SOL, 1), tourne(bloc("vase_bleu"), Direction.SOUTH), Block.UPDATE_ALL);
		monde.setBlock(new BlockPos(2571, SOL + 1, 1), tourne(bloc("bouquet"), Direction.SOUTH), Block.UPDATE_ALL);
		// bureau centre sur sa chaise, objets sur une table basse, tapis rond dans le sol
		fr.ateliers1896.meubles.Meuble bu = (fr.ateliers1896.meubles.Meuble) bloc("bureau_ministre");
		BlockPos pb = new BlockPos(2540, SOL, -2);
		monde.setBlock(pb, tourne(bu, Direction.SOUTH), Block.UPDATE_ALL);
		bu.completer(monde, pb, tourne(bu, Direction.SOUTH));
		bu.decaler(monde, pb, true);
		monde.setBlock(pb.offset(0, 0, 1), tourne(bloc("chaise_cuir"), Direction.NORTH), Block.UPDATE_ALL);
		monde.setBlock(pb.above(), tourne(bloc("grimoire"), Direction.SOUTH), Block.UPDATE_ALL);
		monde.setBlock(new BlockPos(2535, SOL, 0), tourne(bloc("table_basse"), Direction.SOUTH), Block.UPDATE_ALL);
		monde.setBlock(new BlockPos(2535, SOL + 1, 0), tourne(bloc("service_the"), Direction.SOUTH), Block.UPDATE_ALL);
		for (int i = 0; i < 5; i++) for (int k = 0; k < 5; k++) poser(monde, 2533 + i, SOL - 1, -2 + k, Blocks.AIR.defaultBlockState());
		for (int i = 0; i < 5; i++) for (int k = 0; k < 5; k++) piece(monde, Piece.TAPIS_ROND_NUIT_PLEIN, 2533 + i, -1, -2 + k, Direction.NORTH, fini("tapis_rond_nuit_plein_parquet"));
		String[] murs = {"pierre_unie_5", "pierre_moellons_4", "papier_ovale_bleu_or", "bois_peint_blue", "brun_cire", "velours_red", "campan"};
		for (int i = 0; i < 28; i++) for (int k = 0; k < 9; k++) poser(monde, 2578 + i, SOL + k, 0, bloc(murs[i / 4]).defaultBlockState());
	}

	/** Meubles bord a bord, tapis rond dans un point de Hongrie, corniche et colonne d'angle. */
	private static void rattaches(ServerLevel monde) {
		Direction n = Direction.NORTH;
		for (int x = 2690; x < 2800; x++) for (int z = -14; z < 24; z++) poser(monde, x, SOL - 1, z, bloc("parquet_brun").defaultBlockState());
		// chaque ligne : un seul, deux, puis trois du meme meuble
		String[][] rangs = {{"armoire_gothique", "vitrine", "bureau_gothique"}, {"fauteuil_club", "commode", "console"}, {"lit_simple", "lit_baldaquin", "table_ronde"}, {"bureau_ministre", "chaise_velours", "canape_sculpte"}};
		for (int r = 0; r < 4; r++) {
			int x = 2696;
			for (String nom : rangs[r]) {
				fr.ateliers1896.meubles.Meuble m = (fr.ateliers1896.meubles.Meuble) bloc(nom);
				for (int fois = 1; fois <= 3; fois++) {
					for (int k = 0; k < fois; k++) {
						BlockPos p = new BlockPos(x++, SOL, -8 + 6 * r);
						monde.setBlock(p, tourne(m, Direction.SOUTH), Block.UPDATE_ALL);
						m.completer(monde, p, tourne(m, Direction.SOUTH));
					}
					x += 2;
				}
			}
		}
		// un livre sur un bureau a gradin, des papiers au mur
		monde.setBlock(new BlockPos(2720, SOL + 1, -8), tourne(bloc("grimoire"), Direction.SOUTH), Block.UPDATE_ALL);
		for (int x = 0; x < 16; x++) for (int y = 0; y < 5; y++) poser(monde, 2738 + x, SOL + y, -6, bloc("papier_ovale_vert").defaultBlockState());
		String[] papiers = {"papier_lettre", "papier_affiche", "papiers_meles", "papier_double", "papier_enveloppes", "papier_ruban", "papier_note"};
		for (int i = 0; i < 7; i++) poser(monde, 2739 + 2 * i, SOL + 1, -5, tourne(bloc(papiers[i]), Direction.SOUTH));
		for (int x = 0; x < 16; x++) for (int z = 0; z < 10; z++) {
			poser(monde, 2738 + x, SOL - 1, -5 + z, Blocks.AIR.defaultBlockState());
			piece(monde, Piece.SOL_HONGRIE, 2738 + x, -1, -5 + z, n, parquetHongrie());
		}
		for (int x = 0; x < 5; x++) for (int z = 0; z < 5; z++) {
			poser(monde, 2740 + x, SOL - 1, -2 + z, Blocks.AIR.defaultBlockState());
			piece(monde, Piece.TAPIS_ROND_NUIT_PLEIN, 2740 + x, -1, -2 + z, n, fini("tapis_rond_nuit_plein_parquet"));
		}
		for (int x = 0; x < 2; x++) for (int z = 0; z < 2; z++) {
			poser(monde, 2749 + x, SOL - 1, -1 + z, Blocks.AIR.defaultBlockState());
			piece(monde, Piece.TAPIS_ROND_SAPIN_PLEIN, 2749 + x, -1, -1 + z, n, fini("tapis_rond_sapin_plein_parquet"));
		}
		// un angle de salle : colonne torse dans le coin, corniche des deux cotes
		for (int i = 0; i < 8; i++) for (int y = 0; y < 5; y++) {
			poser(monde, 2774 + i, SOL + y, -1, bloc("papier_ovale_vert").defaultBlockState());
			poser(monde, 2773, SOL + y, i - 1, bloc("papier_ovale_vert").defaultBlockState());
		}
		for (int y = 0; y < 4; y++) piece(monde, Piece.COLONNE_LEGERE_TORSE, 2774, y, 0, n, fr.ateliers1896.pieces.PieceObjet.TOUS.stream().filter(o -> o.piece == Piece.COLONNE_LEGERE_TORSE).findFirst().orElseThrow().matieres());
		for (int i = 1; i < 7; i++) {
			piece(monde, Piece.CORNICHE_LEGERE, 2774 + i, 3, 0, n, fini("corniche_legere_brun_sobre"));
			piece(monde, Piece.CORNICHE_LEGERE, 2774, 3, i, n, fini("corniche_legere_brun_sobre"));
		}
	}

	/** Luminaires : au mur, poses, et piles de toutes les hauteurs ; un lustre sur un bloc, l'autre sur quatre. */
	private static void lampes(ServerLevel monde) {
		for (int x = 2995; x < 3045; x++) for (int z = -10; z < 14; z++) poser(monde, x, SOL - 1, z, bloc("parquet_brun").defaultBlockState());
		for (int x = 2998; x < 3040; x++) for (int y = 0; y < 7; y++) poser(monde, x, SOL + y, -4, bloc("papier_ovale_vert").defaultBlockState());
		String[] mur = {"lanterne_potence", "bougies_trois", "bougies_deux"}, table = {"lanterne_posee", "bougeoir", "chandelier", "lampe_abatjour", "lampe_banquier"};
		for (int i = 0; i < 3; i++) poser(monde, 3003 + 3 * i, SOL + 3, -3, tourne(bloc(mur[i]), Direction.SOUTH));
		for (int i = 0; i < 5; i++) {
			poser(monde, 3002 + 2 * i, SOL, -2, tourne(bloc("table_chevet"), Direction.SOUTH));
			poser(monde, 3002 + 2 * i, SOL + 1, -2, tourne(bloc(table[i]), Direction.SOUTH));
		}
		poser(monde, 3010, SOL, 0, tourne(bloc("poele"), Direction.SOUTH));
		fr.ateliers1896.meubles.Meuble poele = (fr.ateliers1896.meubles.Meuble) bloc("poele");
		poele.completer(monde, new BlockPos(3010, SOL, 0), tourne(poele, Direction.SOUTH));
		for (int i = 0; i < 2; i++) {
			fr.ateliers1896.meubles.Meuble lit = (fr.ateliers1896.meubles.Meuble) bloc("lit_simple");
			monde.setBlock(new BlockPos(3041 + i, SOL, 1), tourne(lit, Direction.SOUTH), Block.UPDATE_ALL);
			lit.completer(monde, new BlockPos(3041 + i, SOL, 1), tourne(lit, Direction.SOUTH));
		}
		int[] h = {1, 2, 3, 5};
		for (int i = 0; i < 4; i++) for (int y = 0; y < h[i]; y++) {
			monde.setBlock(new BlockPos(3018 + 2 * i, SOL + y, -1), tourne(bloc("reverbere"), Direction.SOUTH), Block.UPDATE_ALL);
			if (i < 3) monde.setBlock(new BlockPos(3027 + 2 * i, SOL + y, -1), tourne(bloc("candelabre"), Direction.SOUTH), Block.UPDATE_ALL);
		}
		for (int i = 0; i < 2; i++) {
			for (int y = 5; y > 3 - i; y--) monde.setBlock(new BlockPos(3028 + 4 * i, SOL + y, 0), tourne(bloc("lustre_fer"), Direction.SOUTH).setValue(fr.ateliers1896.meubles.Meuble.CENTRE, i == 1), Block.UPDATE_ALL);
			for (int y = 5; y > 2; y--) monde.setBlock(new BlockPos(3035 + i, SOL + y, -2), tourne(bloc("lanterne_suspendue"), Direction.SOUTH), Block.UPDATE_ALL);
		}
	}

	private static void objet(ServerLevel monde, String id, int x, int y, int z, Direction f) {
		fr.ateliers1896.meubles.Meuble m = (fr.ateliers1896.meubles.Meuble) bloc(id);
		BlockPos p = new BlockPos(x, SOL + y, z);
		monde.setBlock(p, tourne(m, f), Block.UPDATE_ALL);
		m.completer(monde, p, monde.getBlockState(p));
	}

	private static void petits(ServerLevel monde, int x, int y, int z, Object... l) {
		for (int i = 0; i < l.length; i += 4) {
			String non = fr.ateliers1896.meubles.Composition.ajouter(monde, new BlockPos(x, SOL + y, z), fr.ateliers1896.meubles.CompositionEntite.petit((String) l[i]), ((Number) l[i + 1]).doubleValue() / 16, ((Number) l[i + 2]).doubleValue() / 16, (Integer) l[i + 3]);
			if (non != null) Ateliers1896.JOURNAL.warn("Petit objet {} : {}", l[i], non);
		}
	}

	private static void garnir(ServerLevel monde, String id, int x, int y, int z, Direction f, int g) {
		objet(monde, id, x, y, z, f);
		((fr.ateliers1896.meubles.Meuble) bloc(id)).garnir(monde, new BlockPos(x, SOL + y, z), g);
	}

	/** La piece de reference : boiserie, colonne, corniche, papier, parquet, lumieres dans le meme bois. Puis les lumieres et les cadres. */
	private static void unie(ServerLevel monde) {
		int o = 3600;
		Direction n = Direction.NORTH, s = Direction.SOUTH, e = Direction.EAST;
		BlockState bois = bloc("brun_cire_lambris").defaultBlockState(), papier = bloc("papier_ovale_vert").defaultBlockState();
		BlockState[] brun = fini("corniche_legere_brun_sobre"), or = fini("cadre_perles_dore");
		for (int x = -1; x < 36; x++) for (int z = -1; z < 9; z++) poser(monde, o + x, SOL - 1, z, bloc("parquet_brun").defaultBlockState());
		for (int y = 0; y < 5; y++) {
			for (int x = -1; x < 36; x++) poser(monde, o + x, SOL + y, -1, y < 2 ? bois : papier);
			for (int z = 0; z < 7; z++) poser(monde, o - 1, SOL + y, z, y < 2 ? bois : papier);
		}
		for (int y = 0; y < 4; y++) piece(monde, Piece.COLONNE_LEGERE_CANNELE, o, y, 0, n, fini("colonne_legere_cannele_cloches_brun_sobre"));
		for (int x = 1; x < 12; x++) piece(monde, Piece.CORNICHE_LEGERE, o + x, 3, 0, n, brun);
		for (int z = 1; z < 7; z++) piece(monde, Piece.CORNICHE_LEGERE, o, 3, z, n, brun);
		for (int x = 2; x < 5; x++) objet(monde, "bureau_ministre", o + x, 0, 0, s);
		petits(monde, o + 2, 1, 0, "chandelle", 6, 7, 0, "theiere", 13, 9, 3);
		petits(monde, o + 3, 1, 0, "livre_ouvert", 8, 8, 8);
		petits(monde, o + 4, 1, 0, "plume_encrier", 3, 6, 0, "lampe_vitrail", 11, 8, 0);
		objet(monde, "gueridon", o + 1, 0, 1, s);
		petits(monde, o + 1, 1, 1, "lampe_plissee", 8, 8, 0);
		objet(monde, "chaise_cuir", o + 6, 0, 1, s);
		poserSur(monde, Piece.CADRE_PERLES, o + 3, 2, 0, s, or, 0);
		for (int x = 2; x < 5; x += 2) objet(monde, "bougie_murale", o + x, 2, 0, s);
		// blocs voisins des panneaux, bloc-colonne, bibliotheque
		for (int y = 0; y < 2; y++) for (int x = 8; x < 10; x++) poser(monde, o + x, SOL + y, -1, bloc("brun_cire").defaultBlockState());
		for (int y = 0; y < 3; y++) poser(monde, o + 12, SOL + y, 0, bloc("brun_cire_colonne").defaultBlockState().setValue(fr.ateliers1896.blocs.Colonne.PARTIE, y == 0 ? fr.ateliers1896.blocs.Partie.BAS : y == 2 ? fr.ateliers1896.blocs.Partie.HAUT : fr.ateliers1896.blocs.Partie.MILIEU));
		for (int x = 14; x < 17; x++) for (int y = 0; y < 4; y++) piece(monde, Piece.BIBLIO_MELE, o + x, y, 0, n, fini("biblio_mele_brun_sobre"));
		// les lumieres, sur une table de parquet
		for (int x = 22; x < 29; x++) poser(monde, o + x, SOL, 0, bloc("parquet_brun").defaultBlockState());
		String[] l = {"chandelle", "chandelier_cinq", "lampe_plissee", "lampe_vitrail"};
		for (int i = 0; i < 4; i++) petits(monde, o + 23 + i, 1, 0, l[i], 8, 8, 0);
		Piece[] c = {Piece.CADRE_PERLES, Piece.CADRE_SIMPLE, Piece.CADRE_LAURIER, Piece.CADRE_TORSADE, Piece.CADRE_RINCEAUX};
		for (int i = 0; i < 5; i++) poserSur(monde, c[i], o + 21 + 2 * i, 3, 0, s, or, 0);
		String[] mur = {"bougie_murale", "bougies_deux", "bougies_trois"};
		for (int i = 0; i < 3; i++) objet(monde, mur[i], o + 31 + i, 2, 0, s);
	}

	/** Livres, vitrines, cheminee, lampes : ce que la 0.28 change. */
	private static void suite(ServerLevel monde) {
		int o = 3660;
		Direction n = Direction.NORTH, s = Direction.SOUTH;
		BlockState bois = bloc("brun_cire_lambris").defaultBlockState(), papier = bloc("papier_ovale_vert").defaultBlockState(), table = bloc("parquet_brun").defaultBlockState();
		for (int x = -1; x < 40; x++) {
			for (int z = -1; z < 9; z++) poser(monde, o + x, SOL - 1, z, table);
			for (int y = 0; y < 5; y++) poser(monde, o + x, SOL + y, -1, y < 2 ? bois : papier);
		}
		for (int x = 1; x < 11; x++) poser(monde, o + x, SOL, 0, table);
		// une rangee de trois blocs, une ligne de livres seuls devant ; des piles de toutes les hauteurs
		for (int x = 1; x < 4; x++) petits(monde, o + x, 1, 0, "livres_alignes", 8, 4, 8);
		petits(monde, o + 1, 1, 0, "livre_cuir", 4, 12, 9, "livre_vert", 12, 12, 7, "livre_noir", 12, 12, 9);
		petits(monde, o + 2, 1, 0, "livres_travers", 8, 12, 8);
		petits(monde, o + 3, 1, 0, "livre_debout", 4, 12, 8, "livre_debout_vert", 7, 12, 8, "livre_debout_rouge", 10, 12, 8);
		for (int k = 1; k < 5; k++) for (int i = 0; i < k + (k == 4 ? 2 : 0); i++) petits(monde, o + 3 + k, 1, 0, "livres_pile_1", 8, 8, 8);
		petits(monde, o + 8, 1, 0, "vase_bleu", 8, 8, 0, "bouquet", 8, 8, 0);
		petits(monde, o + 9, 1, 0, "theiere", 4, 6, 2, "tasse", 13, 11, 6);
		petits(monde, o + 10, 1, 0, "casque_plume", 8, 8, 0);
		// vitrines : avec et sans tablette
		String[] v = {"vitrine", "vitrine_haute", "vitrine_ogivale", "vitrine_ogivale_haute", "vitrine_plate"};
		for (int i = 0; i < 5; i++) {
			objet(monde, v[i], o + 11 + i, 0, 0, s);
			if (i == 0 || i == 2 || i == 4) ((fr.ateliers1896.meubles.Meuble) bloc(v[i])).garnir(monde, new BlockPos(o + 11 + i, SOL, 0), 5);
			else {
				fr.ateliers1896.meubles.Meuble m = (fr.ateliers1896.meubles.Meuble) bloc(v[i]);
				net.minecraft.world.phys.Vec3 oeil = new net.minecraft.world.phys.Vec3(o + 11.5 + i, SOL + 1.6, 2);
				String non = m.ranger(monde, new BlockPos(o + 11 + i, SOL, 0), fr.ateliers1896.meubles.CompositionEntite.petit("urne_ivoire"), oeil, new net.minecraft.world.phys.Vec3(o + 11.5 + i, SOL + .75, .5).subtract(oeil).normalize(), 8);
				if (non != null) Ateliers1896.JOURNAL.warn("Range urne dans {} : {}", v[i], non);
			}
		}
		// cheminee, deux appliques
		BlockState[] brun = fini("cheminee_k_pied_brun");
		for (int x : new int[] {o + 18, o + 22}) {
			poserSur(monde, Piece.CHEMINEE_K_PIED, x, 0, 0, s, brun, 0);
			poserSur(monde, Piece.CHEMINEE_K_JAMBAGE, x, 1, 0, s, brun, 0);
			poserSur(monde, Piece.CHEMINEE_K_TETE, x, 2, 0, s, brun, 0);
		}
		for (int x = o + 19; x < o + 22; x++) {
			for (int y = 0; y < 2; y++) poserSur(monde, Piece.CHEMINEE_K_FOYER, x, y, 0, s, brun, 0);
			poserSur(monde, x == o + 20 ? Piece.CHEMINEE_K_MILIEU : Piece.CHEMINEE_K_LINTEAU, x, 2, 0, s, brun, 0);
		}
		for (int x = o + 18; x < o + 23; x++) poserSur(monde, Piece.CHEMINEE_K_TABLETTE, x, 3, 0, s, brun, 0);
		for (int x : new int[] {o + 17, o + 23}) objet(monde, "bougies_deux", x, 2, 0, s);
		for (int x = 26; x < 31; x++) for (int y = 0; y < 4; y++) piece(monde, x < 29 ? Piece.BIBLIO_MELE : Piece.BIBLIO_CUIR, o + x, y, 0, n, fini("biblio_mele_brun_sobre"));
		for (int x = 32; x < 38; x++) poser(monde, o + x, SOL, 0, table);
		String[] l = {"chandelle", "lampe_plissee", "lampe_vitrail", "chandelier_cinq", "lampe_notaire"};
		for (int i = 0; i < 5; i++) petits(monde, o + 32 + i, 1, 0, l[i], 8, 8, 0);
		for (int i = 0; i < 3; i++) objet(monde, new String[] {"bougie_murale", "applique_tulipe", "bougies_trois"}[i], o + 33 + i, 3, 0, s);
	}

	/** Piece de reference : le bureau d'un professeur, neuf blocs sur sept. */
	private static void bureau(ServerLevel monde) {
		int o = 3400;
		Direction n = Direction.NORTH, s = Direction.SOUTH, e = Direction.EAST, w = Direction.WEST;
		BlockState bas = bloc("brun_cire_lambris").defaultBlockState(), papier = bloc("papier_ovale_vert").defaultBlockState();
		BlockState[] brun = fini("biblio_mele_brun"), parquet = fini("sol_hongrie_parquet"), tapis = fini("tapis_nuit_parquet"), or = fini("cadre_ovale_dore");
		for (int x = -1; x < 32; x++) for (int z = -1; z < 13; z++) poser(monde, o + x, SOL - 1, z, bloc("parquet_brun").defaultBlockState());
		for (int x = 0; x < 9; x++) for (int z = 0; z < 7; z++) {
			piece(monde, x > 1 && x < 7 && z > 1 && z < 6 ? Piece.TAPIS_BORDEAUX_PLEIN : Piece.SOL_HONGRIE, o + x, -1, z, n, x > 1 && x < 7 && z > 1 && z < 6 ? tapis : parquet);
			piece(monde, Piece.PLAFOND_LEGER_SOLIVES, o + x, 6, z, n, brun);
		}
		for (int y = 0; y < 6; y++) {
			for (int x = -1; x < 10; x++) poser(monde, o + x, SOL + y, -1, y == 0 ? bas : papier);
			for (int z = 0; z < 7; z++) for (int x = -1; x < 10; x += 10) poser(monde, o + x, SOL + y, z, y == 0 ? bas : papier);
		}
		for (int x = 0; x < 9; x++) piece(monde, Piece.CORNICHE_CANNELEE, o + x, 5, 0, n, brun);
		for (int z = 1; z < 7; z++) for (int x = 0; x < 9; x += 8) piece(monde, Piece.CORNICHE_CANNELEE, o + x, 5, z, n, brun);
		// le point fort : la cheminee, un cadre au-dessus, deux appliques
		for (int x : new int[] {3, 6}) {
			poserSur(monde, Piece.CHEMINEE_K_PIED, o + x, 0, 0, s, brun, 0);
			poserSur(monde, Piece.CHEMINEE_K_TETE, o + x, 1, 0, s, brun, 0);
		}
		for (int x = 4; x < 6; x++) {
			poserSur(monde, Piece.CHEMINEE_K_FOYER, o + x, 0, 0, s, brun, 0);
			poserSur(monde, x == 4 ? Piece.CHEMINEE_K_LINTEAU : Piece.CHEMINEE_K_MILIEU, o + x, 1, 0, s, brun, 0);
		}
		for (int x = 3; x < 7; x++) poserSur(monde, Piece.CHEMINEE_K_TABLETTE, o + x, 2, 0, s, brun, 0);
		// rangements garnis
		garnir(monde, "vitrine", o, 0, 0, s, 5);
		garnir(monde, "vitrine", o + 1, 0, 0, s, 5);
		garnir(monde, "vitrine_ogivale", o + 7, 0, 0, s, 1);
		garnir(monde, "vitrine_ogivale", o + 8, 0, 0, s, 6);
		for (int z = 2; z < 5; z++) for (int y = 0; y < 4; y++) piece(monde, z == 3 && y == 1 ? Piece.BIBLIO_PARCHEMINS : Piece.BIBLIO_MELE, o, y, z, w, brun);
		for (int x = 4; x < 6; x++) for (int y = 3; y < 5; y++) poserSur(monde, Piece.MIROIR_L_OVALE, o + x, y, 0, s, or, 0);
		// le bureau : le professeur tourne le dos au feu
		for (int x = 3; x < 6; x++) objet(monde, "bureau_ministre", o + x, 0, 3, n);
		objet(monde, "fauteuil_bureau", o + 4, 0, 2, s);
		petits(monde, o + 3, 1, 3, "lampe_vitrail", 6, 7, 0, "sonnette", 14, 13, 0);
		petits(monde, o + 4, 1, 3, "lettres", 11, 10, 2, "livre_ouvert", 5, 7, 9, "lunettes", 6, 7, 10, "plume_encrier", 13, 3, 0);
		petits(monde, o + 5, 1, 3, "tasse", 4, 5, 3, "cadre_photo", 11, 4, 7, "loupe", 5, 12, 5, "rouleaux", 11.5, 11, 2);
		// le coin du the, un journal oublie
		objet(monde, "fauteuil_oreilles", o + 8, 0, 5, w);
		objet(monde, "gueridon", o + 8, 0, 3, w);
		petits(monde, o + 8, 1, 3, "theiere", 5, 5, 2, "chandelle", 13, 4, 0, "biscuits", 5, 12, 0, "tasse", 12, 11, 5);
		petits(monde, o + 7, 0, 6, "journal", 6, 6, 3);
		petits(monde, o, 0, 6, "valise", 6, 5, 3);
		petits(monde, o + 1, 0, 4, "livres_travers", 5, 6, 1, "livre_vert", 11, 12, 3);
		petits(monde, o + 6, 0, 3, "livre_rouge", 9, 9, 6);
		objet(monde, "globe_sur_pied", o + 1, 0, 6, s);
		for (int x = 2; x < 8; x += 5) objet(monde, "applique_tulipe", o + x, 3, 0, s);
		objet(monde, "papiers_meles", o + 8, 2, 4, w);
		int[][] cadres = {{2, 2}, {3, 3}, {3, 5}, {2, 5}};
		for (int[] q : cadres) poserSur(monde, q[0] == 3 ? Piece.CADRE_RINCEAUX : Piece.CADRE_OVALE, o + 8, q[0], q[1], w, or, 0);
		// des objets ranges a la main
		String[] ou = {"vitrine_ogivale", "archives_gothiques", "dressoir_torsade", "lingere", "chariot_livres"};
		for (int i = 0; i < ou.length; i++) {
			int x = o + 16 + 2 * i, z = 17;
			objet(monde, ou[i], x, 0, z, n);
			fr.ateliers1896.meubles.Meuble m = (fr.ateliers1896.meubles.Meuble) bloc(ou[i]);
			String[] quoi = {"livre_vert", "tasse", "fiole_bleue", "livres_travers", "encrier", "fiole_ambre", "theiere", "coffret_bijoux", "livre_ferme", "globe_leger"};
			int k = 0;
			for (fr.ateliers1896.meubles.Meubles.Modele a : m.modeles(monde.getBlockState(new BlockPos(x, SOL, z)))) if (a.rayons != null) for (float[] r : a.rayons) for (int j = 0; j < 3; j++) {
				net.minecraft.world.phys.Vec3 oeil = new net.minecraft.world.phys.Vec3(x + .5, SOL + a.place[1] + (r[2] + r[3] * .7) / 16, z - 1.5), but = new net.minecraft.world.phys.Vec3(x + (r[0] + (r[1] - r[0]) * (j + .5) / 3) / 16, SOL + a.place[1] + r[2] / 16, z + (r[4] + r[5]) / 32);
				String id = quoi[(k++ + 3 * i) % quoi.length], non = m.ranger(monde, new BlockPos(x, SOL, z), fr.ateliers1896.meubles.CompositionEntite.petit(id), oeil, but.subtract(oeil).normalize(), 0);
				if (non != null) Ateliers1896.JOURNAL.warn("Range {} dans {} : {}", id, ou[i], non);
			}
		}
		// les panneaux de mur a plat, chacun en trois blocs sur trois
		Piece[] murs = {Piece.PANNEAU, Piece.INCRUSTE, Piece.GOTHIQUE};
		for (int x = 0; x < 16; x++) for (int y = 0; y < 4; y++) {
			int c = x % 4, q = x / 4;
			if (y == 3 || c == 3 || q == 3 && c != 1) poser(monde, o + 40 + x, SOL + y, 0, bloc(y == 3 ? "brun_cire_montant" : q == 3 ? c == 0 ? "brun_cire_lambris" : "marbre_rouge_royal_dore_cadre" : "brun_cire_montant").defaultBlockState());
			else piece(monde, q < 3 ? murs[q] : y == 0 ? Piece.PLINTHE : y == 1 ? Piece.CIMAISE : Piece.LAMBRIS, o + 40 + x, y, 0, n, fini("panneau_mural_brun"));
		}
		// tous les petits objets, sur des tables
		int k = 0;
		for (fr.ateliers1896.meubles.Meubles.Desc d : fr.ateliers1896.meubles.Meubles.TOUS.meubles) if (d.onglet == 5) {
			int x = 14 + k % 12, z = 2 * (k / 12);
			poser(monde, o + x, SOL, z, bloc("parquet_brun").defaultBlockState());
			petits(monde, o + x, 1, z, d.id, 8, 8, 8);
			k++;
		}
	}

	/** Maquette : grande bibliotheque sous une verriere. Les arcades portent une galerie, la nef reste ouverte sur le verre. */
	private static void bibliotheque(ServerLevel monde) {
		int o = 3200, fond = 20;
		Direction n = Direction.NORTH, s = Direction.SOUTH, e = Direction.EAST;
		BlockState bois = bloc("brun_cire_champ").defaultBlockState(), pierre = bloc("pierre_grand_appareil_5").defaultBlockState(), fer = Blocks.WAXED_OXIDIZED_CUT_COPPER.defaultBlockState();
		BlockState[] brun = fini("biblio_mele_brun"), sobre = fini("corniche_legere_brun_sobre"), tapis = fini("tapis_nuit_parquet"), carreaux = fini("sol_leger_carrelage_carrelage"), hongrie = fini("sol_hongrie_parquet");
		for (int x = -8; x <= fond; x++) for (int z = -11; z <= 11; z++) {
			if (Math.abs(z) < 6) piece(monde, Piece.SOL_LEGER_CARRELAGE, o + x, -1, z, n, carreaux);
			else piece(monde, Piece.SOL_HONGRIE, o + x, -1, z, n, hongrie);
		}
		for (int c = -1; c < 2; c += 2) {
			Direction dehors = c < 0 ? n : s, dedans = dehors.getOpposite();
			for (int x = 0; x < fond; x++) {
				boolean pile = x % 5 == 0;
				for (int y = 0; y < 20; y++) poser(monde, o + x, SOL + y, 11 * c, pierre);
				for (int y = 0; y < 9; y++) if (pile || y > 5) poser(monde, o + x, SOL + y, 6 * c, bois);
				poser(monde, o + x, SOL + 19, 6 * c, bois);
				for (int z = 7; z < 11; z++) {
					piece(monde, Piece.PLAFOND_LEGER_PETITS, o + x, 7, z * c, n, brun);
					piece(monde, Piece.SOL_HONGRIE, o + x, 8, z * c, n, hongrie);
				}
				if (pile) for (int y = 0; y < 7; y++) poser(monde, o + x, SOL + y, 10 * c, bois);
				for (int y = 0; y < 14; y++) if (y < 6 && !pile || y > 8) piece(monde, x % 5 == 3 && y % 9 == 2 ? Piece.BIBLIO_PARCHEMINS : Piece.BIBLIO_MELE, o + x, y, 10 * c, dehors, brun);
			}
			for (int x = 0; x < fond; x += 5) {
				piece(monde, Piece.ARCHE_T_ANSE, o + x + 2, 0, 6 * c, n, fini("arche_t_ogive_brun_sobre"));
				for (int i = 1; i < 4; i++) for (int y = 14; y < 19; y++) poser(monde, o + x + i + (x == 0 ? 0 : 0), SOL + y, 11 * c, Blocks.AIR.defaultBlockState());
				piece(monde, Piece.FENETRE_GOTHIQUE, o + x + 2, 15, 11 * c, n, fini("fenetre_gothique_pierre"), true);
				for (int y = 0; y < 19; y++) poserSur(monde, Piece.COLONNE_LEGERE_CANNELE, o + x, y, 5 * c, dedans, brun, 0);
				piece(monde, Piece.POTEAU_LEGER, o + x, 9, 6 * c, n, brun);
				for (int i = 1; i < 5; i++) {
					piece(monde, Piece.BALUSTRADE_ENTRELACS, o + x + i, 9, 6 * c, n, brun);
					piece(monde, Piece.CORNICHE_LEGERE, o + x + i, 8, 5 * c, dehors, sobre);
					poserSur(monde, Piece.PLAT_FRISE, o + x + i, 7, 5 * c, dedans, brun, 0);
				}
				// lanternes de la galerie basse, sous le plafond
				for (int y = 6; y > 4; y--) objet(monde, "lanterne_hexa", o + x + 2, y, 8 * c, s);
			}
		}
		// mur du fond : rayonnages, puis grande fenetre
		for (int z = -11; z <= 11; z++) for (int y = 0; y < 21; y++) poser(monde, o + fond, SOL + y, z, y < 9 ? bois : pierre);
		for (int z = -5; z <= 5; z++) for (int y = 0; y < 8; y++) piece(monde, Piece.BIBLIO_MELE, o + fond - 1, y, z, e, brun);
		for (int z = -3; z <= 3; z++) for (int y = 10; y < 20; y++) poser(monde, o + fond, SOL + y, z, Blocks.AIR.defaultBlockState());
		piece(monde, Piece.FENETRE_GOTHIQUE, o + fond, 12, 0, e, fini("fenetre_gothique_pierre"), true);
		// verriere a deux pentes
		for (int x = 0; x <= fond; x++) for (int z = -11; z <= 11; z++) {
			int y = 20 + (11 - Math.abs(z)) * 2 / 3;
			poser(monde, o + x, SOL + y, z, x % 5 == 0 || z == 0 || Math.abs(z) == 11 ? fer : Blocks.GLASS.defaultBlockState());
			if (x == fond) for (int k = 20; k < y; k++) poser(monde, o + x, SOL + k, z, pierre);
		}
		// nef : grande table de lecture, puis pupitres dos a dos
		for (int x = 1; x < 9; x++) for (int z = -4; z < 4; z++) piece(monde, Piece.TAPIS_BORDEAUX, o + x, 0, z, n, tapis);
		for (int x = 2; x < 8; x++) {
			objet(monde, "banc_ecole", o + x, 0, -3, n);
			objet(monde, "banc_ecole", o + x, 0, 2, s);
			objet(monde, "bureau_ministre", o + x, 0, -1, n);
			objet(monde, "bureau_ministre", o + x, 0, 0, s);
		}
		objet(monde, "lampe_opaline", o + 3, 1, -1, s);
		objet(monde, "lampe_opaline", o + 6, 1, 0, s);
		objet(monde, "grimoire", o + 4, 1, 0, s);
		objet(monde, "encrier_parchemins", o + 2, 1, 0, s);
		objet(monde, "pile_livres", o + 7, 1, 0, n);
		objet(monde, "globe_sur_pied", o + 10, 0, 0, s);
		for (int x = 12; x < 17; x++) {
			objet(monde, "pupitre_livres", o + x, 0, -1, n);
			objet(monde, "pupitre_livres", o + x, 0, 0, s);
		}
		for (int c = -1; c < 2; c += 2) for (int x = 5; x < 16; x += 5) {
			objet(monde, "gaine", o + x, 0, 4 * c, c < 0 ? s : n);
			objet(monde, "urne", o + x, 1, 4 * c, c < 0 ? s : n);
		}
		// bas-cotes : table de lecture contre les livres, lampes a bras ; fauteuils en face
		for (int x = 0; x < 10; x += 5) {
			for (int i = 1; i < 5; i++) objet(monde, "tablette_lecture", o + x + i, 0, -9, s);
			for (int i = 1; i < 5; i += 3) objet(monde, "applique_bras", o + x + i, 1, -9, s);
			objet(monde, "chaise_cuir", o + x + 2, 0, -8, n);
			objet(monde, "chaise_cuir", o + x + 3, 0, -8, n);
			objet(monde, "grimoire", o + x + 2, 1, -9, s);
			objet(monde, "fauteuil_oreilles", o + x + 1, 0, 8, n);
			objet(monde, "fauteuil_oreilles", o + x + 4, 0, 8, n);
			objet(monde, "table_chevet", o + x + 2, 0, 8, n);
			objet(monde, "lampe_opaline", o + x + 2, 1, 8, n);
		}
		for (int i = 1; i < 5; i++) objet(monde, "grille", o + 10 + i, 0, 6, s);
		objet(monde, "lampadaire", o + 10, 0, 2, s);
		objet(monde, "lutrin", o + 11, 0, 3, n);
		for (int x : new int[] {5, 15}) for (int y = 26; y > 12; y--) objet(monde, "lustre_cage", o + x, y, 0, s);
		for (int x = 0; x < fond; x += 5) for (int c = -1; c < 2; c += 2) objet(monde, "fleche", o + x, 10, 6 * c, s);
		// les appliques tulipe, sur un pan de mur a part
		for (int i = 0; i < 2; i++) objet(monde, "applique_tulipe", o + fond - 2, 9, i == 0 ? -4 : 4, Direction.WEST);
	}

	private static BlockState[] parquetHongrie() {
		return fr.ateliers1896.pieces.PieceObjet.TOUS.stream().filter(o -> o.piece == Piece.SOL_HONGRIE).findFirst().orElseThrow().matieres();
	}

	/** Un chateau plein de meubles de toutes les couleurs : memoire, temps du serveur, images. */
	private static void charge(ClientGameTestContext jeu, TestSingleplayerContext solo) {
		int cote = 96;
		photo(jeu, solo, "z0-vide", 3048, SOL + 20, 110, 180, 35);
		jeu.waitTicks(60);
		int avant = jeu.computeOnClient(c -> c.getFps());
		solo.getServer().runOnServer(serveur -> {
			ServerLevel monde = serveur.overworld();
			System.gc();
			long m0 = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory(), t0 = System.nanoTime();
			Random r = new Random(5);
			int poses = 0, faces = 0, teints = 0;
			int[] c = {0x7288ae, 0xb05a4e, 0xd6b870, 0x8a749c, 0x504a48, 0x7c9a74, 0xe8e2d4, 0x6f9c9a};
			for (int y = 0; y < 4; y++) for (int x = 0; x < cote; x += 3) for (int z = 0; z < cote; z += 3) {
				fr.ateliers1896.meubles.Meuble m = Ateliers1896.MEUBLES.get(r.nextInt(Ateliers1896.MEUBLES.size()));
				if (m.desc.cases.length > 1 || m.desc.id.startsWith("armure") || m.desc.id.startsWith("tapis")) m = (fr.ateliers1896.meubles.Meuble) bloc("fauteuil_club");
				BlockPos p = new BlockPos(3000 + x, SOL + 4 * y, z);
				monde.setBlock(p, tourne(m, Direction.from2DDataValue(r.nextInt(4))), Block.UPDATE_CLIENTS);
				for (int n = 0; n < m.desc.matieres.length; n++) if (!m.desc.noms[n].isEmpty()) m.teindre(monde, p, n, c[r.nextInt(8)] + r.nextInt(8));
				poses++;
				for (fr.ateliers1896.meubles.Meubles.Modele q : m.modeles(monde.getBlockState(p))) faces += fr.ateliers1896.meubles.Meubles.faces(q.nom).length;
			}
			long t = System.nanoTime() - t0;
			System.gc();
			long m1 = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
			Ateliers1896.JOURNAL.info("CHARGE : {} meubles tous teints, {} faces, pose en {} ms, memoire {} Mo", poses, faces, t / 1000000, (m1 - m0) / 1048576.);
		});
		photo(jeu, solo, "z1-charge", 3048, SOL + 20, 110, 180, 35);
		jeu.waitTicks(120);
		int apres = jeu.computeOnClient(c -> c.getFps());
		solo.getServer().runOnServer(serveur -> Ateliers1896.JOURNAL.info("CHARGE : tick du serveur {} ms ; images par seconde ici, sans carte graphique : {} avant, {} apres", serveur.getAverageTickTimeNanos() / 1e6, avant, apres));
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

	private static void nappe(ServerLevel monde, Piece p, int x0, int y, int z0, int l, int h, BlockState[] m) {
		for (int x = 0; x < l; x++) for (int z = 0; z < h; z++) piece(monde, p, x0 + x, y, z0 + z, Direction.NORTH, m);
	}

	private static void contre(ServerLevel monde, Piece p, int x0, int y0, int l, int h, BlockState[] m) {
		for (int x = 0; x < l; x++) for (int y = 0; y < h; y++) poserSur(monde, p, x0 + x, y0 + y, 0, Direction.SOUTH, m, 0);
	}

	private static void poserSur(ServerLevel monde, Piece p, int x, int y, int z, Direction face, BlockState[] m, int variante) {
		String e = fr.ateliers1896.pieces.PieceObjet.poser(monde, new BlockPos(x, SOL + y, z), face, face.getAxis().isHorizontal() ? face.getOpposite() : Direction.NORTH, p, m, false, false, variante);
		if (e != null) Ateliers1896.JOURNAL.warn("Piece refusee : {}", e);
	}

	/** Le lot 2, dans des salles cote a cote. */
	private static void lot2(ServerLevel monde) {
		Direction n = Direction.NORTH;
		BlockState mur = bloc("papier_ovale_vert").defaultBlockState(), sol = bloc("parquet_brun").defaultBlockState(), clair = bloc("pierre_unie_9").defaultBlockState();
		for (int x = 1800; x < 2150; x++) {
			for (int z = 0; z < 22; z++) poser(monde, x, SOL - 1, z, sol);
			for (int y = 0; y < 9; y++) poser(monde, x, SOL + y, -1, x < 1890 || x > 2050 && x < 2110 ? clair : mur);
		}
		BlockState[] brun = fini("biblio_mele_brun"), pierre = fini("arche_t_ogive_pierre"), tapis = fini("tapis_nuit_parquet"), or = fini("cadre_ovale_dore");
		// tapis : grand, moyen, petit, couloir, en L, et en blocs
		nappe(monde, Piece.TAPIS_BORDEAUX, 1802, 0, 2, 9, 13, tapis);
		nappe(monde, Piece.TAPIS_NUIT, 1813, 0, 2, 9, 6, tapis);
		nappe(monde, Piece.TAPIS_SAPIN, 1813, 0, 10, 3, 5, tapis);
		nappe(monde, Piece.TAPIS_IVOIRE, 1818, 0, 10, 13, 4, tapis);
		nappe(monde, Piece.TAPIS_SARCELLE, 1824, 0, 2, 7, 3, tapis);
		nappe(monde, Piece.TAPIS_SARCELLE, 1824, 0, 5, 3, 3, tapis);
		nappe(monde, Piece.TAPIS_TABAC_PLEIN, 1818, 0, 16, 6, 4, tapis);
		// balustrades : huit modeles, un poteau et sa tete a chaque bout, un angle, un escalier
		Piece[] b = {Piece.BALUSTRADE_POIRE, Piece.BALUSTRADE_DOUBLE_POIRE, Piece.BALUSTRADE_TOUPIE, Piece.BALUSTRADE_QUILLE, Piece.BALUSTRADE_TORSADEE, Piece.BALUSTRADE_ARCADES, Piece.BALUSTRADE_FER_FORGE, Piece.BALUSTRADE_ENTRELACS};
		Piece[] t = {Piece.TETE_BOULE, Piece.TETE_FLEURON, Piece.TETE_VASE, Piece.TETE_GRADINS, Piece.TETE_TABLETTE, Piece.TETE_COUSSIN, Piece.TETE_CANNELEE, Piece.TETE_BOULE};
		for (int k = 0; k < 8; k++) {
			int x = 1856 + k % 4 * 5, z = k < 4 ? 1 : 5;
			BlockState[] m = k % 2 == 0 ? brun : pierre;
			piece(monde, Piece.POTEAU_LEGER, x, 0, z, n, m);
			piece(monde, t[k], x, 1, z, n, m);
			for (int i = 1; i < 5; i++) piece(monde, b[k], x + i, 0, z, n, m);
		}
		for (int z = 6; z < 9; z++) piece(monde, b[7], 1875, 0, z, n, pierre);
		piece(monde, b[7], 1875, 0, 5, n, pierre);
		for (int i = 0; i < 3; i++) {
			for (int y = 0; y <= i; y++) poser(monde, 1877 + i, SOL + y, 3, y == i ? bloc("pierre_unie_9_escalier").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST) : clair);
			piece(monde, b[0], 1877 + i, i + 1, 3, n, brun);
		}
		// colonnes : cinq chapiteaux, engagee dans le mur, dans l'angle
		Piece[] c = {Piece.COLONNE_LEGERE_CANNELE, Piece.COLONNE_LEGERE_FAISCEAU, Piece.COLONNE_LEGERE_TORSE};
		for (int y = 0; y < 7; y++) for (int z = 0; z < 3; z++) poser(monde, 1923, SOL + y, z, mur);
		for (int k = 0; k < 5; k++) for (int y = 0; y < 5; y++) poserSur(monde, c[k % 3], 1906 + k * 3, y, 3, Direction.UP, k % 2 == 0 ? brun : pierre, k);
		for (int y = 0; y < 5; y++) {
			poserSur(monde, c[0], 1908, y, 0, Direction.SOUTH, pierre, 0);
			poserSur(monde, c[1], 1914, y, 0, Direction.SOUTH, brun, 1);
			poserSur(monde, c[0], 1922, y, 0, Direction.SOUTH, brun, 2);
		}
		// bibliotheque, echelle, cheminee
		for (int y = 0; y < 6; y++) for (int x = 0; x < 6; x++) piece(monde, x > 3 && y > 0 && y < 3 ? Piece.BIBLIO_PARCHEMINS : Piece.BIBLIO_MELE, 1954 + x, y, 0, n, brun);
		for (int y = 0; y < 5; y++) for (int x = 0; x < 3; x++) piece(monde, Piece.BIBLIO_CUIR, 1968 + x, y, 0, n, fini("biblio_cuir_bleu"));
		for (int y = 0; y < 5; y++) poser(monde, 1961, SOL + y, 0, mur);
		for (int y = 0; y < 4; y++) poserSur(monde, Piece.ECHELLE_LEGERE, 1961, y, 1, Direction.SOUTH, brun, 0);
		// cheminee en kit : ouverture de deux blocs, trois de haut
		for (int x : new int[] {1963, 1966}) {
			poserSur(monde, Piece.CHEMINEE_K_PIED, x, 0, 0, Direction.SOUTH, brun, 0);
			poserSur(monde, Piece.CHEMINEE_K_JAMBAGE, x, 1, 0, Direction.SOUTH, brun, 0);
			poserSur(monde, Piece.CHEMINEE_K_TETE, x, 2, 0, Direction.SOUTH, brun, 0);
		}
		for (int x = 1964; x < 1966; x++) {
			contre(monde, Piece.CHEMINEE_K_FOYER, x, 0, 1, 2, brun);
			poserSur(monde, x == 1964 ? Piece.CHEMINEE_K_LINTEAU : Piece.CHEMINEE_K_MILIEU, x, 2, 0, Direction.SOUTH, brun, 0);
		}
		contre(monde, Piece.CHEMINEE_K_TABLETTE, 1963, 3, 4, 1, brun);
		// escalier : boiserie de deux rangs contre le mur, balustrade devant, poteau au pied, palier
		Piece[] ra = {Piece.RAMPANT_PANNEAU, Piece.RAMPANT_GOTHIQUE};
		for (int k = 0; k < 2; k++) {
			int x0 = 1932 + k * 9;
			for (int i = 0; i < 8; i++) {
				int h = i == 0 ? 0 : Math.min(i, 5);
				for (int z = 0; z < 3; z++) for (int y = 0; y < h; y++) poser(monde, x0 + i, SOL + y, z, y == h - 1 && i < 6 ? bloc("pierre_unie_9_escalier").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.EAST) : clair);
				for (int y = 0; y < 2; y++) poserSur(monde, ra[k], x0 + i, h + y, 0, Direction.SOUTH, brun, 0);
				piece(monde, i == 0 || i == 7 ? Piece.POTEAU_LEGER : k == 0 ? Piece.BALUSTRADE_POIRE : Piece.BALUSTRADE_ARCADES, x0 + i, h, 2, n, brun);
			}
		}
		// un mur entre des colonnes : boiserie, cimaise, corniche ; et une balustrade entre deux colonnes
		for (int x = 1949; x < 1951; x++) for (int y = 0; y < 9; y++) poser(monde, x, SOL + y, -1, mur);
		for (int k = 0; k < 3; k++) for (int y = 0; y < 6; y++) poserSur(monde, c[0], 1880 + k * 4, y, 0, Direction.SOUTH, k == 1 ? pierre : brun, 0);
		for (int x = 1881; x < 1888; x++) if (x != 1884) {
			for (int y = 0; y < 2; y++) poserSur(monde, x < 1884 ? Piece.RAMPANT_INCRUSTE : Piece.RAMPANT_LAMES, x, y, 0, Direction.SOUTH, brun, 0);
			poserSur(monde, Piece.RAMPANT_CIMAISE, x, 3, 0, Direction.SOUTH, brun, 0);
			piece(monde, Piece.CORNICHE_LEGERE, x, 5, 0, n, brun);
		}
		for (int k = 0; k < 2; k++) for (int y = 0; y < 4; y++) poserSur(monde, c[0], 1881 + k * 4, y, 4, Direction.UP, brun, 0);
		for (int x = 1882; x < 1885; x++) piece(monde, Piece.BALUSTRADE_TOUPIE, x, 0, 4, n, brun);
		// grosse colonne, colonne de matiere dans un angle, tapis en mur, panneaux plats en angle
		for (int x = 2150; x < 2180; x++) {
			for (int z = 0; z < 14; z++) poser(monde, x, SOL - 1, z, sol);
			for (int y = 0; y < 9; y++) poser(monde, x, SOL + y, -1, clair);
		}
		for (int k = 0; k < 4; k++) for (int y = 0; y < 5; y++) poserSur(monde, c[0], 2153 + k % 2, y, 3 + k / 2, Direction.UP, k < 9 ? fini("colonne_legere_cannele_godrons_pierre_grise") : brun, 0);
		BlockPos gr = new BlockPos(2153, SOL + 1, 3);
		fr.ateliers1896.pieces.Peinture.regler(monde, gr, (fr.ateliers1896.pieces.PieceEntite) monde.getBlockEntity(gr), Direction.SOUTH, gr.getCenter(), true);
		for (int y = 0; y < 5; y++) poserSur(monde, c[0], 2157, y, 3, Direction.UP, fini("colonne_legere_cannele_godrons_pierre_grise"), 1);
		for (int y = 0; y < 5; y++) poser(monde, 2159, SOL + y, 3, bloc("pierre_unie_5_colonne").defaultBlockState());
		for (int y = 0; y < 5; y++) poser(monde, 2161, SOL + y, 3, bloc("pierre_lisse_5_colonne").defaultBlockState());
		for (int y = 0; y < 5; y++) for (int z = 0; z < 3; z++) poser(monde, 2164, SOL + y, z, clair);
		for (int y = 0; y < 5; y++) poser(monde, 2163, SOL + y, 0, bloc("pierre_lisse_5_colonne").defaultBlockState().setValue(fr.ateliers1896.blocs.Colonne.PLACE, fr.ateliers1896.blocs.Place.COIN_NE));
		for (int x = 0; x < 6; x++) for (int y = 0; y < 5; y++) for (int z = 0; z < 2; z++) piece(monde, Piece.TAPIS_BORDEAUX_PLEIN, 2166 + x, y, 1 + z, n, tapis);
		for (int k = 0; k < 7; k++) for (int y = 0; y < 5; y++) piece(monde, y < 4 ? Piece.PLAT_CLAIRE : Piece.PLAT_PICS, k < 4 ? 2174 + k : 2177, y, k < 4 ? 6 : 6 - (k - 3), n, brun);
		// panneaux plats
		contre(monde, Piece.PLAT_FRISE, 1899, 4, 5, 1, brun);
		for (int x = 0; x < 5; x++) for (int y = 1; y < 4; y++) piece(monde, Piece.PLAT_CLAIRE, 1897 + x, y, 3, n, brun);
		for (int x = 0; x < 5; x++) piece(monde, x < 3 ? Piece.PLAT_PICS : Piece.PLAT_CRETE, 1897 + x, 4, 3, n, brun);
		// cadres, miroirs, rideaux
		contre(monde, Piece.CADRE_OVALE, 1980, 1, 2, 3, or);
		contre(monde, Piece.CADRE_CINTRE, 1983, 1, 3, 4, or);
		contre(monde, Piece.CADRE_LAURIER, 1987, 1, 3, 2, or);
		contre(monde, Piece.CADRE_RINCEAUX, 1987, 5, 2, 2, or);
		contre(monde, Piece.MIROIR_L_OVALE, 1991, 1, 2, 3, or);
		contre(monde, Piece.MIROIR_L_DROIT, 1994, 1, 2, 4, or);
		ouvrir(monde, 1997, 1, 5, 7);
		piece(monde, Piece.RIDEAU_PORTIERE, 1999, 3, -1, n, fini("rideau_portiere_rideau_bordeaux"), true);
		contre(monde, Piece.RIDEAU_DROIT, 1974, 0, 4, 6, fini("rideau_droit_rideau_vert"));
		for (int x = 0; x < 4; x++) for (int y = 0; y < 6; y++) monde.setBlock(new BlockPos(1974 + x, SOL + y, 0), monde.getBlockState(new BlockPos(1974 + x, SOL + y, 0)), 2);
		contre(monde, Piece.RIDEAU_FESTON, 1980, 6, 6, 1, fini("rideau_feston_rideau_bordeaux"));
		// plafonds et corniches
		Piece[] pl = {Piece.PLAFOND_LEGER_GRANDS, Piece.PLAFOND_LEGER_PETITS, Piece.PLAFOND_LEGER_SOLIVES, Piece.PLAFOND_LEGER_VOLIGES, Piece.PLAFOND_LEGER_LOSANGES, Piece.PLAFOND_LEGER_OCTOGONES, Piece.PLAFOND_LEGER_ETOILES8, Piece.PLAFOND_LEGER_HEXAGONES, Piece.PLAFOND_LEGER_CHEVRONS, Piece.PLAFOND_LEGER_PEINTS};
		for (int k = 0; k < 10; k++) nappe(monde, pl[k], 2016 + k % 5 * 6, 6, k < 5 ? 0 : 6, 6, 6, brun);
		Piece[] co = {Piece.CORNICHE_MOULURE, Piece.CORNICHE_MODILLONS, Piece.CORNICHE_OVES, Piece.CORNICHE_FEUILLES, Piece.CORNICHE_PANNEAUX, Piece.CORNICHE_CANNELEE, Piece.CORNICHE_GOTHIQUE};
		for (int k = 0; k < 28; k++) piece(monde, co[k / 4], 2017 + k, 5, 0, n, brun);
		for (int x = 2018; x < 2046; x += 4) for (int z = 2; z < 12; z += 4) poser(monde, x, SOL + 3, z, Blocks.LIGHT.defaultBlockState());
		// arches
		Piece[] ar = {Piece.ARCHE_T_SURBAISSE, Piece.ARCHE_T_ANSE, Piece.ARCHE_T_OGIVE, Piece.ARCHE_T_ACCOLADE, Piece.ARCHE_T_TRILOBE, Piece.ARCHE_T_POLYLOBE, Piece.ARCHE_T_FER, Piece.ARCHE_T_TUDOR, Piece.ARCHE_T_EPAULE, Piece.ARCHE_T_CINTREAJOURE, Piece.ARCHE_T_OGIVEAJOURE};
		for (int k = 0; k < 11; k++) {
			ouvrir(monde, 2054 + k * 5, 0, k == 5 ? 3 : 4, 6);
			piece(monde, ar[k], 2055 + k * 5, 0, -1, n, k % 2 == 0 ? pierre : fini("arche_t_ogive_brun_sobre"));
		}
		// sols et ciels
		Piece[] so = {Piece.SOL_LEGER_BATONS, Piece.SOL_LEGER_VERSAILLES, Piece.SOL_LEGER_PANNEAUX, Piece.SOL_LEGER_PLANCHES, Piece.SOL_LEGER_CARRELAGE};
		for (int k = 0; k < 5; k++) nappe(monde, so[k], 2114 + k * 6, -1, 1, 5, 9, k == 4 ? fini("sol_leger_carrelage_carrelage") : fini("sol_leger_batons_parquet"));
		String[] ci = {"ciel_etoiles", "ciel_lunes", "ciel_soleils", "ciel_frise"};
		for (int x = 0; x < 28; x++) for (int y = 0; y < 8; y++) poser(monde, 2114 + x, SOL + y, -1, bloc(y == 7 ? ci[3] : ci[Math.min(2, x / 9)]).defaultBlockState());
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
