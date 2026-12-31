package fr.ateliers1896;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import fr.ateliers1896.compas.Choix;
import fr.ateliers1896.compas.Compas;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.compas.VouteEntite;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.pieces.PieceBloc;
import fr.ateliers1896.pieces.PieceEntite;
import fr.ateliers1896.pieces.PieceObjet;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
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
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Enregistre tout ce que decrit le catalogue genere. Aucun materiau n'est nomme ici. */
public class Ateliers1896 implements ModInitializer {
	public static final String ID = "ateliers1896";
	public static final Logger JOURNAL = LoggerFactory.getLogger(ID);
	public static final List<Block> BLOCS = new ArrayList<>();
	public static final Map<Block, Integer> TEINTES = new HashMap<>();
	public static Item EQUERRE;
	public static Item PINCETTE;
	public static Item COMPAS;
	public static Block VOUTE;
	public static BlockEntityType<VouteEntite> VOUTE_ENTITE;
	public static final Map<Piece, PieceBloc> PIECES = new EnumMap<>(Piece.class);
	public static BlockEntityType<PieceEntite> PIECE_ENTITE;
	public static final List<fr.ateliers1896.meubles.Meuble> MEUBLES = new ArrayList<>();
	public static BlockEntityType<fr.ateliers1896.meubles.MeubleEntite> MEUBLE_ENTITE;
	public static fr.ateliers1896.meubles.Composition COMPOSITION;
	public static BlockEntityType<fr.ateliers1896.meubles.CompositionEntite> COMPOSITION_ENTITE;

	public static Identifier id(String chemin) {
		return Identifier.fromNamespaceAndPath(ID, chemin);
	}

	@Override
	public void onInitialize() {
		Catalogue catalogue = Catalogue.charger();

		ResourceKey<Item> cleEquerre = ResourceKey.create(Registries.ITEM, id("equerre"));
		EQUERRE = Registry.register(BuiltInRegistries.ITEM, cleEquerre, new Equerre(new Item.Properties().setId(cleEquerre).stacksTo(1)));

		ResourceKey<Item> clePincette = ResourceKey.create(Registries.ITEM, id("pincette"));
		PINCETTE = Registry.register(BuiltInRegistries.ITEM, clePincette, new fr.ateliers1896.meubles.Pincette(new Item.Properties().setId(clePincette).stacksTo(1)));

		ResourceKey<Item> cleCompas = ResourceKey.create(Registries.ITEM, id("compas"));
		COMPAS = Registry.register(BuiltInRegistries.ITEM, cleCompas, new Compas(new Item.Properties().setId(cleCompas).stacksTo(1)));

		ResourceKey<Block> cleVoute = ResourceKey.create(Registries.BLOCK, id("voute"));
		VOUTE = Registry.register(BuiltInRegistries.BLOCK, cleVoute, new Voute(BlockBehaviour.Properties.of().setId(cleVoute).strength(1.5f, 6).sound(SoundType.STONE).noOcclusion().dynamicShape().noLootTable().lightLevel(e -> e.getValue(Voute.LUMIERE) ? 15 : 0)));
		VOUTE_ENTITE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("voute"), FabricBlockEntityTypeBuilder.create(VouteEntite::new, VOUTE).build());

