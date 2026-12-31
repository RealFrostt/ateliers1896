package fr.ateliers1896;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

import fr.ateliers1896.blocs.Caisson;
import fr.ateliers1896.blocs.Colonne;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.pieces.Peinture;
import fr.ateliers1896.pieces.PieceObjet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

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

	public static Block suivant(Block bloc, boolean changerMateriau) {
		Catalogue.Fiche fiche = FICHES.get(bloc);
		if (fiche == null) return null;
		if (changerMateriau) {
			List<String> suite = SUITES.get(fiche.suite);
			String autre = suite.get((suite.indexOf(fiche.materiau) + 1) % suite.size());
			return PAR_MATERIAU.get(autre).get(fiche.forme);
		}
		List<Block> formes = new ArrayList<>(PAR_MATERIAU.get(fiche.materiau).values());
		return formes.get((formes.indexOf(bloc) + 1) % formes.size());
	}

	/** Donne une autre matiere a un bloc ordinaire. tout : aussi les blocs identiques qui se touchent. */
	public static String repeindre(Level monde, BlockPos pos, BlockState matiere, Vec3 oeil, Vec3 regard, boolean tout) {
		Block vieux = monde.getBlockState(pos).getBlock();
		Catalogue.Fiche f = FICHES.get(vieux);
		if (f == null) return "Équerre : ce bloc ne se repeint pas.";
		boolean panneau = f.forme.equals("lambris") || f.forme.equals("cadre");
		Catalogue.Fiche g = FICHES.get(matiere.getBlock());
		Block neuf = f.forme.equals("plein") ? matiere.getBlock() : g == null ? null : PAR_MATERIAU.get(g.materiau).get(f.forme);
		if (panneau && !PieceObjet.matiere(monde, pos, matiere)) return "Équerre : il faut un bloc plein dans l'autre main.";
		if (!panneau && neuf == null) return "Équerre : cette forme n'existe pas dans cette matière.";
		List<BlockPos> zone = new ArrayList<>(List.of(pos));
		Set<BlockPos> vus = new HashSet<>(zone);
		for (int i = 0; tout && i < zone.size() && zone.size() < 4096; i++) for (BlockPos q : BlockPos.betweenClosed(zone.get(i).offset(-1, -1, -1), zone.get(i).offset(1, 1, 1))) {
			BlockPos b = q.immutable();
			if (monde.getBlockState(b).is(vieux) && vus.add(b)) zone.add(b);
		}
		String nom = matiere.getBlock().getName().getString();
		if (!panneau) {
			for (BlockPos p : zone) monde.setBlock(p, neuf.withPropertiesOf(monde.getBlockState(p)), Block.UPDATE_ALL);
			return neuf.getName().getString() + (tout ? " (" + zone.size() + " blocs)." : ".");
		}
		BlockState[] m = new BlockState[4];
		String[] noms = Catalogue.anciens.get(f.materiau + "_" + f.forme);
		if (noms != null) for (int i = 0; i < 4; i++) m[i] = BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(noms[i])).defaultBlockState();
		if (m[0] == null) return "Équerre : ce bloc ne se repeint pas.";
		for (BlockPos p : zone) Peinture.convertir(monde, p, f.forme.equals("lambris") ? Piece.LAMBRIS : Piece.ENCADRE, m);
		String r = Peinture.peindre(monde, pos, oeil, regard, matiere, false, tout);
		return r.isEmpty() ? nom : r;
	}

	/** Ton clair d'un bloc, pour teindre un meuble de sa couleur. */
	private static int couleur(BlockState e, Level monde, BlockPos pos) {
		int c = Catalogue.couleurs.getOrDefault(BuiltInRegistries.BLOCK.getKey(e.getBlock()).getPath(), e.getMapColor(monde, pos).col), r = c >> 16 & 255, v = c >> 8 & 255, b = c & 255;
		double k = Math.min(1.5, 255. / Math.max(1, Math.max(r, Math.max(v, b))));
		return (int) (r * k) << 16 | (int) (v * k) << 8 | (int) (b * k);
	}

	@Override
	public InteractionResult useOn(UseOnContext contexte) {
		Level monde = contexte.getLevel();
		Player joueur = contexte.getPlayer();
		BlockState avant = monde.getBlockState(contexte.getClickedPos());
		boolean accroupi = joueur != null && joueur.isShiftKeyDown();
		if (joueur != null && !joueur.getAbilities().instabuild) return InteractionResult.PASS;
		BlockState enMain = joueur == null ? null : PieceObjet.bloc(joueur.getItemInHand(contexte.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND));
		// un petit objet : modele suivant dans son groupe
		if (joueur != null && enMain == null && fr.ateliers1896.meubles.Teinture.enMain(contexte) == null && (avant.getBlock() instanceof fr.ateliers1896.meubles.Composition || avant.getBlock() instanceof fr.ateliers1896.meubles.Meuble u && u.desc.petit() && fr.ateliers1896.meubles.Meubles.groupe(u.desc.id) != null)) {
			if (!monde.isClientSide() && fr.ateliers1896.meubles.Composition.equerre(monde, contexte.getClickedPos(), joueur) instanceof String t) joueur.displayClientMessage(Component.literal(t), true);
			return InteractionResult.SUCCESS;
		}
		if (fr.ateliers1896.meubles.Meuble.cliquer(contexte, enMain, enMain == null ? 0 : couleur(enMain, monde, contexte.getClickedPos()))) return InteractionResult.SUCCESS;
		if (Peinture.cliquer(contexte)) return InteractionResult.SUCCESS;
		// une teinture dans l'autre main : le meme materiau dans cette couleur, s'il existe
		net.minecraft.world.item.DyeColor teinture = fr.ateliers1896.meubles.Teinture.enMain(contexte);
		if (teinture != null && FICHES.containsKey(avant.getBlock())) {
			if (!monde.isClientSide()) {
				String[] g = fr.ateliers1896.meubles.Teinture.gammes.get(FICHES.get(avant.getBlock()).materiau);
				String texte = "Équerre : ce matériau n'existe pas en " + fr.ateliers1896.meubles.Teinture.nom(teinture) + ".";
				if (g != null && g[teinture.getId()] != null) texte = repeindre(monde, contexte.getClickedPos(), BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(g[teinture.getId()])).defaultBlockState(), joueur.getEyePosition(), joueur.getLookAngle(), accroupi);
				joueur.displayClientMessage(Component.literal(texte), true);
			}
			return InteractionResult.SUCCESS;
		}
		// un bloc dans l'autre main : on repeint, meme les blocs ordinaires du mod
		if (joueur != null && FICHES.containsKey(avant.getBlock())) {
			BlockState autre = PieceObjet.bloc(joueur.getItemInHand(contexte.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND));
			if (autre != null) {
				if (!monde.isClientSide()) joueur.displayClientMessage(Component.literal(repeindre(monde, contexte.getClickedPos(), autre, joueur.getEyePosition(), joueur.getLookAngle(), accroupi)), true);
				return InteractionResult.SUCCESS;
			}
		}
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
