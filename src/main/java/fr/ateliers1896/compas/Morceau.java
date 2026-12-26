package fr.ateliers1896.compas;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.pieces.Volume;

import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Un bloc de la voute : sa case dans le dessin et ses matieres. Immuable, donc lisible par les fils de rendu. */
public final class Morceau {
	/** Faces dans l'ordre de Direction : bas, haut, nord, sud, ouest, est. */
	public record Face(int cote, float x0, float y0, float z0, float x1, float y1, float z1, int matiere, boolean auBord) {
	}

	public final Dessin dessin;
	public final int i, k, j;
	private final BlockState[] matieres;
	private final List<?>[] maillages = new List<?>[8];
	private final List<?>[] courbes = new List<?>[8];
	private final VoxelShape[] volumes = new VoxelShape[8];

	/** matieres : champ, nervure, accent, filet, verre. */
	public Morceau(Dessin dessin, int i, int k, int j, BlockState[] matieres) {
		this.dessin = dessin;
		this.i = i;
		this.k = k;
		this.j = j;
		this.matieres = matieres;
	}

	public BlockState matiere(int n) {
		return n < matieres.length ? matieres[n] : n == Dessin.PLOMB ? Blocks.BLACK_CONCRETE.defaultBlockState() : Blocks.WHITE_CONCRETE.defaultBlockState();
	}

	/** Dessin au pixel (x, z) du bloc tel qu'il est pose ; -1 hors de l'emprise. x et z peuvent deborder d'un pixel. */
	private int lire(int x, int z, int tour, boolean miroir) {
		int a = x, b = z;
		for (int t = 0; t < tour; t++) {
			int c = a;
			a = b;
			b = 15 - c;
		}
		if (miroir) a = 15 - a;
		a += i * 16;
		b += k * 16;
		return a < 0 || b < 0 || a >= dessin.lx * 16 || b >= dessin.lz * 16 ? -1 : dessin.lire(a, b);
	}

	/** Matiere du pixel (x, y, z) d'une forme ajouree, -1 pour le vide. */
	private int point(int x, int y, int z, int tour, boolean miroir) {
		int a = x, b = z;
		for (int t = 0; t < tour; t++) {
			int c = a;
			a = b;
			b = 15 - c;
		}
		if (miroir) a = 15 - a;
		a += i * 16;
		b += k * 16;
		int h = y + j * 16;
		return a < 0 || b < 0 || h < 0 || a >= dessin.lx * 16 || b >= dessin.lz * 16 || h >= dessin.rangs * 16 ? -1 : dessin.lire(a, h, b);
	}

