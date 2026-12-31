package fr.ateliers1896.essais;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Compas;
import fr.ateliers1896.compas.Dessin;
import fr.ateliers1896.compas.VouteEntite;
import fr.ateliers1896.Equerre;
import fr.ateliers1896.blocs.Colonne;
import fr.ateliers1896.blocs.Fenetre;
import fr.ateliers1896.blocs.Lambris;
import fr.ateliers1896.blocs.Partie;
import fr.ateliers1896.blocs.Place;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.phys.Vec3;
import fr.ateliers1896.pieces.PieceObjet;
import fr.ateliers1896.pieces.PieceEntite;
import fr.ateliers1896.pieces.PieceBloc;
import fr.ateliers1896.pieces.Peinture;
import fr.ateliers1896.forme.Piece;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

public class EssaisServeur {
	/** Chaque etat se pose, a un volume, et survit a une sauvegarde. */
	@GameTest(maxTicks = 400)
	public void tousLesEtats(GameTestHelper aide) {
		BlockPos ici = aide.absolutePos(new BlockPos(1, 2, 1));
		int etats = 0;
		for (Block bloc : Ateliers1896.BLOCS) {
			for (BlockState etat : bloc.getStateDefinition().getPossibleStates()) {
				if (etat.getShape(aide.getLevel(), ici).isEmpty()) throw new IllegalStateException("Volume vide : " + etat);
				CompoundTag sauve = NbtUtils.writeBlockState(etat);
				BlockState relu = NbtUtils.readBlockState(BuiltInRegistries.BLOCK, sauve);
				if (relu != etat) throw new IllegalStateException("Perdu a la relecture : " + etat);
				if (etat.rotate(Rotation.CLOCKWISE_90).rotate(Rotation.COUNTERCLOCKWISE_90) != etat) throw new IllegalStateException("Rotation fausse : " + etat);
				etats++;
			}
			aide.getLevel().setBlock(ici, bloc.defaultBlockState(), Block.UPDATE_ALL);
			if (!aide.getLevel().getBlockState(ici).is(bloc)) throw new IllegalStateException("Ne se pose pas : " + bloc);
		}
		aide.getLevel().setBlock(ici, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		Ateliers1896.JOURNAL.info("Essai : {} blocs, {} etats verifies", Ateliers1896.BLOCS.size(), etats);
		aide.succeed();
	}

	/** L'equerre fait le tour de toutes les formes et revient au depart. */
	@GameTest
	public void equerre(GameTestHelper aide) {
		Block depart = Ateliers1896.BLOCS.get(0);
		Block b = depart;
		int tours = 0;
		do {
			b = Equerre.suivant(b, false);
			tours++;
		} while (b != depart && tours < 100);
		if (b != depart || tours < 5) throw new IllegalStateException("L'equerre ne boucle pas");
		aide.succeed();
	}

	/** Les fenetres voisines se relient, la boiserie s'allonge en hauteur et reste un bloc plein. */
	@GameTest
	public void raccords(GameTestHelper aide) {
		Block fenetre = bloc("menuiserie_bleue_fenetre"), boiserie = bloc("brun_cire_lambris");
		BlockPos a = new BlockPos(1, 1, 1);
		aide.setBlock(a, fenetre);
		aide.setBlock(a.east(), fenetre);
		verifier(aide.getBlockState(a).getValue(Fenetre.DROITE) && !aide.getBlockState(a).getValue(Fenetre.GAUCHE), "fenetre de gauche");
		verifier(aide.getBlockState(a.east()).getValue(Fenetre.GAUCHE), "fenetre de droite");
		BlockPos b = new BlockPos(1, 1, 4);
		aide.setBlock(b, boiserie);
		aide.setBlock(b.above(), boiserie);
		verifier(aide.getBlockState(b).getValue(Lambris.PARTIE) == Partie.BAS && aide.getBlockState(b.above()).getValue(Lambris.PARTIE) == Partie.HAUT, "boiserie en hauteur");
		for (Direction d : Direction.values()) verifier(aide.getBlockState(b).isFaceSturdy(aide.getLevel(), aide.absolutePos(b), d), "boiserie pleine");
		aide.succeed();
	}

	/** Quatre colonnes en carre fusionnent sur toute leur hauteur, se separent, et s'engagent dans un mur. */
	@GameTest
	public void colonnes(GameTestHelper aide) {
		Block colonne = bloc("campan_vert_colonne");
		for (int x = 1; x < 3; x++) for (int z = 1; z < 3; z++) for (int y = 1; y < 4; y++) aide.setBlock(new BlockPos(x, y, z), colonne);
		BlockPos p = new BlockPos(1, 2, 1);
		verifier(Colonne.regler(aide.getLevel(), aide.absolutePos(p)), "fusion");
		int grosses = 0;
		for (int x = 1; x < 3; x++) for (int z = 1; z < 3; z++) for (int y = 1; y < 4; y++) if (aide.getBlockState(new BlockPos(x, y, z)).getValue(Colonne.PLACE).getSerializedName().length() == 2) grosses++;
		verifier(grosses == 12, "douze quarts, vu " + grosses);
		verifier(aide.getBlockState(p).getValue(Colonne.PARTIE) == Partie.MILIEU, "milieu de grosse colonne");
		aide.setBlock(new BlockPos(2, 2, 2), Blocks.AIR);
		verifier(aide.getBlockState(new BlockPos(1, 2, 2)).getValue(Colonne.PLACE) == Place.CENTRE, "separation");
		BlockPos m = new BlockPos(5, 1, 5);
		aide.setBlock(m.north(), Blocks.STONE);
		aide.setBlock(m, colonne);
		Colonne.regler(aide.getLevel(), aide.absolutePos(m));
		verifier(aide.getBlockState(m).getValue(Colonne.PLACE) == Place.NORD, "contre le mur");
		aide.setBlock(m.west(), Blocks.STONE);
		Colonne.regler(aide.getLevel(), aide.absolutePos(m));
		Colonne.regler(aide.getLevel(), aide.absolutePos(m));
		verifier(aide.getBlockState(m).getValue(Colonne.PLACE) == Place.COIN_NO, "dans l'angle : " + aide.getBlockState(m));
		// colonnes a chapiteau : quatre n'en font qu'une, puis se separent quand on en retire un bloc
		BlockState[] f = PieceObjet.TOUS.get(0).matieres();
		for (int k = 0; k < 4; k++) for (int y = 1; y < 4; y++) PieceObjet.poser(aide.getLevel(), aide.absolutePos(new BlockPos(3 + k % 2, y, 1 + k / 2)), Direction.UP, Direction.NORTH, Piece.COLONNE_LEGERE_CANNELE, f);
		BlockPos g = aide.absolutePos(new BlockPos(4, 2, 2));
		Peinture.regler(aide.getLevel(), g, (PieceEntite) aide.getLevel().getBlockEntity(g), Direction.SOUTH, g.getCenter(), true);
		for (int k = 0; k < 4; k++) for (int y = 1; y < 4; y++) verifier(((PieceEntite) aide.getLevel().getBlockEntity(aide.absolutePos(new BlockPos(3 + k % 2, y, 1 + k / 2)))).donnee().large() == 4 - k, "quart " + k + " de grosse colonne");
		aide.setBlock(new BlockPos(3, 2, 1), Blocks.AIR);
		verifier(((PieceEntite) aide.getLevel().getBlockEntity(aide.absolutePos(new BlockPos(4, 2, 1)))).donnee().large() == 0, "grosse colonne pas separee");
		Block cadre = bloc("campan_vert_dore_cadre");
		aide.setBlock(new BlockPos(5, 1, 1), cadre);
		aide.setBlock(new BlockPos(6, 1, 1), cadre);
		verifier(aide.getBlockState(new BlockPos(5, 1, 1)).getValue(BlockStateProperties.EAST), "cadre relie");
		aide.succeed();
	}

	/** Toutes les formes du compas se construisent, survivent a une sauvegarde et s'enlevent d'un coup. */
	@GameTest(maxTicks = 200)
	public void compas(GameTestHelper aide) {
		Block enduit = bloc("enduit_ocre");
		for (int x = 0; x < 7; x++) for (int z = 0; z < 7; z++) aide.setBlock(new BlockPos(x, 7, z), enduit);
		BlockPos vise = aide.absolutePos(new BlockPos(3, 7, 3)), coin = aide.absolutePos(new BlockPos(0, 7, 0));
		Compas.Emprise e = Compas.plafond(aide.getLevel(), vise.below());
		verifier(e.x1() - e.x0() == 6 && e.z1() - e.z0() == 6, "emprise du plafond " + e);
		for (Dessin.Forme forme : Dessin.Forme.values()) {
			if (!Dessin.Forme.lire(forme.id).equals(forme) || !new Dessin(forme, 7, 7, 100).courbe()) continue;
			essayer(aide, Compas.construire(aide.getLevel(), vise, forme, 0, null, null), forme, coin.offset(0, -10, 0), coin.offset(6, -1, 6));
		}
		aide.succeed();
	}

	/** Verifie ce que le compas vient de poser dans la zone, puis l'enleve. */
	private static void essayer(GameTestHelper aide, String message, Dessin.Forme forme, BlockPos a, BlockPos b) {
		verifier(message.startsWith(forme.nom + " : ") && message.contains("enlever"), message);
		BlockPos trouve = null;
		int blocs = 0, faces = 0;
		for (BlockPos p : BlockPos.betweenClosed(a, b)) if (aide.getLevel().getBlockEntity(p) instanceof VouteEntite v) {
			trouve = p.immutable();
			blocs++;
			faces += v.morceau().facettes(1, true).size();
			verifier(!v.morceau().volume(0, false).isEmpty() || !forme.volume, forme.nom + " : collision vide");
			CompoundTag sauve = v.saveWithFullMetadata(aide.getLevel().registryAccess());
			verifier(BlockEntity.loadStatic(p, v.getBlockState(), sauve, aide.getLevel().registryAccess()) instanceof VouteEntite w && w.morceau().dessin.forme == forme && w.morceau().dessin.rangs == v.morceau().dessin.rangs && w.ouvrage() == v.ouvrage(), forme.nom + " : perdu a la relecture");
		}
		verifier(trouve != null && faces > 0, forme.nom + " : rien a dessiner");
		Peinture.peindre(aide.getLevel(), trouve, trouve.getCenter().add(0, -3, 0), new Vec3(0, 1, 0), Blocks.STONE.defaultBlockState(), false, false);
		int enleves = Compas.enlever(aide.getLevel(), trouve, ((VouteEntite) aide.getLevel().getBlockEntity(trouve)).ouvrage());
		verifier(enleves == blocs, forme.nom + " : " + enleves + " enleves sur " + blocs);
	}

	/** Chaque piece se pose dans les quatre sens, se dessine, se peint, se sauve et se retire. */
	@GameTest(maxTicks = 200)
	public void pieces(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = {bloc("brun_cire").defaultBlockState(), bloc("brun_cire").defaultBlockState(), bloc("dorure").defaultBlockState(), bloc("verre_ambre").defaultBlockState()};
		Block pierre = bloc("pierre_lisse_5");
		int max = 0;
		for (Piece piece : fr.ateliers1896.Ateliers1896.PIECES.keySet()) for (Direction regard : new Direction[] {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST}) {
			for (BlockPos p : BlockPos.betweenClosed(0, 0, 0, 6, 6, 6)) aide.setBlock(p, Blocks.AIR);
			BlockPos a = new BlockPos(3, 1, 3);
			if (piece.genre == Piece.Genre.ARC) {
				Direction d = regard.getAxis() == Direction.Axis.Z ? Direction.EAST : Direction.SOUTH;
				for (int s = -3; s <= 3; s += 6) aide.setBlock(a.relative(d, s), pierre);
				for (int s = -1; s < 2; s += 2) verifier(PieceObjet.poser(monde, aide.absolutePos(a.relative(d, 2 * s)), Direction.UP, regard, piece, m) == null, piece.id + " : demi-arc refuse");
			} else if (piece == Piece.ARCHE_CINTRE || fr.ateliers1896.forme.Lot2.famille(piece) == fr.ateliers1896.forme.Lot2.Famille.ARCHE) {
				// une ouverture de trois blocs entre deux murs
				Direction d = regard.getAxis() == Direction.Axis.Z ? Direction.EAST : Direction.SOUTH;
				for (int s = -2; s <= 2; s += 4) for (int y = 0; y < 6; y++) aide.setBlock(a.relative(d, s).atY(y), pierre);
				verifier(PieceObjet.poser(monde, aide.absolutePos(a), Direction.UP, regard, piece, m) == null, piece.id + " refusee");
			} else if (piece.genre == Piece.Genre.KIT) verifier(PieceObjet.poser(monde, aide.absolutePos(a), Direction.UP, regard, piece, m) == null, piece.id + " refusee");
			else for (int n = 0; n < 3; n++) for (int y = 0; y < 2; y++) verifier(PieceObjet.poser(monde, aide.absolutePos(a.relative(regard.getClockWise(), n - 1).above(y)), Direction.UP, regard, piece, m) == null, piece.id);
			int blocs = 0, faces = 0;
			for (BlockPos q : BlockPos.betweenClosed(aide.absolutePos(BlockPos.ZERO), aide.absolutePos(new BlockPos(6, 6, 6)))) {
				if (!(monde.getBlockEntity(q) instanceof PieceEntite e)) continue;
				blocs++;
				int n = PieceBloc.facettes(monde, q).size();
				max = Math.max(max, n);
				faces += n;
				for (int s = 0; s < 4; s++) e.peindre(s, pierre.defaultBlockState());
				CompoundTag sauve = e.saveWithFullMetadata(monde.registryAccess());
				verifier(BlockEntity.loadStatic(q, e.getBlockState(), sauve, monde.registryAccess()) instanceof PieceEntite w && w.donnee().equals(e.donnee()) && w.matieres()[2].equals(pierre.defaultBlockState()), piece.id + " : perdu a la relecture");
				e.getBlockState().getShape(monde, q);
			}
			if (piece.genre == Piece.Genre.SOL && !fr.ateliers1896.forme.Toiles.est(piece)) verifier(faces > blocs * 6, piece.id + " : motif absent");
			verifier(blocs >= (piece.genre == Piece.Genre.KIT ? 1 : 5) && faces > 0, piece.id + " : " + blocs + " blocs, " + faces + " faces");
		}
		fr.ateliers1896.Ateliers1896.JOURNAL.info("Essai : {} pieces, {} faces au plus dans un bloc", fr.ateliers1896.Ateliers1896.PIECES.size(), max);
		aide.succeed();
	}

	/** Une fenetre haute garde une seule tete, et deux arches voisines se posent toutes les deux. */
	@GameTest(maxTicks = 100)
	public void toiles(GameTestHelper aide) {
		var monde = aide.getLevel();
		Block pierre = bloc("pierre_lisse_5");
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		for (int x = 0; x < 7; x++) for (int y = 0; y < 7; y++) aide.setBlock(new BlockPos(x, y, 1), x > 1 && x < 5 && y > 0 && y < 6 ? Blocks.AIR : pierre);
		verifier(PieceObjet.poser(monde, aide.absolutePos(new BlockPos(3, 3, 1)), Direction.UP, Direction.NORTH, Piece.FENETRE_GOTHIQUE, m, false, true) == null, "fenetre refusee");
		for (int x = 0; x < 3; x++) for (int y = 0; y < 5; y++) {
			verifier(monde.getBlockEntity(aide.absolutePos(new BlockPos(2 + x, 1 + y, 1))) instanceof PieceEntite e && e.donnee().large() == 3 && e.donnee().i() == x && e.donnee().coupes() == 5 && e.donnee().j() == y, "fenetre mal mesuree en " + x + ", " + y);
		}
		aide.setBlock(new BlockPos(3, 5, 1), pierre);
		verifier(monde.getBlockEntity(aide.absolutePos(new BlockPos(3, 1, 1))) instanceof PieceEntite e && e.donnee().coupes() == 4, "fenetre pas remesuree : " + ((PieceEntite) monde.getBlockEntity(aide.absolutePos(new BlockPos(3, 1, 1)))).donnee());
		for (int x = 0; x < 7; x++) for (int y = 0; y < 5; y++) aide.setBlock(new BlockPos(x, y, 4), x % 3 != 0 && y > 0 && y < 4 ? Blocks.AIR : pierre);
		for (int x = 1; x < 5; x += 3) {
			verifier(PieceObjet.poser(monde, aide.absolutePos(new BlockPos(x, 1, 4)), Direction.UP, Direction.NORTH, Piece.ARCHE_CINTRE, m) == null, "arche refusee");
			verifier(monde.getBlockEntity(aide.absolutePos(new BlockPos(x, 3, 4))) instanceof PieceEntite, "arche absente en " + x);
		}
		aide.succeed();
	}

	/** Un outil ne donne que l'etat du bloc, sans prevenir personne : la piece doit retrouver seule sa matiere, sa taille et son arche. Un rideau se ferme au clic. */
	@GameTest(maxTicks = 60)
	public void outils(GameTestHelper aide) {
		var monde = aide.getLevel();
		var etat = fr.ateliers1896.Ateliers1896.PIECES.get(Piece.CADRE_OVALE).defaultBlockState().setValue(PieceBloc.FINITION, 1);
		for (int x = 0; x < 3; x++) for (int y = 0; y < 4; y++) monde.setBlock(aide.absolutePos(new BlockPos(1 + x, 1 + y, 1)), etat, 2 | 16);
		for (int x = 0; x < 5; x++) for (int y = 0; y < 6; y++) aide.setBlock(new BlockPos(x, y, 5), x == 0 || x == 4 || y == 0 ? bloc("pierre_lisse_5") : Blocks.AIR);
		var arche = fr.ateliers1896.Ateliers1896.PIECES.get(Piece.ARCHE_T_OGIVE).defaultBlockState();
		for (int x = 1; x < 4; x++) for (int y = 1; y < 6; y++) monde.setBlock(aide.absolutePos(new BlockPos(x, y, 5)), arche, 2 | 16);
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) verifier(PieceObjet.poser(monde, aide.absolutePos(new BlockPos(2 + x, 1 + y, 3)), Direction.UP, Direction.NORTH, Piece.RIDEAU_DROIT, m) == null, "rideau refuse");
		aide.useBlock(new BlockPos(3, 2, 3));
		for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) verifier(fr.ateliers1896.forme.Lot2.ferme(((PieceEntite) monde.getBlockEntity(aide.absolutePos(new BlockPos(2 + x, 1 + y, 3)))).donnee()), "rideau reste ouvert");
		aide.runAfterDelay(5, () -> {
			PieceEntite e = (PieceEntite) monde.getBlockEntity(aide.absolutePos(new BlockPos(2, 2, 1)));
			verifier(e.donnee().large() == 3 && e.donnee().i() == 1 && e.donnee().coupes() == 4 && e.donnee().j() == 1, "cadre pose par un outil, mal mesure : " + e.donnee());
			verifier(!e.matieres()[0].is(Blocks.OAK_PLANKS), "cadre pose par un outil, sans matiere");
			monde.setBlock(aide.absolutePos(new BlockPos(3, 2, 1)), Blocks.AIR.defaultBlockState(), 2 | 16);
			PieceEntite a = null;
			for (int x = 1; x < 4; x++) if (monde.getBlockEntity(aide.absolutePos(new BlockPos(x, 1, 5))) instanceof PieceEntite w) a = w;
			verifier(a != null && a.donnee().large() == 3, "arche posee par un outil : " + (a == null ? null : a.donnee()));
			aide.runAfterDelay(5, () -> {
				verifier(e.donnee().large() == 2, "cadre pas remesure apres un retrait : " + e.donnee());
				aide.succeed();
			});
		});
	}

	/** L'equerre coupe et reunit les panneaux, retire le relief d'un cote, et peint la partie visee. */
	/** Chaque meuble se pose en entier, se teint, se relit, et disparait en entier. */
	@GameTest(maxTicks = 100)
	public void meubles(GameTestHelper aide) {
		net.minecraft.server.level.ServerLevel monde = aide.getLevel();
		BlockPos o = aide.absolutePos(new BlockPos(3, 1, 3));
		net.minecraft.world.entity.player.Player joueur = aide.makeMockPlayer(net.minecraft.world.level.GameType.CREATIVE);
		for (fr.ateliers1896.meubles.Meuble m : Ateliers1896.MEUBLES) for (Direction f : new Direction[] {Direction.NORTH, Direction.EAST}) {
			BlockState e = m.defaultBlockState().setValue(fr.ateliers1896.meubles.Meuble.FACE, f);
			monde.setBlock(o, e, Block.UPDATE_ALL);
			m.completer(monde, o, e);
			int n = 0;
			for (BlockPos p : BlockPos.betweenClosed(o.offset(-3, 0, -3), o.offset(3, 3, 3))) if (monde.getBlockState(p).is(m)) {
				n++;
				verifier(m.base(monde.getBlockState(p), p.immutable()).equals(o), m.desc.id + " : case mal reliee");
				monde.getBlockState(p).getCollisionShape(monde, p);
			}
			verifier(n == m.desc.cases.length, m.desc.id + " : " + n + " cases");
			verifier(monde.getBlockEntity(o) == null, m.desc.id + " : donnees inutiles sur un meuble non teint");
			m.teindre(monde, o, 0, 0x7288ae);
			verifier(monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite t && t.teinte(0) == 0x7288ae, m.desc.id + " : pas teint");
			net.minecraft.nbt.CompoundTag tag = monde.getBlockEntity(o).saveWithFullMetadata(monde.registryAccess());
			verifier(net.minecraft.world.level.block.entity.BlockEntity.loadStatic(o, monde.getBlockState(o), tag, monde.registryAccess()) instanceof fr.ateliers1896.meubles.MeubleEntite t && t.teinte(0) == 0x7288ae, m.desc.id + " : couleur perdue a la sauvegarde");
			m.teindre(monde, o, 0, -1);
			verifier(monde.getBlockEntity(o) == null, m.desc.id + " : donnees gardees");
			m.playerWillDestroy(monde, o, monde.getBlockState(o), joueur);
			monde.setBlock(o, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
			for (BlockPos p : BlockPos.betweenClosed(o.offset(-3, 0, -3), o.offset(3, 3, 3))) verifier(!monde.getBlockState(p).is(m), m.desc.id + " : morceau restant");
		}
		// une vitrine se garnit a main nue, garde sa couleur, puis se vide
		fr.ateliers1896.meubles.Meuble vi = (fr.ateliers1896.meubles.Meuble) bloc("vitrine");
		monde.setBlock(o, vi.defaultBlockState(), Block.UPDATE_ALL);
		vi.completer(monde, o, vi.defaultBlockState());
		int sets = fr.ateliers1896.meubles.Meubles.TOUS.contenus.size();
		for (int i = 1; i <= sets; i++) {
			monde.getBlockState(o.above()).useWithoutItem(monde, joueur, new net.minecraft.world.phys.BlockHitResult(o.above().getCenter(), Direction.NORTH, o.above(), false));
			verifier(monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.garni() == i, "vitrine : pas garnie, " + i);
		}
		vi.teindre(monde, o, 0, 0x7288ae);
		vi.teindre(monde, o, 0, -1);
		verifier(monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.garni() == sets, "vitrine : contenu perdu");
		vi.garnir(monde, o, 0);
		verifier(monde.getBlockEntity(o) == null, "vitrine : donnees gardees une fois vide");
		vi.playerWillDestroy(monde, o, monde.getBlockState(o), joueur);
		monde.setBlock(o, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		// on range des objets a la main dans une vitrine, dans les quatre sens, puis on les reprend
		fr.ateliers1896.meubles.Meuble vo = (fr.ateliers1896.meubles.Meuble) bloc("vitrine_ogivale");
		for (Direction f : Direction.Plane.HORIZONTAL) for (boolean centre : new boolean[] {false, true}) {
			BlockState ev = vo.defaultBlockState().setValue(fr.ateliers1896.meubles.Meuble.FACE, f).setValue(fr.ateliers1896.meubles.Meuble.CENTRE, centre);
			monde.setBlock(o, ev, Block.UPDATE_ALL);
			vo.completer(monde, o, ev);
			Direction g = f.getCounterClockWise();
			double de = centre ? .5 : 0;
			net.minecraft.world.phys.Vec3 oeil = new net.minecraft.world.phys.Vec3(o.getX() + .5 + 1.6 * f.getStepX() + de * g.getStepX(), o.getY() + 1.6, o.getZ() + .5 + 1.6 * f.getStepZ() + de * g.getStepZ());
			joueur.setPos(oeil.x, oeil.y - joueur.getEyeHeight(), oeil.z);
			joueur.setYRot(f.getOpposite().toYRot());
			joueur.setYHeadRot(f.getOpposite().toYRot());
			joueur.setXRot(12);
			String[] mis = {"livre_vert", "tasse", "fiole_bleue"};
			for (int i = 0; i < 3; i++) {
				net.minecraft.world.item.ItemStack pile = new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(Ateliers1896.id(mis[i])));
				joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, pile);
				pile.getItem().useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, pile, new net.minecraft.world.phys.BlockHitResult(o.above().getCenter(), f, o.above(), false)));
				verifier(monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.objets().size() == i + 1, "vitrine " + f + centre + " : " + mis[i] + " pas range");
			}
			fr.ateliers1896.meubles.MeubleEntite ve = (fr.ateliers1896.meubles.MeubleEntite) monde.getBlockEntity(o);
			verifier(ve.objets().getFirst().tour() == 0, "vitrine " + f + " : livre de travers, " + ve.objets());
			verifier(net.minecraft.world.level.block.entity.BlockEntity.loadStatic(o, monde.getBlockState(o), ve.saveWithFullMetadata(monde.registryAccess()), monde.registryAccess()) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.objets().equals(ve.objets()), "objets ranges perdus a la sauvegarde");
			vo.teindre(monde, o, 0, 0x7288ae);
			vo.teindre(monde, o, 0, -1);
			verifier(monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.objets().size() == 3, "vitrine : objets perdus en teignant");
			net.minecraft.world.InteractionResult repris = fr.ateliers1896.meubles.Composition.frapper(joueur, monde, net.minecraft.world.InteractionHand.MAIN_HAND, o.above(), f);
			verifier(repris == net.minecraft.world.InteractionResult.SUCCESS && monde.getBlockEntity(o) instanceof fr.ateliers1896.meubles.MeubleEntite v && v.objets().size() == 2, "vitrine " + f + centre + " : objet pas repris");
			vo.playerWillDestroy(monde, o, monde.getBlockState(o), joueur);
			monde.setBlock(o, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		}
		joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
		// quatre petits objets dans un bloc, au-dessus d'un bureau ; les lunettes montent sur le livre
		monde.setBlock(o, Blocks.OAK_PLANKS.defaultBlockState(), Block.UPDATE_ALL);
		String[] petits = {"livre_ouvert", "lunettes", "chandelle", "tasse"};
		double[][] ou = {{.35, .35}, {.35, .35}, {.85, .2}, {.8, .8}};
		for (int i = 0; i < 4; i++) {
			net.minecraft.world.item.ItemStack pile = new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(Ateliers1896.id(petits[i])));
			joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, pile);
			pile.getItem().useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, pile, new net.minecraft.world.phys.BlockHitResult(new net.minecraft.world.phys.Vec3(o.getX() + ou[i][0], o.getY() + 1, o.getZ() + ou[i][1]), Direction.UP, o, false)));
			verifier(monde.getBlockEntity(o.above()) instanceof fr.ateliers1896.meubles.CompositionEntite v && v.objets().size() == i + 1, petits[i] + " : pas pose");
		}
		fr.ateliers1896.meubles.CompositionEntite co = (fr.ateliers1896.meubles.CompositionEntite) monde.getBlockEntity(o.above());
		verifier(co.objets().get(1).y() > .05f, "lunettes : pas sur le livre");
		verifier(monde.getBlockState(o.above()).getLightEmission() == 11, "chandelle : pas de lumiere");
		net.minecraft.nbt.CompoundTag sac = co.saveWithFullMetadata(monde.registryAccess());
		verifier(net.minecraft.world.level.block.entity.BlockEntity.loadStatic(o.above(), monde.getBlockState(o.above()), sac, monde.registryAccess()) instanceof fr.ateliers1896.meubles.CompositionEntite v && v.objets().equals(co.objets()), "petits objets perdus a la sauvegarde");
		for (int i = 3; i > 0; i--) {
			fr.ateliers1896.meubles.Composition.frapper(joueur, monde, net.minecraft.world.InteractionHand.MAIN_HAND, o.above(), Direction.UP);
			verifier(co.objets().size() == i, "petit objet pas retire");
		}
		for (int i = 0; i < 2; i++) monde.setBlock(o.above(i), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		// piles de livres : un clic de plus la fait grandir, puis elle continue dans le bloc du dessus
		BlockPos h = o.above();
		for (int i = 1; i <= 6; i++) {
			String non = fr.ateliers1896.meubles.Composition.ajouter(monde, h, fr.ateliers1896.meubles.CompositionEntite.petit("livres_pile_1"), .5, .5, 0);
			fr.ateliers1896.meubles.CompositionEntite bas = (fr.ateliers1896.meubles.CompositionEntite) monde.getBlockEntity(h);
			verifier(non == null && bas.objets().size() == 1 && bas.objets().getFirst().desc().niveau == Math.min(i, 4), "pile de livres, " + i + " : " + non);
		}
		verifier(monde.getBlockEntity(h.above()) instanceof fr.ateliers1896.meubles.CompositionEntite v && v.objets().size() == 1 && v.objets().getFirst().desc().niveau == 2 && Math.abs(v.objets().getFirst().y()) < .01f, "pile de livres : ne continue pas au-dessus");
		for (int i = 0; i < 2; i++) monde.setBlock(h.above(i), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		// un bouquet va dans le vase ; une rangee se cale dans le bloc
		for (String q : new String[] {"vase_bleu", "bouquet"}) verifier(fr.ateliers1896.meubles.Composition.ajouter(monde, h, fr.ateliers1896.meubles.CompositionEntite.petit(q), .4, .6, 3) == null, q + " refuse");
		fr.ateliers1896.meubles.CompositionEntite va = (fr.ateliers1896.meubles.CompositionEntite) monde.getBlockEntity(h);
		verifier(va.objets().get(0).x() == va.objets().get(1).x() && Math.abs(va.objets().get(1).y() - 11 / 16f) < .01f, "bouquet hors du vase, " + va.objets());
		monde.setBlock(h, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		verifier(fr.ateliers1896.meubles.Composition.ajouter(monde, h, fr.ateliers1896.meubles.CompositionEntite.petit("livres_alignes"), .2, .3, 1) == null, "rangee refusee");
		verifier(fr.ateliers1896.meubles.Composition.ajouter(monde, h, fr.ateliers1896.meubles.CompositionEntite.petit("livre_cuir"), .5, .8, 0) == null, "livre devant la rangee refuse");
		fr.ateliers1896.meubles.CompositionEntite ra = (fr.ateliers1896.meubles.CompositionEntite) monde.getBlockEntity(h);
		verifier(ra.objets().getFirst().x() == .5f && (ra.objets().getFirst().tour() & 15) == 0 && ra.objets().size() == 2, "rangee de travers, " + ra.objets());
		// equerre : tous les livres du groupe, puis retour au premier ; pincette : un pixel, un seizieme de tour, l'autre objet ne bouge pas
		java.util.List<String> gr = fr.ateliers1896.meubles.Meubles.groupe("livre_cuir");
		for (int i = 1; i <= gr.size(); i++) {
			fr.ateliers1896.meubles.Composition.suivant(monde, h, new java.util.ArrayList<>(ra.objets()), 1, 1);
			verifier(ra.objets().get(1).desc().id.equals(gr.get(i % gr.size())), "equerre : " + ra.objets().get(1).desc().id);
		}
		fr.ateliers1896.meubles.CompositionEntite.Objet av = ra.objets().get(1), re = ra.objets().getFirst();
		for (int i : new int[] {0, 3, 4, 7}) {
			fr.ateliers1896.meubles.CompositionEntite.Objet ap = fr.ateliers1896.meubles.Pincette.bouger(monde, h, av, Direction.NORTH, i);
			float dx = ap.x() - av.x(), dy = ap.y() - av.y(), dz = ap.z() - av.z();
			verifier(Math.abs(dx - (i == 3 ? 1 / 16f : 0)) < 1e-4 && Math.abs(dy - (i == 4 ? 1 / 16f : 0)) < 1e-4 && Math.abs(dz + (i == 0 ? 1 / 16f : 0)) < 1e-4 && ap.tour() - av.tour() == (i == 7 ? 1 : 0), "pincette " + i + " : " + av + " -> " + ap);
			av = ap;
		}
		verifier(ra.objets().getFirst().equals(re) && ra.objets().get(1).equals(av), "pincette : l'autre objet a bouge");
		for (int i = 0; i < 2; i++) monde.setBlock(o.above(i), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		// chaque modele d'un groupe existe, un seul par groupe dans l'inventaire (sauf les vitrines), et toute variante a son dessin
		for (java.util.List<String> q : fr.ateliers1896.meubles.Meubles.TOUS.groupes) for (String i : q) verifier(bloc(i) instanceof fr.ateliers1896.meubles.Meuble m && (m.desc.cache == 1) == (!i.startsWith("vitrine") && !i.equals(q.getFirst())), "groupe : " + i);
		for (fr.ateliers1896.meubles.Meubles.Desc q : fr.ateliers1896.meubles.Meubles.TOUS.meubles) verifier(q.variantes < 2 || q.modeles.length == q.variantes, q.id + " : variantes");
		// canape de trois, teint d'un coup a l'equerre
		fr.ateliers1896.meubles.Meuble c = (fr.ateliers1896.meubles.Meuble) bloc("canape_sculpte");
		for (int x = 0; x < 3; x++) monde.setBlock(o.offset(x - 1, 0, 0), c.defaultBlockState(), Block.UPDATE_ALL);
		verifier(monde.getBlockState(o).getValue(fr.ateliers1896.meubles.Meuble.PLACE) == fr.ateliers1896.blocs.Banc.Place.MILIEU, "canape pas raccorde");
		joueur.getAbilities().instabuild = true;
		joueur.setPos(o.getX() + .5, o.getY() + .4, o.getZ() - 1.5);
		joueur.setXRot(25);
		joueur.setYRot(0);
		joueur.setYHeadRot(0);
		joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(Ateliers1896.EQUERRE));
		joueur.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BLUE_DYE));
		Ateliers1896.EQUERRE.useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, joueur.getMainHandItem(), new net.minecraft.world.phys.BlockHitResult(o.getCenter(), Direction.NORTH, o, false)));
		int vise = c.viser(monde.getBlockState(o), o, joueur.getEyePosition(), joueur.getLookAngle(), new float[3]);
		verifier(vise >= 0 && c.desc.matieres[vise].equals("vert"), "canape : matiere visee " + vise + ", oeil " + joueur.getEyePosition().subtract(o.getX(), o.getY(), o.getZ()) + ", regard " + joueur.getLookAngle());
		for (int x = 0; x < 3; x++) verifier(monde.getBlockEntity(o.offset(x - 1, 0, 0)) instanceof fr.ateliers1896.meubles.MeubleEntite, "canape : morceau " + x + " pas teint");
		// equerre seule : demi-bloc ; accroupi : couleurs d'origine, sur toute la rangee
		joueur.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
		net.minecraft.world.item.context.UseOnContext clic = new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, joueur.getMainHandItem(), new net.minecraft.world.phys.BlockHitResult(o.getCenter(), Direction.NORTH, o, false));
		Ateliers1896.EQUERRE.useOn(clic);
		for (int x = 0; x < 3; x++) verifier(monde.getBlockState(o.offset(x - 1, 0, 0)).getValue(fr.ateliers1896.meubles.Meuble.CENTRE) && monde.getBlockEntity(o.offset(x - 1, 0, 0)) instanceof fr.ateliers1896.meubles.MeubleEntite v && java.util.Arrays.stream(v.teintes()).anyMatch(q -> q >= 0), "canape : pas decale, ou couleur perdue");
		joueur.setShiftKeyDown(true);
		Ateliers1896.EQUERRE.useOn(clic);
		joueur.setShiftKeyDown(false);
		for (int x = 0; x < 3; x++) verifier(monde.getBlockEntity(o.offset(x - 1, 0, 0)) == null, "canape : couleur d'origine pas rendue");
		net.minecraft.world.phys.shapes.VoxelShape assise = monde.getBlockState(o).getCollisionShape(monde, o);
		verifier(Math.abs(assise.max(Direction.Axis.Y) - 9.5 / 16) < 1e-6 && assise.toAabbs().size() == 1, "canape : la hitbox n'est pas une dalle");
		joueur.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BLUE_DYE));
		// chaque meuble en modules : trois cote a cote se rattachent, puis se separent ; tous leurs modeles existent
		BlockPos r = o.offset(0, 0, 2);
		int modules = 0;
		for (fr.ateliers1896.meubles.Meuble t : Ateliers1896.MEUBLES) if (t.desc.joint == 1) {
			modules++;
			BlockPos[] p = {r.offset(-1, 0, 0), r, r.offset(1, 0, 0)};
			for (BlockPos q : p) {
				monde.setBlock(q, t.defaultBlockState(), Block.UPDATE_ALL);
				t.completer(monde, q, t.defaultBlockState());
			}
			fr.ateliers1896.blocs.Banc.Place[] v = {fr.ateliers1896.blocs.Banc.Place.DROITE, fr.ateliers1896.blocs.Banc.Place.MILIEU, fr.ateliers1896.blocs.Banc.Place.GAUCHE};
			for (int i = 0; i < 3; i++) {
				BlockState q = monde.getBlockState(p[i]);
				verifier(q.getValue(fr.ateliers1896.meubles.Meuble.PLACE) == v[i], t.desc.id + " : pas rattache, " + q);
				verifier(!t.modeles(q).isEmpty(), t.desc.id + " : rien a dessiner pour " + v[i]);
				for (fr.ateliers1896.meubles.Meubles.Modele d : t.modeles(q)) verifier(fr.ateliers1896.meubles.Meubles.faces(d.nom) != null, d.nom + " : modele absent");
			}
			for (int i : new int[] {1, 0, 2}) {
				t.playerWillDestroy(monde, p[i], monde.getBlockState(p[i]), joueur);
				monde.setBlock(p[i], Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
				if (i == 1) for (int k : new int[] {0, 2}) verifier(monde.getBlockState(p[k]).getValue(fr.ateliers1896.meubles.Meuble.PLACE) == fr.ateliers1896.blocs.Banc.Place.SEUL && !t.modeles(monde.getBlockState(p[k])).isEmpty(), t.desc.id + " : reste rattache");
			}
			for (BlockPos q : BlockPos.betweenClosed(r.offset(-2, 0, -1), r.offset(2, 3, 2))) verifier(!monde.getBlockState(q).is(t), t.desc.id + " : morceau restant");
		}
		verifier(modules == 60, "modules : " + modules);
		// un sol n'a pas de donnees ; un tapis rond s'y pose accroupi, prend son motif, puis s'agrandit
		BlockPos s = o.offset(0, 4, 0);
		BlockState parquet = Ateliers1896.PIECES.get(Piece.SOL_HONGRIE).defaultBlockState();
		for (BlockPos p : BlockPos.betweenClosed(s.offset(-2, 0, -2), s.offset(2, 0, 2))) monde.setBlock(p, parquet, Block.UPDATE_ALL);
		verifier(monde.getBlockEntity(s) == null, "sol : donnees inutiles");
		PieceObjet tapis = PieceObjet.TOUS.stream().filter(q -> q.piece == Piece.TAPIS_ROND_NUIT_PLEIN).findFirst().orElseThrow();
		joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(tapis));
		joueur.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, net.minecraft.world.item.ItemStack.EMPTY);
		for (int k = 0; k < 3; k++) {
			joueur.setShiftKeyDown(k == 0);
			tapis.useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, joueur.getMainHandItem(), new net.minecraft.world.phys.BlockHitResult(new Vec3(s.getX() + 0.9, s.getY() + 1, s.getZ() + 0.9), Direction.UP, s, false)));
			int cote = k + 1, n = 0;
			for (BlockPos p : BlockPos.betweenClosed(s.offset(-2, 0, -2), s.offset(2, 0, 2))) if (monde.getBlockEntity(p) instanceof PieceEntite w && w.donnee().piece() == Piece.TAPIS_ROND_NUIT_PLEIN) {
				n++;
				verifier(w.donnee().large() == cote && w.donnee().fond() == Piece.SOL_HONGRIE, "tapis rond : taille " + w.donnee().large() + ", sol " + w.donnee().fond());
			}
			verifier(n == cote * cote, "tapis rond : " + n + " blocs au lieu de " + cote * cote);
		}
		joueur.setShiftKeyDown(false);
		// un autre sol en main, clique sur le tapis : il passe dessous
		PieceObjet dessous = PieceObjet.TOUS.stream().filter(q -> q.piece != Piece.SOL_HONGRIE && fr.ateliers1896.forme.Lot2.sousTapis(q.piece)).findFirst().orElseThrow();
		dessous.useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(dessous), new net.minecraft.world.phys.BlockHitResult(s.getCenter().add(0, .5, 0), Direction.UP, s, false)));
		verifier(monde.getBlockEntity(s) instanceof PieceEntite w && w.donnee().fond() == dessous.piece, "tapis rond : sol pas glisse dessous");
		verifier(monde.getBlockState(s.above()).isAir(), "tapis rond : sol pose au-dessus");
		for (BlockPos p : BlockPos.betweenClosed(s.offset(-2, 0, -2), s.offset(2, 0, 2))) monde.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		// un reverbere de trois blocs : pied, fut, lanterne ; seule la lanterne eclaire, et le tout se peint d'un coup
		for (String nom : new String[] {"reverbere", "lustre_fer"}) {
			fr.ateliers1896.meubles.Meuble t = (fr.ateliers1896.meubles.Meuble) bloc(nom);
			for (int y = 0; y < 3; y++) monde.setBlock(s.above(y), t.defaultBlockState(), Block.UPDATE_ALL);
			fr.ateliers1896.blocs.Banc.Place[] v = {fr.ateliers1896.blocs.Banc.Place.DROITE, fr.ateliers1896.blocs.Banc.Place.MILIEU, fr.ateliers1896.blocs.Banc.Place.GAUCHE};
			int lampe = nom.equals("lustre_fer") ? 0 : 2;
			for (int y = 0; y < 3; y++) {
				BlockState q = monde.getBlockState(s.above(y));
				verifier(q.getValue(fr.ateliers1896.meubles.Meuble.PLACE) == v[y] && t.modeles(q).size() == 1, nom + " : morceau " + y + ", " + q);
				verifier(q.getLightEmission() > 0 == (y == lampe), nom + " : lumiere du morceau " + y);
			}
			joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(Ateliers1896.EQUERRE));
			Ateliers1896.EQUERRE.useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, joueur.getMainHandItem(), new net.minecraft.world.phys.BlockHitResult(s.getCenter(), Direction.NORTH, s, false)));
			for (int y = 0; y < 3; y++) verifier(monde.getBlockState(s.above(y)).getValue(fr.ateliers1896.meubles.Meuble.CENTRE) && monde.getBlockState(s.above(y)).getValue(fr.ateliers1896.meubles.Meuble.PLACE) == v[y], nom + " : pas decale d'un bloc");
			for (int y = 0; y < 3; y++) monde.setBlock(s.above(y), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		}
		joueur.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(Ateliers1896.EQUERRE));
		joueur.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BLUE_DYE));
		// un mur prend la meme texture dans la couleur de la teinture
		monde.setBlock(o.above(3), bloc("papier_ovale_vert").defaultBlockState(), Block.UPDATE_ALL);
		Ateliers1896.EQUERRE.useOn(new net.minecraft.world.item.context.UseOnContext(monde, joueur, net.minecraft.world.InteractionHand.MAIN_HAND, joueur.getMainHandItem(), new net.minecraft.world.phys.BlockHitResult(o.above(3).getCenter(), Direction.NORTH, o.above(3), false)));
		verifier(monde.getBlockState(o.above(3)).is(bloc("papier_ovale_bleu")), "papier pas teint : " + monde.getBlockState(o.above(3)));
		aide.succeed();
	}

	@GameTest
	public void equerrePieces(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState bois = bloc("brun_cire").defaultBlockState(), or = bloc("dorure").defaultBlockState();
		BlockState[] m = {bois, bois, bois, bloc("verre_ambre").defaultBlockState()};
		BlockPos a = aide.absolutePos(new BlockPos(2, 2, 2)), b = a.relative(Direction.EAST);
		for (BlockPos p : new BlockPos[] {a, b}) PieceObjet.poser(monde, p, Direction.UP, Direction.NORTH, Piece.PANNEAU, m);
		java.util.function.Supplier<java.util.List<Integer>> dessin = () -> PieceBloc.facettes(monde, a).stream().map(q -> q.m()).toList();
		java.util.List<Integer> unis = dessin.get();
		PieceEntite e = (PieceEntite) monde.getBlockEntity(a);
		Vec3 bord = new Vec3(a.getX() + 0.95, a.getY() + 0.5, a.getZ() + 1);
		Peinture.regler(monde, a, e, Direction.SOUTH, bord, false);
		verifier(!dessin.get().equals(unis), "panneaux non separes");
		Peinture.regler(monde, b, (PieceEntite) monde.getBlockEntity(b), Direction.SOUTH, new Vec3(b.getX() + 0.05, b.getY() + 0.5, b.getZ() + 1), false);
		verifier(dessin.get().equals(unis), "panneaux non reunis");
		Peinture.regler(monde, a, e, Direction.NORTH, bord, true);
		verifier(e.donnee().cotes() == 11, "relief non retire : " + e.donnee().cotes());
		Peinture.peindre(monde, a, new Vec3(a.getX() + 0.9, a.getY() + 0.5, a.getZ() + 4), new Vec3(0, 0, -1), or, false, true);
		verifier(e.matieres()[1].equals(or) && ((PieceEntite) monde.getBlockEntity(b)).matieres()[1].equals(or) && e.matieres()[0].equals(bois), "fond non peint");
		// le panneau mouluré n'a plus de filet : on l'essaie sur la marqueterie
		BlockPos c = a.above(4);
		PieceObjet.poser(monde, c, Direction.UP, Direction.NORTH, Piece.INCRUSTE, m);
		PieceEntite f = (PieceEntite) monde.getBlockEntity(c);
		Peinture.peindre(monde, c, new Vec3(c.getX() + 8.5 / 32, c.getY() + 0.5, c.getZ() + 4), new Vec3(0, 0, -1), or, false, false);
		verifier(f.matieres()[2].equals(or) && f.matieres()[0].equals(bois), "filet non peint");
		aide.succeed();
	}

	/** Clic sur un mur : la piece s'y colle, ne depasse pas derriere, et la suivante continue du meme cote. */
	@GameTest(maxTicks = 100)
	public void contreUnMur(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		int essais = 0;
		for (Piece piece : fr.ateliers1896.Ateliers1896.PIECES.keySet()) for (Direction face : Direction.Plane.HORIZONTAL) {
			if (!piece.applique() || piece.genre == Piece.Genre.KIT) continue;
			for (BlockPos p : BlockPos.betweenClosed(0, 0, 0, 6, 6, 6)) aide.setBlock(p, Blocks.AIR);
			BlockPos a = new BlockPos(3, 2, 3);
			aide.setBlock(a.relative(face.getOpposite()), bloc("pierre_lisse_5"));
			BlockPos p = aide.absolutePos(a);
			verifier(PieceObjet.poser(monde, p, face, face.getOpposite(), piece, m) == null, piece.id + " refusee sur un mur");
			// une arche peut laisser vide le bloc vise
			for (BlockPos q : BlockPos.betweenClosed(aide.absolutePos(BlockPos.ZERO), aide.absolutePos(new BlockPos(6, 6, 6)))) if (!(monde.getBlockEntity(p) instanceof PieceEntite) && monde.getBlockEntity(q) instanceof PieceEntite) p = q.immutable();
			verifier(monde.getBlockEntity(p) instanceof PieceEntite e && e.donnee().applique(), piece.id + " pas collee");
			int vues = 0;
			for (var f : PieceBloc.facettes(monde, p)) {
				boolean devant = false;
				for (int i = 0; i < 4; i++) devant |= (f.p()[3 * i] - 0.5) * face.getStepX() + (f.p()[3 * i + 2] - 0.5) * face.getStepZ() > -0.5001;
				verifier(devant, piece.id + " : face cachee dans le mur");
				vues++;
			}
			verifier(vues > 3, piece.id + " vide sur un mur");
			if (piece.genre == Piece.Genre.LIBRE) {
				verifier(PieceObjet.poser(monde, p.above(), Direction.UP, Direction.EAST, piece, m) == null && monde.getBlockEntity(p.above()) instanceof PieceEntite e && e.donnee().applique() && e.donnee().tour() == ((PieceEntite) monde.getBlockEntity(p)).donnee().tour(), piece.id + " : la suite n'est pas au mur");
			}
			essais++;
		}
		Ateliers1896.JOURNAL.info("Essai : {} poses contre un mur", essais);
		aide.succeed();
	}

	private static java.util.List<String> images(net.minecraft.world.level.Level monde, BlockPos p) {
		java.util.List<String> l = new java.util.ArrayList<>();
		for (var f : PieceBloc.facettes(monde, p)) if (f.m() >= fr.ateliers1896.forme.Peintre.IMAGE) l.add(fr.ateliers1896.forme.Peintre.IMAGES.get(f.m() - fr.ateliers1896.forme.Peintre.IMAGE));
		return l;
	}

	/** Un mur incline prend le sens de l'escalier, puis de ses voisins, et se lit d'un bloc a l'autre. */
	@GameTest
	public void murIncline(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		Direction[] sens = {Direction.EAST, Direction.WEST};
		for (Direction s : sens) for (Piece piece : fr.ateliers1896.Ateliers1896.PIECES.keySet()) {
			if (!piece.inclinable()) continue;
			for (BlockPos p : BlockPos.betweenClosed(0, 0, 0, 6, 6, 6)) aide.setBlock(p, Blocks.AIR);
			for (int i = 0; i < 3; i++) {
				int x = s == Direction.EAST ? 1 + i : 5 - i;
				aide.setBlock(new BlockPos(x, 1 + i, 3), bloc("pierre_lisse_9_escalier").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, s));
				for (int k = 0; k < 2; k++) verifier(PieceObjet.poser(monde, aide.absolutePos(new BlockPos(x, 1 + i + k, 2)), Direction.UP, Direction.NORTH, piece, m, true, false) == null, piece.id);
			}
			BlockPos c = aide.absolutePos(new BlockPos(s == Direction.EAST ? 2 : 4, 2, 2));
			PieceEntite e = (PieceEntite) monde.getBlockEntity(c);
			verifier(e.donnee().pente() && e.donnee().tour() == (s == Direction.EAST ? 0 : 2), piece.id + " monte du mauvais cote : " + e.donnee());
			boolean dessous = false;
			for (var f : PieceBloc.facettes(monde, c.above())) dessous |= f.m() >= 8 && f.m() < 16;
			verifier(dessous, piece.id + " : le rang du dessous manque");
		}
		aide.succeed();
	}

	/** L'equerre et un bloc dans l'autre main repeignent les blocs ordinaires et les anciens panneaux. */
	@GameTest
	public void repeindreOrdinaires(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockPos a = aide.absolutePos(new BlockPos(2, 2, 2));
		BlockState rouge = bloc("marbre_rouge_royal").defaultBlockState();
		Vec3 oeil = new Vec3(a.getX() + 0.5, a.getY() + 0.5, a.getZ() + 4), droit = new Vec3(0, 0, -1);
		monde.setBlock(a, bloc("campan_vert_escalier").defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.WEST), Block.UPDATE_ALL);
		Equerre.repeindre(monde, a, rouge, oeil, droit, false);
		verifier(monde.getBlockState(a).is(bloc("marbre_rouge_royal_escalier")) && monde.getBlockState(a).getValue(BlockStateProperties.HORIZONTAL_FACING) == Direction.WEST, "escalier non repeint");
		for (String id : new String[] {"brun_cire_lambris", "noyer_dore_lambris", "menuiserie_bleue_lambris", "campan_vert_dore_cadre", "marbre_breche_doree_clair_cadre"}) {
			monde.setBlock(a, bloc(id).defaultBlockState(), Block.UPDATE_ALL);
			monde.setBlock(a.above(), bloc(id).defaultBlockState(), Block.UPDATE_ALL);
			String r = Equerre.repeindre(monde, a, rouge, oeil, droit, true);
			for (BlockPos p : new BlockPos[] {a, a.above()}) verifier(monde.getBlockEntity(p) instanceof PieceEntite e && e.matieres()[1].equals(rouge) && !e.matieres()[2].equals(rouge), id + " : " + r);
		}
		aide.succeed();
	}

	private static Block bloc(String id) {
		return BuiltInRegistries.BLOCK.getValue(Ateliers1896.id(id));
	}

	private static void verifier(boolean juste, String quoi) {
		if (!juste) throw new IllegalStateException("Faux : " + quoi);
	}
}
