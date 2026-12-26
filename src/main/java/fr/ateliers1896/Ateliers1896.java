package fr.ateliers1896;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Enregistre tout ce que decrit le catalogue genere. Aucun materiau n'est nomme ici. */
public class Ateliers1896 implements ModInitializer {
	public static final String ID = "ateliers1896";
	public static final Logger JOURNAL = LoggerFactory.getLogger(ID);
	public static final List<Block> BLOCS = new ArrayList<>();
	public static final Map<Block, Integer> TEINTES = new HashMap<>();
	public static Item EQUERRE;
	public static Item COMPAS;

	public static Identifier id(String chemin) {
		return Identifier.fromNamespaceAndPath(ID, chemin);
	}

	@Override
	public void onInitialize() {
		Catalogue catalogue = Catalogue.charger();

		ResourceKey<Item> cleEquerre = ResourceKey.create(Registries.ITEM, id("equerre"));
		EQUERRE = Registry.register(BuiltInRegistries.ITEM, cleEquerre, new Equerre(new Item.Properties().setId(cleEquerre).stacksTo(1)));

		ResourceKey<Item> cleCompas = ResourceKey.create(Registries.ITEM, id("compas"));
		COMPAS = Registry.register(BuiltInRegistries.ITEM, cleCompas, new Compas(new Item.Properties().setId(cleCompas).stacksTo(1)));

		List<List<Item>> onglets = new ArrayList<>();
		for (int i = 0; i < catalogue.groupes.size(); i++) onglets.add(new ArrayList<>());

		for (Catalogue.Fiche fiche : catalogue.blocs) {
			ResourceKey<Block> cle = ResourceKey.create(Registries.BLOCK, id(fiche.id));
			Block bloc = Registry.register(BuiltInRegistries.BLOCK, cle, Fabrique.creer(fiche, catalogue, cle));
			ResourceKey<Item> cleObjet = ResourceKey.create(Registries.ITEM, id(fiche.id));
			Item objet = Registry.register(BuiltInRegistries.ITEM, cleObjet, new BlockItem(bloc, new Item.Properties().setId(cleObjet).useBlockDescriptionPrefix()));
			BLOCS.add(bloc);
			if (fiche.teinte != null) TEINTES.put(bloc, fiche.teinte);
			Equerre.ajouter(fiche, bloc);
			if (!Equerre.cachee(fiche.forme)) onglets.get(catalogue.groupes.indexOf(fiche.groupe)).add(objet);
		}

		for (int i = 0; i < onglets.size(); i++) {
			List<Item> objets = onglets.get(i);
			Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, id("groupe_" + i), FabricItemGroup.builder()
					.title(Component.translatable("itemGroup." + ID + "." + i))
					.icon(() -> new ItemStack(objets.get(0)))
					.displayItems((contexte, sortie) -> {
						sortie.accept(EQUERRE);
						sortie.accept(COMPAS);
						for (Item objet : objets) sortie.accept(objet);
					})
					.build());
		}

		JOURNAL.info("Ateliers 1896 : {} blocs enregistres", BLOCS.size());
	}
}
