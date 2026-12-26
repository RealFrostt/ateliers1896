package fr.ateliers1896;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.ArrayList;
import java.util.Map;

import fr.ateliers1896.blocs.Caisson;
import fr.ateliers1896.blocs.Colonne;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Clic droit : forme suivante, ou place suivante pour une colonne. Accroupi : materiau suivant dans la meme famille. */
public class Equerre extends Item {
	private static final Map<Block, Catalogue.Fiche> FICHES = new HashMap<>();
	private static final Map<String, Map<String, Block>> PAR_MATERIAU = new LinkedHashMap<>();
	private static final Map<String, List<String>> SUITES = new HashMap<>();

	public Equerre(Properties proprietes) {
		super(proprietes);
	}

	static void ajouter(Catalogue.Fiche fiche, Block bloc) {
		FICHES.put(bloc, fiche);
		PAR_MATERIAU.computeIfAbsent(fiche.materiau, k -> new LinkedHashMap<>()).put(fiche.forme, bloc);
		List<String> suite = SUITES.computeIfAbsent(fiche.suite, k -> new ArrayList<>());
		if (!suite.contains(fiche.materiau)) suite.add(fiche.materiau);
	}

	/** Les morceaux d'arc et de voute se posent au compas, pas a la main. */
	static boolean cachee(String forme) {
		return forme.equals("arc") || forme.startsWith("voute");
	}

	/** Le meme materiau dans une autre forme, ou rien. */
	public static Block forme(Block bloc, String forme) {
		Catalogue.Fiche fiche = FICHES.get(bloc);
		return fiche == null ? null : PAR_MATERIAU.get(fiche.materiau).get(forme);
	}

	public static Block suivant(Block bloc, boolean changerMateriau) {
		Catalogue.Fiche fiche = FICHES.get(bloc);
		if (fiche == null) return null;
		if (changerMateriau) {
			List<String> suite = SUITES.get(fiche.suite);
			String autre = suite.get((suite.indexOf(fiche.materiau) + 1) % suite.size());
			return PAR_MATERIAU.get(autre).get(fiche.forme);
		}
		if (cachee(fiche.forme)) return null;
		List<Block> formes = new ArrayList<>();
		PAR_MATERIAU.get(fiche.materiau).forEach((forme, b) -> {
			if (!cachee(forme)) formes.add(b);
		});
		return formes.get((formes.indexOf(bloc) + 1) % formes.size());
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		Level monde = contexte.getLevel();
		Player joueur = contexte.getPlayer();
		BlockState avant = monde.getBlockState(contexte.getClickedPos());
		boolean accroupi = joueur != null && joueur.isShiftKeyDown();
		if (joueur != null && !joueur.getAbilities().instabuild) return InteractionResult.PASS;
		if (!accroupi && avant.getBlock() instanceof Caisson) {
			if (!monde.isClientSide()) Caisson.decaler(monde, contexte.getClickedPos());
			return InteractionResult.SUCCESS;
		}
		// une colonne contre un mur ou en carre : l'equerre change d'abord sa place
		if (!accroupi && avant.getBlock() instanceof Colonne) {
			if (monde.isClientSide()) return InteractionResult.SUCCESS;
			if (Colonne.regler(monde, contexte.getClickedPos())) return InteractionResult.SUCCESS;
		}
		Block apres = suivant(avant.getBlock(), accroupi);
		if (apres == null || apres == avant.getBlock()) return InteractionResult.PASS;
		if (!monde.isClientSide()) {
			monde.setBlock(contexte.getClickedPos(), apres.withPropertiesOf(avant), Block.UPDATE_ALL);
			if (joueur != null) joueur.displayClientMessage(apres.getName(), true);
		}
		return InteractionResult.SUCCESS;
	}
}
