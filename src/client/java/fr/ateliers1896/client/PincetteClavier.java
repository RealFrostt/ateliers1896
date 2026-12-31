package fr.ateliers1896.client;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.meubles.Geste;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import org.lwjgl.glfw.GLFW;

/** Les fleches du clavier, la pincette en main : elles ne servent a rien d'autre dans le jeu. */
final class PincetteClavier {
	private static final int[] TOUCHES = {GLFW.GLFW_KEY_UP, GLFW.GLFW_KEY_DOWN, GLFW.GLFW_KEY_LEFT, GLFW.GLFW_KEY_RIGHT};
	private static final int[] ACCROUPI = {4, 5, 6, 7};
	private static int tenue = -1, depuis;

	private PincetteClavier() {
	}

	static void suivre(Minecraft jeu) {
		if (jeu.player == null || jeu.screen != null || !jeu.player.getMainHandItem().is(Ateliers1896.PINCETTE)) {
			tenue = -1;
			return;
		}
		long fenetre = GLFW.glfwGetCurrentContext();
		int t = -1;
		for (int i = 0; fenetre != 0 && i < 4; i++) if (GLFW.glfwGetKey(fenetre, TOUCHES[i]) == GLFW.GLFW_PRESS) t = i;
		if (t != tenue) depuis = 0;
		tenue = t;
		// un pas, une petite attente, puis la touche se repete
		if (t < 0 || depuis++ > 0 && (depuis < 8 || depuis % 2 == 0)) return;
		ClientPlayNetworking.send(new Geste(jeu.player.isShiftKeyDown() ? ACCROUPI[t] : t));
	}
}
