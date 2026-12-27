package fr.ateliers1896.client;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.blocs.Fenetre;
import fr.ateliers1896.compas.Compas;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.model.loading.v1.CustomUnbakedBlockStateModel;
import net.fabricmc.fabric.api.client.model.loading.v1.UnbakedModelDeserializer;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.TransparentBlock;

public class Ateliers1896Client implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("voute"), VouteModele.Brut.CODEC);
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("piece"), PieceModele.Brut.CODEC);
		UnbakedModelDeserializer.register(Ateliers1896.id("piece"), ObjetModele.LECTEUR);
		ClientTickEvents.END_CLIENT_TICK.register(client -> Composeur.envoyer());
		Compas.menu = () -> Minecraft.getInstance().setScreen(new MenuCompas());
		Ateliers1896.TEINTES.forEach((bloc, teinte) -> ColorProviderRegistry.BLOCK.register((etat, monde, pos, indice) -> teinte, bloc));
		for (Block bloc : Ateliers1896.BLOCS) {
			if (bloc instanceof Fenetre || bloc instanceof TransparentBlock) BlockRenderLayerMap.putBlock(bloc, ChunkSectionLayer.TRANSLUCENT);
		}
	}
}
