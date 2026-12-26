package fr.ateliers1896.client;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.blocs.Fenetre;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.world.level.block.Block;

public class Ateliers1896Client implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		Ateliers1896.TEINTES.forEach((bloc, teinte) -> ColorProviderRegistry.BLOCK.register((etat, monde, pos, indice) -> teinte, bloc));
		for (Block bloc : Ateliers1896.BLOCS) {
			if (bloc instanceof Fenetre) BlockRenderLayerMap.putBlock(bloc, ChunkSectionLayer.TRANSLUCENT);
		}
	}
}
