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
		for (Piece piece : Piece.values()) for (Direction regard : new Direction[] {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST}) {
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
		fr.ateliers1896.Ateliers1896.JOURNAL.info("Essai : {} pieces, {} faces au plus dans un bloc", Piece.values().length, max);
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

	/** L'equerre coupe et reunit les panneaux, retire le relief d'un cote, et peint la partie visee. */
	@GameTest
	public void equerrePieces(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState bois = bloc("brun_cire").defaultBlockState(), or = bloc("dorure").defaultBlockState();
		BlockState[] m = {bois, bois, bois, bloc("verre_ambre").defaultBlockState()};
		BlockPos a = aide.absolutePos(new BlockPos(2, 2, 2)), b = a.relative(Direction.EAST);
		for (BlockPos p : new BlockPos[] {a, b}) PieceObjet.poser(monde, p, Direction.UP, Direction.NORTH, Piece.PANNEAU, m);
		int unis = PieceBloc.facettes(monde, a).size();
		PieceEntite e = (PieceEntite) monde.getBlockEntity(a);
		Vec3 bord = new Vec3(a.getX() + 0.95, a.getY() + 0.5, a.getZ() + 1);
		Peinture.regler(monde, a, e, Direction.SOUTH, bord, false);
		verifier(PieceBloc.facettes(monde, a).size() > unis, "panneaux non separes");
		Peinture.regler(monde, b, (PieceEntite) monde.getBlockEntity(b), Direction.SOUTH, new Vec3(b.getX() + 0.05, b.getY() + 0.5, b.getZ() + 1), false);
		verifier(PieceBloc.facettes(monde, a).size() == unis, "panneaux non reunis");
		Peinture.regler(monde, a, e, Direction.NORTH, bord, true);
		verifier(e.donnee().cotes() == 11, "relief non retire : " + e.donnee().cotes());
		Peinture.peindre(monde, a, new Vec3(a.getX() + 0.9, a.getY() + 0.5, a.getZ() + 4), new Vec3(0, 0, -1), or, false, true);
		verifier(e.matieres()[1].equals(or) && ((PieceEntite) monde.getBlockEntity(b)).matieres()[1].equals(or) && e.matieres()[0].equals(bois), "fond non peint");
		Peinture.peindre(monde, a, new Vec3(a.getX() + 2.1 / 16, a.getY() + 0.5, a.getZ() + 4), new Vec3(0, 0, -1), or, false, false);
		verifier(e.matieres()[2].equals(or) && e.matieres()[0].equals(bois), "filet non peint");
		aide.succeed();
	}

	/** Clic sur un mur : la piece s'y colle, ne depasse pas derriere, et la suivante continue du meme cote. */
	@GameTest(maxTicks = 100)
	public void contreUnMur(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		int essais = 0;
		for (Piece piece : Piece.values()) for (Direction face : Direction.Plane.HORIZONTAL) {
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

	/** Les troncons s'enchainent, des deux cotes ; accroupi, une piece de kit se colle au mur. */
	@GameTest
	public void kitArches(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		for (Direction s : new Direction[] {Direction.EAST, Direction.WEST, Direction.SOUTH, Direction.NORTH}) {
			for (BlockPos p : BlockPos.betweenClosed(0, 0, 0, 7, 7, 7)) aide.setBlock(p, Blocks.AIR);
			BlockPos a = aide.absolutePos(new BlockPos(s == Direction.WEST ? 6 : 1, 1, s == Direction.NORTH ? 6 : 1));
			monde.setBlock(a.relative(s.getOpposite()), Blocks.STONE.defaultBlockState(), Block.UPDATE_ALL);
			verifier(PieceObjet.poser(monde, a, s, s, Piece.TRONCON_DEPART, m) == null, "depart");
			// on vise n'importe quel bloc du depart : le suivant va au bout
			verifier(PieceObjet.poser(monde, a.relative(s), s, s, Piece.TRONCON_COUDE_HAUT, m) == null, "coude haut");
			verifier(monde.getBlockEntity(a.relative(s).above(2)) instanceof PieceEntite e && e.donnee().piece() == Piece.TRONCON_COUDE_HAUT && e.donnee().i() == 0 && e.donnee().j() == 0, "le coude ne part pas du bout, vers " + s);
			verifier(PieceObjet.poser(monde, a.relative(s).above(3), Direction.UP, s, Piece.TRONCON_DOUCE, m) == null, "pente douce");
			verifier(monde.getBlockEntity(a.relative(s, 3).above(5)) instanceof PieceEntite e && e.donnee().piece() == Piece.TRONCON_DOUCE, "la pente ne part pas du bout, vers " + s);
			verifier(PieceObjet.poser(monde, a, s, s, Piece.ARCHE_ANGLE_GRAND, m) != null, "pose par-dessus une autre piece");
		}
		for (BlockPos p : BlockPos.betweenClosed(0, 0, 0, 7, 7, 7)) aide.setBlock(p, Blocks.AIR);
		BlockPos b = aide.absolutePos(new BlockPos(3, 2, 3));
		monde.setBlock(b.north(), Blocks.STONE.defaultBlockState(), Block.UPDATE_ALL);
		verifier(PieceObjet.poser(monde, b, Direction.SOUTH, Direction.NORTH, Piece.ARCHE_ANGLE, m, false, true) == null && ((PieceEntite) monde.getBlockEntity(b)).donnee().applique(), "angle pas colle au mur");
		aide.succeed();
	}

	/** Le tapis choisit bords, angles et champ ; l'equerre change toute sa couleur ; vitrail, niche et rideau suivent leurs voisins. */
	@GameTest
	public void kitsPeints(GameTestHelper aide) {
		var monde = aide.getLevel();
		BlockState[] m = PieceObjet.TOUS.get(0).matieres();
		BlockPos a = aide.absolutePos(new BlockPos(1, 1, 1));
		for (int x = 0; x < 4; x++) for (int z = 0; z < 4; z++) PieceObjet.poser(monde, a.offset(x, 0, z), Direction.UP, Direction.EAST, x > 0 && x < 3 && z > 0 && z < 3 ? Piece.TAPIS_MOTIF : Piece.TAPIS, m);
		verifier(images(monde, a).contains("tapis0_angle") && images(monde, a.east()).contains("tapis0_bord"), "bords du tapis : " + images(monde, a));
		verifier(images(monde, a.offset(1, 0, 1)).contains("tapis0_motif2_0_1") && images(monde, a.offset(2, 0, 2)).contains("tapis0_motif2_1_0"), "motif : " + images(monde, a.offset(1, 0, 1)));
		Peinture.regler(monde, a, (PieceEntite) monde.getBlockEntity(a), Direction.UP, a.getCenter(), false);
		verifier(images(monde, a.offset(3, 0, 3)).contains("tapis1_angle"), "couleur du tapis : " + images(monde, a.offset(3, 0, 3)));
		BlockPos v = a.offset(0, 2, 0);
		for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) PieceObjet.poser(monde, v.offset(x, y, 0), Direction.UP, Direction.NORTH, Piece.VITRAIL_ROSACE, m);
		verifier(images(monde, v).contains("vitrail0_rosace2_0_0") && images(monde, v.offset(1, 1, 0)).contains("vitrail0_rosace2_1_1"), "rosace : " + images(monde, v));
		for (int y = 0; y < 3; y++) PieceObjet.poser(monde, v.offset(3, y, 0), Direction.UP, Direction.NORTH, Piece.VITRAIL_LANCETTE, m);
		verifier(images(monde, v.offset(3, 0, 0)).contains("vitrail0_lancette3_0_0") && images(monde, v.offset(3, 2, 0)).contains("vitrail0_lancette3_0_2"), "lancette : " + images(monde, v.offset(3, 2, 0)));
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
		for (Direction s : sens) for (Piece piece : Piece.values()) {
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
