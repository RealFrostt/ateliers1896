package fr.ateliers1896.client;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.blocs.Fenetre;
import fr.ateliers1896.compas.Compas;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.model.loading.v1.CustomUnbakedBlockStateModel;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.UnbakedModelDeserializer;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.TransparentBlock;

public class Ateliers1896Client implements ClientModInitializer {
	private static net.minecraft.client.renderer.block.model.BlockStateModel etale(net.minecraft.client.renderer.block.model.BlockStateModel m, net.minecraft.world.level.block.state.BlockState e) {
		net.minecraft.client.renderer.block.model.BlockStateModel mur = MurModele.de(m, e);
		return new Etalage.Modele(mur == null ? m : mur);
	}

	@Override
	public void onInitializeClient() {
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("voute"), VouteModele.Brut.CODEC);
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("piece"), PieceModele.Brut.CODEC);
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("meuble"), MeubleModele.Brut.CODEC);
		CustomUnbakedBlockStateModel.register(Ateliers1896.id("composition"), CompositionModele.Brut.CODEC);
		ModelLoadingPlugin.register(c -> c.modifyBlockModelAfterBake().register((modele, q) -> BuiltInRegistries.BLOCK.getKey(q.state().getBlock()).getNamespace().equals(Ateliers1896.ID) && !(modele instanceof MeubleModele) && !(modele instanceof CompositionModele) ? etale(modele, q.state()) : modele));
		UnbakedModelDeserializer.register(Ateliers1896.id("piece"), ObjetModele.LECTEUR);
		ClientTickEvents.END_CLIENT_TICK.register(client -> Composeur.envoyer());
		ClientTickEvents.END_CLIENT_TICK.register(PincetteClavier::suivre);
		Compas.menu = () -> Minecraft.getInstance().setScreen(new MenuCompas());
		Ateliers1896.TEINTES.forEach((bloc, teinte) -> ColorProviderRegistry.BLOCK.register((etat, monde, pos, indice) -> teinte, bloc));
		for (Block bloc : Ateliers1896.BLOCS) {
			if (bloc instanceof Fenetre || bloc instanceof TransparentBlock) BlockRenderLayerMap.putBlock(bloc, ChunkSectionLayer.TRANSLUCENT);
		}
	}
}
