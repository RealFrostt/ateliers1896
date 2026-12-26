package fr.ateliers1896;

import java.util.HashMap;
import java.util.Map;

import fr.ateliers1896.blocs.*;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FenceBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/** Une forme nouvelle demande une ligne ici. Un materiau nouveau n'en demande aucune. */
final class Fabrique {
	private static final Map<String, Volumes> VOLUMES = new HashMap<>();

	private Fabrique() {
	}

	static Block creer(Catalogue.Fiche f, Catalogue catalogue, ResourceKey<Block> cle) {
		BlockBehaviour.Properties p = BlockBehaviour.Properties.of().setId(cle).strength(f.durete, f.durete * 4).sound(son(f.son));
		Volumes v = VOLUMES.computeIfAbsent(f.forme, n -> new Volumes(catalogue.formes.getOrDefault(n, Map.of())));
		return switch (f.forme) {
			case "plein" -> new Block(p);
			case "vitre" -> new Vitre(p.noOcclusion().isViewBlocking((e, m, q) -> false).isSuffocating((e, m, q) -> false));
			case "caisson", "caisson_peint" -> new Caisson(p, v);
			case "cadre" -> new Cadre(p);
			case "escalier" -> new Escalier(Blocks.STONE.defaultBlockState(), p);
			case "dalle" -> new SlabBlock(p);
			case "barriere" -> new FenceBlock(p);
			case "dalle_v" -> new DalleVerticale(p, v);
			case "muret" -> new Raccord(p, v, "poteau", "cote", 24);
			case "balustrade" -> new Raccord(p, v, "de", "bras", 24);
			case "pilier" -> new Pilier(p, v);
			case "panneau" -> new Panneau(p, v);
			case "couches" -> new Couches(p, v);
			case "quart" -> new Quart(p, v);
			case "corniche", "plinthe" -> new Moulure(p, v);
			case "colonne", "colonne_b" -> new Colonne(p, v);
			case "lambris" -> new Lambris(p);
			case "tenture" -> new Tenture(p, v);
			case "banc" -> new Banc(p.noOcclusion(), v);
			case "fenetre" -> new Fenetre(p.noOcclusion(), v);
			default -> throw new IllegalArgumentException("Forme inconnue : " + f.forme);
		};
	}

	private static SoundType son(String nom) {
		return switch (nom) {
			case "bois" -> SoundType.WOOD;
			case "verre" -> SoundType.GLASS;
			case "laine" -> SoundType.WOOL;
			default -> SoundType.STONE;
		};
	}

	private static class Vitre extends TransparentBlock {
		Vitre(BlockBehaviour.Properties p) {
			super(p);
		}
	}

	private static class Escalier extends StairBlock {
		Escalier(BlockState base, BlockBehaviour.Properties p) {
			super(base, p);
		}
	}
}
