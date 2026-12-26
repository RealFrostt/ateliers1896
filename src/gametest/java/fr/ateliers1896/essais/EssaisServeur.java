package fr.ateliers1896.essais;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.Equerre;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;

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

	/** Clic droit main vide en creatif : la forme change. En survie : rien ne bouge. */
	@GameTest
	public void reglage(GameTestHelper aide) {
		for (String id : new String[] {"campan_vert_colonne", "campan_vert_muret", "campan_vert_corniche", "campan_vert_quart", "brun_cire_lambris", "banc_1900"}) {
			BlockPos pos = new BlockPos(1, 2, 1);
			aide.setBlock(pos, BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(id)));
			BlockState avant = aide.getBlockState(pos);
			aide.useBlock(pos, aide.makeMockPlayer(GameType.SURVIVAL));
			if (aide.getBlockState(pos) != avant) throw new IllegalStateException("Regle en survie : " + id);
			aide.useBlock(pos, aide.makeMockPlayer(GameType.CREATIVE));
			if (aide.getBlockState(pos) == avant) throw new IllegalStateException("Ne se regle pas : " + id);
		}
		aide.succeed();
	}
}
