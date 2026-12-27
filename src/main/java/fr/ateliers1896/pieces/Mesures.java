package fr.ateliers1896.pieces;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;

import fr.ateliers1896.compas.Voute;
import fr.ateliers1896.forme.Lot2;
import fr.ateliers1896.forme.Piece;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Un bloc pose ou retire par un outil (Axiom, WorldEdit, Effortless Building) ne previent pas toujours ses voisins.
 * Chaque piece qui apparait sans taille, ou qui disparait, est donc reprise a la fin du tour de jeu.
 */
public final class Mesures {
	private static final Map<ServerLevel, ConcurrentLinkedQueue<BlockPos>> ATTENTE = new ConcurrentHashMap<>();
	private static final int PAR_TOUR = 4096;

	private Mesures() {
	}

	static boolean concerne(Piece p) {
		return p == Piece.FENETRE_GOTHIQUE || p == Piece.ARCHE_CINTRE || Lot2.famille(p) != null && (Lot2.mesure(p) || Lot2.famille(p) == Lot2.Famille.TAPIS || Lot2.famille(p) == Lot2.Famille.ARCHE);
	}

	private static boolean arche(Piece p) {
		return p == Piece.ARCHE_CINTRE || Lot2.famille(p) == Lot2.Famille.ARCHE;
	}

	static void demander(ServerLevel monde, BlockPos pos) {
		ATTENTE.computeIfAbsent(monde, m -> new ConcurrentLinkedQueue<>()).add(pos.immutable());
	}

	public static void vider(ServerLevel monde) {
		ConcurrentLinkedQueue<BlockPos> file = ATTENTE.get(monde);
		if (file == null || file.isEmpty()) return;
		Set<BlockPos> vus = new HashSet<>();
		for (int n = 0; n < PAR_TOUR; n++) {
			BlockPos p = file.poll();
			if (p == null) break;
			if (!vus.add(p) || !monde.isLoaded(p)) continue;
			if (monde.getBlockEntity(p) instanceof PieceEntite e && e.getBlockState().getBlock() instanceof PieceBloc b) {
				if (!e.sansMesure()) continue;
				if (arche(b.piece)) arche(monde, p, b, e);
				else PieceBloc.rafraichir(monde, p);
			} else for (Direction d : Direction.values()) if (monde.isLoaded(p.relative(d)) && monde.getBlockState(p.relative(d)).getBlock() instanceof PieceBloc b && !arche(b.piece)) PieceBloc.rafraichir(monde, p.relative(d));
		}
	}

	public static void oublier() {
		ATTENTE.clear();
	}

	/** Un outil a rempli l'ouverture de blocs d'arche : on les remplace par une vraie arche. */
	private static void arche(ServerLevel monde, BlockPos pos, PieceBloc b, PieceEntite e) {
		BlockState[] m = e.matieres();
		int tour = e.getBlockState().getValue(Voute.TOUR);
		Set<BlockPos> vus = new HashSet<>(Set.of(pos));
		ArrayDeque<BlockPos> file = new ArrayDeque<>(vus);
		while (!file.isEmpty() && vus.size() < 1024) for (Direction d : Direction.values()) {
			BlockPos q = file.peek().relative(d);
			if (monde.getBlockState(q).getBlock() == b && monde.getBlockEntity(q) instanceof PieceEntite w && w.sansMesure() && vus.add(q)) file.add(q);
			if (d == Direction.EAST) file.poll();
		}
		for (BlockPos q : vus) monde.setBlock(q, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
		PieceObjet.poser(monde, pos, Direction.UP, tour % 2 == 0 ? Direction.NORTH : Direction.EAST, b.piece, m);
	}
}
