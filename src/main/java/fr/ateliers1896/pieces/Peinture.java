package fr.ateliers1896.pieces;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import fr.ateliers1896.compas.Compas;
import fr.ateliers1896.compas.Dessin;
import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.compas.VouteEntite;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Piece;
import fr.ateliers1896.forme.Toiles;
import fr.ateliers1896.forme.Voisinage;
import fr.ateliers1896.forme.Voisinage.Donnee;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** L'equerre sur une piece ou sur une voute : change la matiere de la partie visee, ou regle la piece. */
public final class Peinture {
	private static final String[] PARTIES = {"Matière principale", "Fond", "Filet", "Vitre"}, VOUTE = {"Fond", "Nervures", "Panneaux", "Filet", "Vitre"};
	private static final Direction[] COTES = {Direction.SOUTH, Direction.EAST, Direction.NORTH, Direction.WEST}, SENS = {Direction.EAST, Direction.SOUTH, Direction.WEST, Direction.NORTH};

	private Peinture() {
	}

	/** Vrai si le bloc vise est une piece ou une voute : le clic est alors traite ici. */
	public static boolean cliquer(UseOnContext c) {
		Level monde = c.getLevel();
		Player joueur = c.getPlayer();
		BlockPos pos = c.getClickedPos();
		if (joueur == null || PieceBloc.rendu(monde, pos) == null && !(monde.getBlockEntity(pos) instanceof VouteEntite)) return false;
		if (monde.isClientSide()) return true;
		BlockState autre = PieceObjet.bloc(joueur.getItemInHand(c.getHand() == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND));
		// une teinture : velours sur les rideaux, bois peint ailleurs
		net.minecraft.world.item.DyeColor d = fr.ateliers1896.meubles.Teinture.enMain(c);
		if (d != null) {
			Donnee p = PieceBloc.rendu(monde, pos) instanceof PieceEntite.Rendu e ? e.donnee() : null;
			if (p != null && Lot2.famille(p.piece()) == Lot2.Famille.TAPIS) {
				joueur.displayClientMessage(Component.literal("Équerre : ce tapis existe déjà en six couleurs, dans son onglet."), true);
				return true;
			}
			autre = fr.ateliers1896.meubles.Teinture.bloc(p != null && Lot2.famille(p.piece()) == Lot2.Famille.RIDEAU, d);
		}
		boolean plein = PieceObjet.matiere(monde, pos, autre), vitre = PieceObjet.vitre(monde, pos, autre);
		String texte;
		if (plein || vitre) texte = peindre(monde, pos, joueur.getEyePosition(), joueur.getLookAngle(), autre, vitre, joueur.isShiftKeyDown());
		else if (monde.getBlockEntity(pos) instanceof PieceEntite e) texte = regler(monde, pos, e, c.getClickedFace(), c.getClickLocation(), joueur.isShiftKeyDown());
		else texte = "Équerre : prends un bloc dans l'autre main pour changer la matière visée.";
		joueur.displayClientMessage(Component.literal(texte), true);
		return true;
	}

	/** Un ancien panneau devient le meme dessin, mais a peindre : materiau d'origine partout. */
	public static boolean convertir(Level monde, BlockPos pos, Piece piece, BlockState[] m) {
		monde.setBlock(pos, fr.ateliers1896.Ateliers1896.PIECES.get(piece).defaultBlockState(), net.minecraft.world.level.block.Block.UPDATE_ALL);
		if (!(monde.getBlockEntity(pos) instanceof PieceEntite e)) return false;
		e.definir(m, 15, 0, 0, 0, 0);
		return true;
	}

