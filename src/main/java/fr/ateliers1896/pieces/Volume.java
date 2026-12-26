package fr.ateliers1896.pieces;

import java.util.List;

import fr.ateliers1896.forme.Facette;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Collision au quart de bloc, deduite des faces dessinees. */
public final class Volume {
	private Volume() {
	}

	public static VoxelShape autour(List<Facette> faces) {
		boolean[] g = new boolean[64];
		for (Facette f : faces) {
			float[] p = f.p();
			double l = Math.max(Math.hypot(Math.hypot(p[3] - p[0], p[4] - p[1]), p[5] - p[2]), Math.hypot(Math.hypot(p[9] - p[0], p[10] - p[1]), p[11] - p[2]));
			int n = (int) Math.min(16, Math.ceil(l * 10) + 1);
			for (int a = 0; a <= n; a++) for (int b = 0; b <= n; b++) {
				double u = (double) a / n, v = (double) b / n;
				int[] c = new int[3];
				boolean dedans = true;
				for (int k = 0; k < 3; k++) {
					double x = (p[k] * (1 - u) + p[3 + k] * u) * (1 - v) + (p[9 + k] * (1 - u) + p[6 + k] * u) * v - (k == 0 ? f.nx() : k == 1 ? f.ny() : f.nz()) * 0.03;
					c[k] = (int) Math.floor(x * 4);
					dedans &= c[k] >= 0 && c[k] < 4;
				}
				if (dedans) g[c[0] + 4 * (c[1] + 4 * c[2])] = true;
			}
		}
		VoxelShape s = Shapes.empty();
		for (int y = 0; y < 4; y++) for (int z = 0; z < 4; z++) for (int x = 0; x < 4; x++) {
			if (!g[x + 4 * (y + 4 * z)]) continue;
			int x1 = x, y1 = y + 1;
			while (x1 < 4 && g[x1 + 4 * (y + 4 * z)]) x1++;
			monter: while (y1 < 4) {
				for (int q = x; q < x1; q++) if (!g[q + 4 * (y1 + 4 * z)]) break monter;
				y1++;
			}
			for (int b = y; b < y1; b++) for (int q = x; q < x1; q++) g[q + 4 * (b + 4 * z)] = false;
			s = Shapes.or(s, Shapes.box(x / 4.0, y / 4.0, z / 4.0, x1 / 4.0, y1 / 4.0, z / 4.0 + 0.25));
		}
		return s;
	}
}
