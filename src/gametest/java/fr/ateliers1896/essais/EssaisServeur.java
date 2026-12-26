package fr.ateliers1896.essais;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.Compas;
import fr.ateliers1896.Equerre;
import fr.ateliers1896.blocs.Colonne;
import fr.ateliers1896.blocs.Courbe;
import fr.ateliers1896.blocs.Fenetre;
import fr.ateliers1896.blocs.Lambris;
import fr.ateliers1896.blocs.Partie;
import fr.ateliers1896.blocs.Place;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

public class EssaisServeur {
	/** Chaque etat se pose, a un volume, et survit a une sauvegarde. */
	@GameTest(maxTicks = 400)
	public void tousLesEtats(GameTestHelper aide) {
		BlockPos ici = aide.absolutePos(new BlockPos(1, 2, 1));
		int etats = 0;
		for (Block bloc : Ateliers1896.BLOCS) {
			for (BlockState etat : bloc.getStateDefinition().getPossibleStates()) {
				if (etat.getShape(aide.getLevel(), ici).isEmpty()) throw new IllegalStateException("Volume vide : " + etat);
				CompoundTag sauve = NbtUtils.writeBlockState(etat);
				BlockState relu = NbtUtils.readBlockState(BuiltInRegistries.BLOCK, sauve);
				if (relu != etat) throw new IllegalStateException("Perdu a la relecture : " + etat);
				if (etat.rotate(Rotation.CLOCKWISE_90).rotate(Rotation.COUNTERCLOCKWISE_90) != etat) throw new IllegalStateException("Rotation fausse : " + etat);
				etats++;
			}
			aide.getLevel().setBlock(ici, bloc.defaultBlockState(), Block.UPDATE_ALL);
			if (!aide.getLevel().getBlockState(ici).is(bloc)) throw new IllegalStateException("Ne se pose pas : " + bloc);
		}
		aide.getLevel().setBlock(ici, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		Ateliers1896.JOURNAL.info("Essai : {} blocs, {} etats verifies", Ateliers1896.BLOCS.size(), etats);
		aide.succeed();
	}

	/** L'equerre fait le tour de toutes les formes et revient au depart. */
	@GameTest
	public void equerre(GameTestHelper aide) {
		Block depart = Ateliers1896.BLOCS.get(0);
		Block b = depart;
		int tours = 0;
		do {
			b = Equerre.suivant(b, false);
			tours++;
		} while (b != depart && tours < 100);
		if (b != depart || tours < 5) throw new IllegalStateException("L'equerre ne boucle pas");
		aide.succeed();
	}

	/** Les fenetres voisines se relient, la boiserie s'allonge en hauteur et reste un bloc plein. */
	@GameTest
	public void raccords(GameTestHelper aide) {
		Block fenetre = bloc("menuiserie_bleue_fenetre"), boiserie = bloc("brun_cire_lambris");
		BlockPos a = new BlockPos(1, 1, 1);
		aide.setBlock(a, fenetre);
		aide.setBlock(a.east(), fenetre);
		verifier(aide.getBlockState(a).getValue(Fenetre.DROITE) && !aide.getBlockState(a).getValue(Fenetre.GAUCHE), "fenetre de gauche");
		verifier(aide.getBlockState(a.east()).getValue(Fenetre.GAUCHE), "fenetre de droite");
		BlockPos b = new BlockPos(1, 1, 4);
		aide.setBlock(b, boiserie);
		aide.setBlock(b.above(), boiserie);
		verifier(aide.getBlockState(b).getValue(Lambris.PARTIE) == Partie.BAS && aide.getBlockState(b.above()).getValue(Lambris.PARTIE) == Partie.HAUT, "boiserie en hauteur");
		for (Direction d : Direction.values()) verifier(aide.getBlockState(b).isFaceSturdy(aide.getLevel(), aide.absolutePos(b), d), "boiserie pleine");
		aide.succeed();
	}

	/** Quatre colonnes en carre fusionnent sur toute leur hauteur, se separent, et s'engagent dans un mur. */
	@GameTest
	public void colonnes(GameTestHelper aide) {
		Block colonne = bloc("campan_vert_colonne");
		for (int x = 1; x < 3; x++) for (int z = 1; z < 3; z++) for (int y = 1; y < 4; y++) aide.setBlock(new BlockPos(x, y, z), colonne);
		BlockPos p = new BlockPos(1, 2, 1);
		verifier(Colonne.regler(aide.getLevel(), aide.absolutePos(p)), "fusion");
		int grosses = 0;
		for (int x = 1; x < 3; x++) for (int z = 1; z < 3; z++) for (int y = 1; y < 4; y++) if (aide.getBlockState(new BlockPos(x, y, z)).getValue(Colonne.PLACE).getSerializedName().length() == 2) grosses++;
		verifier(grosses == 12, "douze quarts, vu " + grosses);
		verifier(aide.getBlockState(p).getValue(Colonne.PARTIE) == Partie.MILIEU, "milieu de grosse colonne");
		aide.setBlock(new BlockPos(2, 2, 2), Blocks.AIR);
		verifier(aide.getBlockState(new BlockPos(1, 2, 2)).getValue(Colonne.PLACE) == Place.CENTRE, "separation");
		BlockPos m = new BlockPos(5, 1, 5);
		aide.setBlock(m.north(), Blocks.STONE);
		aide.setBlock(m, colonne);
		Colonne.regler(aide.getLevel(), aide.absolutePos(m));
		verifier(aide.getBlockState(m).getValue(Colonne.PLACE) == Place.NORD, "contre le mur");
		Block cadre = bloc("campan_vert_dore_cadre");
		aide.setBlock(new BlockPos(5, 1, 1), cadre);
		aide.setBlock(new BlockPos(6, 1, 1), cadre);
		verifier(aide.getBlockState(new BlockPos(5, 1, 1)).getValue(BlockStateProperties.EAST), "cadre relie");
		aide.succeed();
	}

	/** Le compas ajuste l'arc et la voute a l'ouverture, puis sait les enlever par le meme clic. */
	@GameTest
	public void compas(GameTestHelper aide) {
		Block pierre = bloc("pierre_unie_7");
		for (int x = 0; x < 6; x++) for (int y = 1; y < 6; y++) if (x == 0 || x == 5 || y == 5) aide.setBlock(new BlockPos(x, y, 2), pierre);
		String m = Compas.tracer(aide.getLevel(), aide.absolutePos(new BlockPos(2, 5, 2)), Direction.NORTH, false);
		int morceaux = 0;
		for (int x = 1; x < 5; x++) for (int y = 1; y < 5; y++) if (aide.getBlockState(new BlockPos(x, y, 2)).getBlock() instanceof Courbe) morceaux++;
		verifier(morceaux == 6 || morceaux == 4, "arc de quatre blocs, vu " + morceaux + " : " + m);
		verifier(aide.getBlockState(new BlockPos(2, 2, 2)).isAir(), "le passage reste libre");
		aide.succeed();
	}

	@GameTest
	public void voute(GameTestHelper aide) {
		Block pierre = bloc("pierre_unie_7");
		for (int x = 0; x < 6; x++) for (int z = 0; z < 6; z++) for (int y = 1; y < 6; y++) if (x == 0 || x == 5 || z == 0 || z == 5 || y == 5) aide.setBlock(new BlockPos(x, y, z), pierre);
		String m = Compas.tracer(aide.getLevel(), aide.absolutePos(new BlockPos(2, 5, 3)), Direction.NORTH, true);
		verifier(m.startsWith("Voûte d'arêtes de 4"), m);
		for (int x = 1; x < 5; x++) for (int z = 1; z < 5; z++) verifier(aide.getBlockState(new BlockPos(x, 4, z)).getBlock() instanceof Courbe, "plafond complet " + x + " " + z);
		aide.succeed();
	}

	private static Block bloc(String id) {
		return BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(id));
	}

	private static void verifier(boolean juste, String quoi) {
		if (!juste) throw new IllegalStateException("Faux : " + quoi);
	}
}
