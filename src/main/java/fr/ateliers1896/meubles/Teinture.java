package fr.ateliers1896.meubles;

import java.util.Locale;
import java.util.Map;

import fr.ateliers1896.Ateliers1896;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.DyeItem;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.state.BlockState;

/** Les seize teintures du jeu, en couleurs eteintes. */
public final class Teinture {
	/** Ton le plus clair de chaque couleur, dans l'ordre de DyeColor ; les ombres viennent de l'image. */
	private static final int[] CLAIRS = {0xe8e2d4, 0xc9854c, 0xa8708e, 0x96b0c4, 0xd6b870, 0x9fae6a, 0xd0a0a4, 0x86837f, 0xb9b4a8, 0x6f9c9a, 0x8a749c, 0x7288ae, 0x96735a, 0x7c9a74, 0xb05a4e, 0x504a48};
	private static final String[] NOMS = {"blanc", "orange", "magenta", "bleu clair", "jaune", "vert clair", "rose", "gris", "gris clair", "turquoise", "violet", "bleu", "brun", "vert", "rouge", "noir"};
	/** Materiau de mur vers le meme materiau dans chaque couleur, ou null. */
	public static Map<String, String[]> gammes = Map.of();

	private Teinture() {
	}

	public static DyeColor enMain(UseOnContext c) {
		Player j = c.getPlayer();
		return j != null && j.getItemInHand(c.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND).getItem() instanceof DyeItem d ? d.getDyeColor() : null;
	}

	public static int clair(DyeColor c) {
		return CLAIRS[c.getId()];
	}

	public static String nom(DyeColor c) {
		return NOMS[c.getId()];
	}

	/** Couleur suivante : d'origine, puis les seize. */
	public static DyeColor suivante(int teinte) {
		for (int i = 0; i < 16; i++) if (CLAIRS[i] == teinte) return i == 15 ? null : DyeColor.byId(i + 1);
		return DyeColor.byId(0);
	}

	/** Bloc de velours ou de bois peint de cette couleur. */
	public static BlockState bloc(boolean tissu, DyeColor c) {
		return BuiltInRegistries.BLOCK.getValue(Ateliers1896.id((tissu ? "velours_" : "bois_peint_") + c.getName().toLowerCase(Locale.ROOT))).defaultBlockState();
	}
}