		for (Piece piece : Piece.values()) {
			if (piece.retiree()) continue;
			ResourceKey<Block> cle = ResourceKey.create(Registries.BLOCK, id(piece.id));
			BlockBehaviour.Properties p = BlockBehaviour.Properties.of().setId(cle).strength(1.5f, 6).sound(SoundType.WOOD).noLootTable();
			PIECES.put(piece, Registry.register(BuiltInRegistries.BLOCK, cle, new PieceBloc(piece, piece.genre.plein() ? p : p.noOcclusion().dynamicShape())));
		}
		PIECE_ENTITE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("piece"), FabricBlockEntityTypeBuilder.create(PieceEntite::new, PIECES.values().toArray(new Block[0])).build());
		Map<String, List<Item>> rangements = new LinkedHashMap<>();
		for (Catalogue.Objet o : catalogue.objets) {
			ResourceKey<Item> cle = ResourceKey.create(Registries.ITEM, id(o.id));
			PieceObjet objet = new PieceObjet(PIECES.get(Piece.valueOf(o.piece)), o.incline, o.variante, o.matieres, new Item.Properties().setId(cle));
			rangements.computeIfAbsent(o.onglet, k -> new ArrayList<>()).add(Registry.register(BuiltInRegistries.ITEM, cle, objet));
			PieceObjet.TOUS.add(objet);
		}
		for (String nom : catalogue.onglets) {
			List<Item> objets = rangements.get(nom);
			String cle = "pieces_" + catalogue.onglets.indexOf(nom);
			Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, id(cle), FabricItemGroup.builder().title(Component.translatable("itemGroup." + ID + "." + cle)).icon(() -> new ItemStack(objets.get(0))).displayItems((contexte, sortie) -> {
				sortie.accept(EQUERRE);
				sortie.accept(COMPAS);
				for (Item objet : objets) sortie.accept(objet);
			}).build());
		}

		List<List<Item>> meubles = new ArrayList<>();
		for (String o : fr.ateliers1896.meubles.Meubles.TOUS.onglets) meubles.add(new ArrayList<>());
		for (fr.ateliers1896.meubles.Meubles.Desc d : fr.ateliers1896.meubles.Meubles.TOUS.meubles) {
			ResourceKey<Block> cle = ResourceKey.create(Registries.BLOCK, id(d.id));
			fr.ateliers1896.meubles.Meuble m = Registry.register(BuiltInRegistries.BLOCK, cle, fr.ateliers1896.meubles.Meuble.creer((d.pose == 0 ? BlockBehaviour.Properties.of() : BlockBehaviour.Properties.of().dynamicShape()).setId(cle).strength(1, 4).sound(d.onglet == 4 ? SoundType.LANTERN : d.mou == 1 ? SoundType.WOOL : SoundType.WOOD).noOcclusion().lightLevel(e -> fr.ateliers1896.meubles.Meuble.lumiere(d, e)), d));
			MEUBLES.add(m);
			ResourceKey<Item> cleObjet = ResourceKey.create(Registries.ITEM, id(d.id));
			Item objetMeuble = Registry.register(BuiltInRegistries.ITEM, cleObjet, d.petit() ? new fr.ateliers1896.meubles.PetitObjet(m, new Item.Properties().setId(cleObjet).useBlockDescriptionPrefix()) : new BlockItem(m, new Item.Properties().setId(cleObjet).useBlockDescriptionPrefix()));
			if (d.cache == 0) meubles.get(d.onglet).add(objetMeuble);
		}
		ResourceKey<Block> cleComposition = ResourceKey.create(Registries.BLOCK, id("composition"));
		COMPOSITION = Registry.register(BuiltInRegistries.BLOCK, cleComposition, new fr.ateliers1896.meubles.Composition(BlockBehaviour.Properties.of().setId(cleComposition).strength(0.3f, 1).sound(SoundType.WOOD).noOcclusion().dynamicShape().noLootTable().lightLevel(e -> e.getValue(fr.ateliers1896.meubles.Composition.LUMIERE))));
		COMPOSITION_ENTITE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("composition"), FabricBlockEntityTypeBuilder.create(fr.ateliers1896.meubles.CompositionEntite::new, COMPOSITION).build());
		net.fabricmc.fabric.api.event.player.AttackBlockCallback.EVENT.register(fr.ateliers1896.meubles.Composition::frapper);
		MEUBLE_ENTITE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("meuble"), FabricBlockEntityTypeBuilder.create(fr.ateliers1896.meubles.MeubleEntite::new, MEUBLES.toArray(new Block[0])).build());
		for (int i = 0; i < meubles.size(); i++) {
			List<Item> objets = meubles.get(i);
			String cle = "meubles_" + i;
			Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, id(cle), FabricItemGroup.builder().title(Component.translatable("itemGroup." + ID + "." + cle)).icon(() -> new ItemStack(objets.get(0))).displayItems((contexte, sortie) -> {
				sortie.accept(EQUERRE);
				sortie.accept(PINCETTE);
				for (Item objet : objets) sortie.accept(objet);
			}).build());
		}

		net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.END_WORLD_TICK.register(fr.ateliers1896.pieces.Mesures::vider);
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STOPPED.register(s -> fr.ateliers1896.pieces.Mesures.oublier());

		PayloadTypeRegistry.playC2S().register(Choix.TYPE, Choix.CODEC);
		ServerPlayNetworking.registerGlobalReceiver(Choix.TYPE, (choix, contexte) -> Compas.choisir(contexte.player(), choix.forme(), choix.hauteur()));

		PayloadTypeRegistry.playC2S().register(fr.ateliers1896.meubles.Geste.TYPE, fr.ateliers1896.meubles.Geste.CODEC);
		ServerPlayNetworking.registerGlobalReceiver(fr.ateliers1896.meubles.Geste.TYPE, (geste, contexte) -> fr.ateliers1896.meubles.Pincette.geste(contexte.player(), geste.sens()));
		net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> fr.ateliers1896.meubles.Pincette.oublier(h.player.getUUID()));

		List<List<Item>> onglets = new ArrayList<>();
		for (int i = 0; i < catalogue.groupes.size(); i++) onglets.add(new ArrayList<>());

		for (Catalogue.Fiche fiche : catalogue.blocs) {
			ResourceKey<Block> cle = ResourceKey.create(Registries.BLOCK, id(fiche.id));
			Block bloc = Registry.register(BuiltInRegistries.BLOCK, cle, Fabrique.creer(fiche, catalogue, cle));
			ResourceKey<Item> cleObjet = ResourceKey.create(Registries.ITEM, id(fiche.id));
			Item objet = Registry.register(BuiltInRegistries.ITEM, cleObjet, bloc instanceof fr.ateliers1896.blocs.Colonne ? new fr.ateliers1896.pieces.ColonneObjet(bloc, new Item.Properties().setId(cleObjet).useBlockDescriptionPrefix()) : new BlockItem(bloc, new Item.Properties().setId(cleObjet).useBlockDescriptionPrefix()));
			BLOCS.add(bloc);
			if (fiche.teinte != null) TEINTES.put(bloc, fiche.teinte);
			Equerre.ajouter(fiche, bloc);
			onglets.get(catalogue.groupes.indexOf(fiche.groupe)).add(objet);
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