	/** Partie touchee par le regard, autour du bloc vise : {position, numero} ou null. */
	public static Object[] viser(Level monde, BlockPos pos, Vec3 oeil, Vec3 regard) {
		double loin = Double.POSITIVE_INFINITY;
		Object[] r = null;
		double[] d = {regard.x, regard.y, regard.z};
		for (BlockPos q : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 1, 1))) {
			List<Facette> l = PieceBloc.rendu(monde, q) != null ? PieceBloc.facettes(monde, q) : monde.getBlockEntity(q) instanceof VouteEntite v && v.morceau() != null ? v.morceau().facettes(v.getBlockState().getValue(Voute.TOUR), v.getBlockState().getValue(Voute.MIROIR)) : List.of();
			double[] o = {oeil.x - q.getX(), oeil.y - q.getY(), oeil.z - q.getZ()};
			for (Facette f : l) {
				if (f.nx() * d[0] + f.ny() * d[1] + f.nz() * d[2] > 0) continue;
				double k = f.toucher(o, d);
				if (k < loin) {
					loin = k;
					// un mur incline montre aussi le bloc du dessous
					if (f.m() >= Toiles.CODE) {
						double[] t = f.placer(o, d, k);
						r = new Object[] {q.immutable(), Toiles.partie(f.m(), t[0], t[1])};
					} else r = f.m() >= 16 ? new Object[] {q.immutable(), 0} : f.m() >= 8 ? new Object[] {q.below().immutable(), f.m() - 8} : new Object[] {q.immutable(), f.m()};
				}
			}
		}
		return r;
	}

	public static String peindre(Level monde, BlockPos pos, Vec3 oeil, Vec3 regard, BlockState matiere, boolean vitre, boolean tout) {
		Object[] v = viser(monde, pos, oeil, regard);
		BlockPos p = v == null ? pos : (BlockPos) v[0];
		int n = v == null ? 0 : (int) v[1];
		String nom = matiere.getBlock().getName().getString();
		if (monde.getBlockEntity(p) instanceof VouteEntite e) {
			if (e.morceau() == null) return "Équerre : rien à changer ici.";
			if (vitre || n > Dessin.VERRE) n = Dessin.VERRE;
			else if (n == Dessin.VERRE) return "Équerre : prends un verre dans l'autre main pour les vitres.";
			int q = n;
			int c = Compas.parcourir(monde, p, (b, w) -> w.definir(w.morceau().peindre(q, matiere), w.ouvrage()));
			return VOUTE[n] + " : " + nom + " (" + c + " blocs).";
		}
		if (!(PieceBloc.entite(monde, p) instanceof PieceEntite e)) return "Équerre : rien à changer ici.";
		boolean rond = Lot2.rond(e.donnee().piece());
		tout |= rond;
		if (vitre || n > 3) n = 3;
		else if (n == 3) return "Équerre : prends un verre dans l'autre main pour les vitres.";
		if (n == 3 && !vitre) return "Équerre : prends un verre dans l'autre main pour les vitres.";
		if (!tout) {
			e.peindre(n, matiere);
			return PARTIES[n] + " : " + nom + ". Accroupi : toutes les pièces identiques qui se touchent.";
		}
		Set<BlockPos> vus = new HashSet<>(Set.of(p));
		Deque<BlockPos> file = new ArrayDeque<>(vus);
		int c = 0;
		while (!file.isEmpty() && c < 4096) {
			BlockPos a = file.poll();
			if (PieceBloc.entite(monde, a) instanceof PieceEntite f) {
				if (rond) f.entourer(matiere);
				else f.peindre(n, matiere);
			}
			c++;
			for (BlockPos q : BlockPos.betweenClosed(a.offset(-1, -1, -1), a.offset(1, 1, 1))) {
				BlockPos b = q.immutable();
				if (!vus.contains(b) && monde.getBlockState(b).getBlock() == e.getBlockState().getBlock()) {
					vus.add(b);
					file.add(b);
				}
			}
		}
		if (rond) return "Sol autour du tapis : " + nom + ".";
		return PARTIES[n] + " : " + nom + " (" + c + " pièces).";
	}

	/** Meme famille : un tapis et son motif, un rideau et son lambrequin, les vitraux entre eux. */
	private static boolean parent(Piece a, Piece b) {
		return a.variantes() == b.variantes() && a.genre == b.genre && a.id.substring(0, 2).equals(b.id.substring(0, 2)) || a.genre == Piece.Genre.MURAL && b.genre == Piece.Genre.MURAL && a.variantes() == 4 && b.variantes() == 4;
	}

	/** Sans bloc dans l'autre main : couper un panneau, decorer un autre cote, tourner. */
	public static String regler(Level monde, BlockPos pos, PieceEntite e, Direction face, Vec3 point, boolean accroupi) {
		Donnee d = e.donnee();
		if (d == null) return "";
		// apres une copie d'Axiom ou de WorldEdit, un clic remet la fenetre a sa taille
		if (Toiles.est(d.piece())) PieceBloc.rafraichir(monde, pos);
		if (d.piece().id.startsWith("tapis_rond_")) return "Tapis rond : clique dessus avec le même tapis pour l'agrandir. Équerre et un bloc : le sol autour.";
		if (Lot2.famille(d.piece()) == Lot2.Famille.TAPIS) {
			int f = Lot2.ferme(d) ? 0 : 4;
			Set<BlockPos> vus = new HashSet<>(Set.of(pos));
			Deque<BlockPos> file = new ArrayDeque<>(vus);
			while (!file.isEmpty() && vus.size() < 4096) {
				BlockPos a = file.poll();
				if (monde.getBlockEntity(a) instanceof PieceEntite w) w.tirer(f);
				for (Direction s : Direction.values()) if (monde.getBlockState(a.relative(s)).getBlock() == e.getBlockState().getBlock() && vus.add(a.relative(s))) file.add(a.relative(s));
			}
			return f == 0 ? "Équerre : tapis avec bordure." : "Équerre : champ seul, sans bordure, comme un papier peint.";
		}
		if (Lot2.famille(d.piece()) == Lot2.Famille.COLONNE && accroupi) return PieceBloc.fusionner(monde, pos, d);
		if (Lot2.famille(d.piece()) == Lot2.Famille.PLAT) {
			if (accroupi) {
				monde.setBlock(pos, monde.getBlockState(pos).cycle(Voute.MIROIR), net.minecraft.world.level.block.Block.UPDATE_ALL);
				PieceBloc.rafraichir(monde, pos);
				return Lot2.mur(d) ? "Équerre : panneau centré." : "Équerre : panneau collé au mur.";
			}
			if (d.piece() != Piece.PLAT_CLAIRE && d.piece() != Piece.PLAT_PICS) return "Équerre, accroupi : centrer ou coller au mur.";
			int n = (d.i() + 1) % 9;
			e.prolonger(n);
			return "Équerre : prolongé de " + n + " bloc" + (n > 1 ? "s" : "") + " vers le bas. Accroupi : centrer ou coller au mur.";
		}
		if (Toiles.est(d.piece()) && d.piece().variantes() == 1) return "Équerre : prends un bloc dans l'autre main pour changer la partie visée. Accroupi : toute la pièce.";
		if (d.pente()) {
			monde.setBlock(pos, monde.getBlockState(pos).setValue(Voute.TOUR, (d.tour() + 2) % 4), net.minecraft.world.level.block.Block.UPDATE_ALL);
			return "Équerre : pente inversée.";
		}
		if (d.piece().variantes() > 1) {
			int n = d.piece().variantes(), apres = (Math.floorMod(d.i(), n) + 1) % n, c = 0;
			boolean seul = d.piece() == Piece.BIBLIOTHEQUE_OBJET;
			Set<BlockPos> vus = new HashSet<>(Set.of(pos));
			Deque<BlockPos> file = new ArrayDeque<>(vus);
			while (!file.isEmpty() && c < 4096) {
				BlockPos a = file.poll();
				((PieceEntite) monde.getBlockEntity(a)).varier(apres);
				PieceBloc.rafraichir(monde, a);
				c++;
				if (!seul) for (BlockPos q : BlockPos.betweenClosed(a.offset(-1, -1, -1), a.offset(1, 1, 1))) {
					BlockPos b = q.immutable();
					if (!vus.contains(b) && monde.getBlockEntity(b) instanceof PieceEntite w && w.donnee() != null && parent(w.donnee().piece(), d.piece()) && Math.floorMod(w.donnee().i(), n) == Math.floorMod(d.i(), n)) {
						vus.add(b);
						file.add(b);
					}
				}
			}
			return seul ? "Équerre : objet suivant." : "Équerre : couleur suivante (" + c + " blocs).";
		}
		if (d.piece().genre == Piece.Genre.MUR && face.getAxis().isHorizontal()) {
			int local = -1;
			for (int s = 0; s < 4; s++) if (COTES[Voisinage.cote(d, s)] == face) local = s;
			boolean decore = (d.cotes() >> local & 1) == 1;
			if (!decore || accroupi) {
				e.regler(d.cotes() ^ 1 << local, d.coupes());
				PieceBloc.rafraichir(monde, pos);
				return decore ? "Équerre : relief retiré de ce côté." : "Équerre : relief ajouté de ce côté.";
			}
			if (d.piece() == Piece.PANNEAU || d.piece() == Piece.INCRUSTE || d.piece() == Piece.ENCADRE) {
				Direction droite = face.getCounterClockWise();
				double u = (point.x - pos.getX() - 0.5) * droite.getStepX() + (point.z - pos.getZ() - 0.5) * droite.getStepZ(), v = point.y - pos.getY() - 0.5;
				Direction vers = Math.abs(u) > Math.abs(v) ? u > 0 ? droite : droite.getOpposite() : v > 0 ? Direction.UP : Direction.DOWN;
				int sens = vers == Direction.UP ? 4 : vers == Direction.DOWN ? 5 : 0, inverse = sens == 4 ? 5 : 4;
				if (sens == 0) for (int s = 0; s < 4; s++) if (SENS[s] == vers) {
					sens = s;
					inverse = (s + 2) % 4;
				}
				int bit = 1 << Voisinage.bitCoupe(d, sens);
				PieceEntite w = monde.getBlockEntity(pos.relative(vers)) instanceof PieceEntite q && q.donnee() != null && q.donnee().piece() == d.piece() ? q : null;
				int autre = w == null ? 0 : 1 << Voisinage.bitCoupe(w.donnee(), inverse);
				boolean coupe = (d.coupes() & bit) != 0 || w != null && (w.donnee().coupes() & autre) != 0;
				e.regler(d.cotes(), coupe ? d.coupes() & ~bit : d.coupes() | bit);
				if (w != null && coupe) w.regler(w.donnee().cotes(), w.donnee().coupes() & ~autre);
				return coupe ? "Équerre : panneaux réunis de ce côté." : "Équerre : panneaux séparés de ce côté.";
			}
			return "Équerre : prends un bloc dans l'autre main pour changer la partie visée. Accroupi : enlève le relief.";
		}
		if (d.piece().genre == Piece.Genre.LIBRE || d.piece().genre == Piece.Genre.FRISE || d.piece() == Piece.PLANCHER) {
			monde.setBlock(pos, monde.getBlockState(pos).setValue(Voute.TOUR, (d.tour() + 1) % 4), net.minecraft.world.level.block.Block.UPDATE_ALL);
			return "Équerre : pièce tournée.";
		}
		return "Équerre : prends un bloc dans l'autre main pour changer la partie visée.";
	}
}