	/** Contient une flamme : le bloc eclaire. */
	public boolean eclaire() {
		if (dessin.forme.famille != Dessin.Famille.LUMIERE && dessin.forme != Dessin.Forme.APPLIQUE) return false;
		for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) if (point(x, y, z, 0, false) == Dessin.FLAMME) return true;
		return false;
	}

	/** Rien de solide dans cette case : inutile de la poser. */
	public boolean vide() {
		if (dessin.courbe()) return dessin.faces(i, j, k).isEmpty();
		if (dessin.forme.volume) {
			// un point sur trois suffit : meme un plan d'un pixel est rencontre
			for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = (y + z) % 3; x < 16; x += 3) if (point(x, y, z, 0, false) >= 0) return false;
			return true;
		}
		for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) if ((lire(x, z, 0, false) >> 2) < (j + 1) * 16) return false;
		return true;
	}

	/** Faces du bloc tel qu'il est pose ; vide pour les anciennes formes au pixel. */
	@SuppressWarnings("unchecked")
	public List<Facette> facettes(int tour, boolean miroir) {
		int n = tour + (miroir ? 4 : 0);
		if (!dessin.courbe()) return List.of();
		if (courbes[n] == null) courbes[n] = Facette.poser(dessin.faces(i, j, k), tour, miroir);
		return (List<Facette>) courbes[n];
	}

	/** Le meme morceau avec une matiere changee. */
	public Morceau peindre(int n, BlockState matiere) {
		if (n >= matieres.length) return this;
		BlockState[] m = matieres.clone();
		m[n] = matiere;
		return new Morceau(dessin, i, k, j, m);
	}

	@SuppressWarnings("unchecked")
	public List<Face> maillage(int tour, boolean miroir) {
		int n = tour + (miroir ? 4 : 0);
		if (maillages[n] == null) maillages[n] = dessin.forme.volume ? sculpter(tour, miroir) : mailler(tour, miroir);
		return (List<Face>) maillages[n];
	}

	private List<Face> sculpter(int tour, boolean miroir) {
		int[][][] g = new int[18][18][18];
		for (int y = -1; y < 17; y++) for (int z = -1; z < 17; z++) for (int x = -1; x < 17; x++) {
			int bords = (y < 0 || y > 15 ? 1 : 0) + (z < 0 || z > 15 ? 1 : 0) + (x < 0 || x > 15 ? 1 : 0);
			g[y + 1][z + 1][x + 1] = bords > 1 ? -1 : point(x, y, z, tour, miroir);
		}
		int[][] pas = {{0, -1, 0}, {0, 1, 0}, {0, 0, -1}, {0, 0, 1}, {-1, 0, 0}, {1, 0, 0}};
		List<Face> faces = new ArrayList<>();
		for (int c = 0; c < 6; c++) for (int t = 0; t < 16; t++) {
			int[][] plan = new int[16][16];
			for (int v = 0; v < 16; v++) for (int u = 0; u < 16; u++) {
				int x = c > 3 ? t : u, y = c < 2 ? t : v, z = c < 2 ? v : c < 4 ? t : u;
				int m = g[y + 1][z + 1][x + 1], n = g[y + 1 + pas[c][1]][z + 1 + pas[c][2]][x + 1 + pas[c][0]];
				plan[v][u] = m >= 0 && (n < 0 || n == Dessin.VERRE && m != Dessin.VERRE) ? m + 1 : 0;
			}
			int cote = c, d = t + c % 2;
			boolean bord = d == 0 || d == 16;
			rectangles(plan, (u0, v0, u1, v1, m) -> faces.add(cote < 2 ? new Face(cote, u0, d, v0, u1, d, v1, m - 1, bord) : cote < 4 ? new Face(cote, u0, v0, d, u1, v1, d, m - 1, bord) : new Face(cote, d, v0, u0, d, v1, u1, m - 1, bord)));
		}
		return List.copyOf(faces);
	}

	private List<Face> mailler(int tour, boolean miroir) {
		int[][] g = new int[18][18];
		for (int z = -1; z < 17; z++) for (int x = -1; x < 17; x++) if ((x >= 0 && x < 16) || (z >= 0 && z < 16)) g[z + 1][x + 1] = lire(x, z, tour, miroir);
		List<Face> faces = new ArrayList<>();
		int bas = j * 16;
		// dessous, puis dessus au dernier rang
		int[][] dessous = new int[16][16], dessus = new int[16][16];
		for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) {
			int v = g[z + 1][x + 1], h = v >> 2;
			dessous[z][x] = h >= bas && h < bas + 16 ? (h - bas) * 4 + (v & 3) + 1 : 0;
			dessus[z][x] = j == dessin.rangs - 1 && h < bas + 16 ? 1 : 0;
		}
		rectangles(dessous, (x0, z0, x1, z1, v) -> {
			int y = (v - 1) >> 2;
			faces.add(new Face(0, x0, y, z0, x1, y, z1, (v - 1) & 3, y == 0));
		});
		rectangles(dessus, (x0, z0, x1, z1, v) -> faces.add(new Face(1, x0, 16, z0, x1, 16, z1, 0, true)));
		// marches entre deux colonnes, et tranches au bord de la voute
		int[][] pas = {{0, -1}, {0, 1}, {-1, 0}, {1, 0}};
		for (int c = 0; c < 4; c++) for (int ligne = 0; ligne < 16; ligne++) {
			boolean surX = c < 2;
			for (int bande = 0; bande < 2; bande++) {
				int debut = 0;
				long avant = 0;
				for (int s = 0; s <= 16; s++) {
					long cle = 0;
					if (s < 16) {
						int x = surX ? s : ligne, z = surX ? ligne : s;
						int v = g[z + 1][x + 1], w = g[z + 1 + pas[c][1]][x + 1 + pas[c][0]], h = v >> 2;
						int y0 = h, y1 = w < 0 ? dessin.rangs * 16 : w >> 2, m = v & 3;
						if (w < 0) {
							// tranche visible : un bandeau de nervure suit la courbe
							int limite = Math.min(y1, h + 3);
							if (bande == 0) {
								y1 = limite;
								m = Dessin.NERVURE;
							} else {
								y0 = limite;
								m = Dessin.CHAMP;
							}
						} else if (bande == 1) y1 = y0;
						y0 = Math.max(y0 - bas, 0);
						y1 = Math.min(y1 - bas, 16);
						if (y1 > y0) cle = 1L << 40 | (w < 0 ? 1L << 30 : 0) | (long) y0 << 16 | y1 << 8 | m;
					}
					if (cle == avant) continue;
					if (avant != 0) tranche(faces, c, ligne, debut, s, (int) (avant >> 16 & 255), (int) (avant >> 8 & 255), (int) (avant & 3));
					avant = cle;
					debut = s;
				}
			}
		}
		return List.copyOf(faces);
	}

	private static void tranche(List<Face> faces, int c, int ligne, int s0, int s1, int y0, int y1, int m) {
		int d = c % 2 == 0 ? ligne : ligne + 1;
		boolean bord = d == 0 || d == 16;
		if (c < 2) faces.add(new Face(2 + c, s0, y0, d, s1, y1, d, m, bord));
		else faces.add(new Face(2 + c, d, y0, s0, d, y1, s1, m, bord));
	}

	private interface Recu {
		void rectangle(int x0, int z0, int x1, int z1, int v);
	}

	private static void rectangles(int[][] g, Recu r) {
		for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) {
			int v = g[z][x];
			if (v == 0) continue;
			int x1 = x, z1 = z + 1;
			while (x1 < 16 && g[z][x1] == v) x1++;
			suite: while (z1 < 16) {
				for (int q = x; q < x1; q++) if (g[z1][q] != v) break suite;
				z1++;
			}
			for (int b = z; b < z1; b++) for (int a = x; a < x1; a++) g[b][a] = 0;
			r.rectangle(x, z, x1, z1, v);
		}
	}

	/** Collision au quart de bloc : assez juste, et legere. */
	public VoxelShape volume(int tour, boolean miroir) {
		int n = tour + (miroir ? 4 : 0);
		if (volumes[n] != null) return volumes[n];
		if (dessin.courbe()) return volumes[n] = Volume.autour(facettes(tour, miroir));
		if (dessin.forme.volume) {
			VoxelShape[] tout = {Shapes.empty()};
			for (int y = 0; y < 4; y++) {
				int[][] plan = new int[16][16];
				for (int a = 0; a < 64; a++) for (int b = 0; b < 16; b++) if (point(b, y * 4 + a / 16, a % 16, tour, miroir) >= 0) {
					int z0 = a % 16 / 4 * 4, x0 = b / 4 * 4;
					for (int q = 0; q < 16; q++) plan[z0 + q / 4][x0 + q % 4] = 1;
				}
				double bas = y / 4.0;
				rectangles(plan, (x0, z0, x1, z1, v) -> tout[0] = Shapes.or(tout[0], Shapes.box(x0 / 16.0, bas, z0 / 16.0, x1 / 16.0, bas + 0.25, z1 / 16.0)));
			}
			return volumes[n] = tout[0];
		}
		int[][] g = new int[16][16];
		for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) {
			int h = (lire(x / 4 * 4 + 2, z / 4 * 4 + 2, tour, miroir) >> 2) - j * 16;
			g[z][x] = h >= 16 ? 0 : Math.max(0, h) / 2 * 2 + 1;
		}
		VoxelShape[] forme = {Shapes.empty()};
		rectangles(g, (x0, z0, x1, z1, v) -> forme[0] = Shapes.or(forme[0], Shapes.box(x0 / 16.0, (v - 1) / 16.0, z0 / 16.0, x1 / 16.0, 1, z1 / 16.0)));
		return volumes[n] = forme[0];
	}
}
