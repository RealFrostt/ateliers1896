package fr.ateliers1896.client;

import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.function.IntFunction;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.CommandEncoder;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.textures.GpuTexture;
import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.forme.Facette;
import fr.ateliers1896.forme.Toiles;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableQuadView;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Compose l'image d'une face au premier usage : dessin et ombres de la toile, sur les textures des blocs choisis.
 * Les images vont dans des places reservees de la planche du jeu (block/peint/reserve_N). Une face reste une seule face.
 */
final class Composeur {
	/** Image de T pixels, entouree d'une marge M qui repete son bord : sans elle, les images voisines deborderaient au loin. */
	private static final int T = 32, M = 8, C = T + 2 * M, COTE = 1024, N = COTE / C, RESERVES = 7, PLACES = N * N * RESERVES;

	private record Cle(int m, List<BlockState> matieres, int dx, int dy) {
	}

	private record Envoi(int place, int[] pixels, int tour) {
	}

	/** Texture d'un bloc : c x c carreaux de 32 pixels, et sa teinte moyenne. */
	private record Base(int c, int[][] carreaux, float[] moyenne, float[] teinte, boolean fil) {
		int lire(int x, int y) {
			x = Math.floorMod(x, c * T);
			y = Math.floorMod(y, c * T);
			return carreaux[y / T * c + x / T][y % T * T + x % T];
		}

	}

	private static final Map<Cle, Integer> CLES = new HashMap<>();
	private static final Map<BlockState, Base> BASES = new ConcurrentHashMap<>();
	private static final ConcurrentLinkedQueue<Envoi> ENVOIS = new ConcurrentLinkedQueue<>();
	private static TextureAtlasSprite temoin;
	/** Images deja faites, par contenu : deux carreaux identiques partagent une place. */
	private static final Map<Integer, List<Image>> FAITES = new HashMap<>();
	/** Attente entre deux menages, en millisecondes : si la vue demande vraiment trop d'images, on ne recommence pas sans arret. */
	private static final long REPOS = 120000;
	private static volatile boolean plein;
	private static boolean panne;
	private static int prises, tour;
	private static long menage;

	private record Image(int place, int[] pixels) {
	}

	private Composeur() {
	}

	private static TextureAtlasSprite reserve(int n) {
		return Minecraft.getInstance().getAtlasManager().get(new Material(TextureAtlas.LOCATION_BLOCKS, Ateliers1896.id("block/peint/reserve_" + n)));
	}

	/** Petits morceaux qui ne se prolongent pas d'un bloc a l'autre. */
	private static final String[] SEULES = {"corniche_de", "volute", "corbeille_", "balustre_", "tete_", "poteau", "godrons", "panneau_socle"};

	/** Longueur sur laquelle la matiere defile : celle du dessin d'un sol, 4 blocs ailleurs. Plus long, chaque dessin demanderait 4 a 16 fois plus d'images. */
	private static int pas(int periode) {
		return periode;
	}

	/** Place du bloc dans la grande texture de la matiere, dans le sens ou l'image court sur cette face. axe : 0 largeur, 1 hauteur de l'image. */
	private static int decalage(Facette f, BlockPos pos, int axe, int pas) {
		for (int i = 0; i < 4; i++) {
			int j = (i + 1) % 4;
			float d = f.uv()[2 * j + axe] - f.uv()[2 * i + axe], o = f.uv()[2 * j + 1 - axe] - f.uv()[2 * i + 1 - axe];
			if (Math.abs(d) < 1e-3 || Math.abs(o) > 1e-3) continue;
			float x = f.p()[3 * j] - f.p()[3 * i], y = f.p()[3 * j + 1] - f.p()[3 * i + 1], z = f.p()[3 * j + 2] - f.p()[3 * i + 2];
			float ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
			// une image en pente avance avec le sol, pas avec la hauteur
			int b = axe == 0 && Math.max(ax, az) > 1e-3 ? ax >= az ? 0 : 2 : ay >= ax && ay >= az ? 1 : ax >= az ? 0 : 2;
			int s = (b == 0 ? x : b == 1 ? y : z) * d > 0 ? 1 : -1;
			return Math.floorMod(s * (b == 0 ? pos.getX() : b == 1 ? pos.getY() : pos.getZ()), pas);
		}
		return 0;
	}

	static void emettre(QuadEmitter q, Facette f, IntFunction<BlockState> matieres, BlockPos pos) {
		int m = f.m();
		Toiles.Toile t = Toiles.toile(m);
		BlockState[] b = {matieres.apply(0), matieres.apply(1), matieres.apply(2), matieres.apply(3)};
		// la texture d'un bloc file sur le monde, comme celle des blocs ordinaires
		boolean libre = t.couleur() || t.palette() >= 0 || t.moyenne(), fut = t.nom().startsWith("fut_");
		if (!libre && !fut) for (String x : SEULES) libre |= t.nom().startsWith(x);
		int[] per = Toiles.periode(t.nom());
		int dx = libre || fut ? 0 : decalage(f, pos, 0, pas(per == null ? 4 : per[0])), dy = libre ? 0 : decalage(f, pos, 1, pas(per == null ? 4 : per[1]));
		boolean sombre = (m & Toiles.SOMBRE) != 0;
		int n = Math.clamp((int) (255 * (sombre ? 0.5f : 1) * Math.min(1, f.nuance())), 0, 255), teinte = 0xFF000000 | n * 0x10101;
		int place = place(new Cle(m & ~Toiles.SOMBRE, List.of(b), dx, dy));
		int s0 = Rendu.depart(f);
		if (place < 0) {
			// plus de place : la matiere principale, sans le dessin
			for (int i = 0; i < 4; i++) sommet(q, f, i, s0 + i & 3, f.uv()[2 * (s0 + i & 3)], f.uv()[2 * (s0 + i & 3) + 1], teinte);
			q.spriteBake(Rendu.texture(b[t.couleur() ? 3 : 0]), MutableQuadView.BAKE_NORMALIZED);
			q.emit();
			return;
		}
		int c = place % (N * N), x = c % N, y = c / N;
		float e = 0.02f;
		for (int i = 0; i < 4; i++) sommet(q, f, i, s0 + i & 3, (x * C + M + Math.clamp(f.uv()[2 * (s0 + i & 3)] * T, e, T - e)) / COTE, (y * C + M + Math.clamp(f.uv()[2 * (s0 + i & 3) + 1] * T, e, T - e)) / COTE, teinte);
		q.spriteBake(reserve(place / (N * N)), MutableQuadView.BAKE_NORMALIZED);
		if (f.bord() >= 0) q.cullFace(null);
		if (!t.nom().startsWith("sol_")) q.renderLayer(ChunkSectionLayer.CUTOUT);
		q.emit();
	}

	private static void sommet(QuadEmitter q, Facette f, int i, int s, float u, float v, int teinte) {
		q.pos(i, f.p()[3 * s], f.p()[3 * s + 1], f.p()[3 * s + 2]);
		q.uv(i, u, v);
		q.normal(i, f.nx(), f.ny(), f.nz());
		q.color(i, teinte);
	}

	private static int place(Cle cle) {
		int debut;
		synchronized (CLES) {
			TextureAtlasSprite s = reserve(0);
			if (s != temoin) {
				// la planche du jeu a ete refaite : tout est a recomposer
				temoin = s;
				vider();
				BASES.clear();
			}
			Integer deja = CLES.get(cle);
			if (deja != null) return deja;
			if (plein) return -1;
			debut = tour;
		}
		int[] p = composer(cle);
		int h = Arrays.hashCode(p);
		synchronized (CLES) {
			if (debut != tour) return -1;
			Integer deja = CLES.get(cle);
			if (deja != null) return deja;
			List<Image> l = FAITES.computeIfAbsent(h, k -> new ArrayList<>(1));
			for (Image i : l) if (Arrays.equals(i.pixels, p)) {
				CLES.put(cle, i.place);
				return i.place;
			}
			if (prises >= PLACES) {
				plein = true;
				return -1;
			}
			l.add(new Image(prises, p));
			CLES.put(cle, prises);
			ENVOIS.add(new Envoi(prises, p, tour));
			return prises++;
		}
	}

	private static void vider() {
		CLES.clear();
		FAITES.clear();
		ENVOIS.clear();
		prises = 0;
		tour++;
		plein = false;
	}

	/** Reserve pleine : on oublie tout et le monde visible est redessine. Les images qui ne servent plus rendent leur place. */
	private static void menage() {
		long t = System.currentTimeMillis();
		if (!plein || t - menage < REPOS) return;
		menage = t;
		synchronized (CLES) {
			Ateliers1896.JOURNAL.info("Toiles : les {} places sont prises, menage", prises);
			vider();
		}
		if (Minecraft.getInstance().level != null) Minecraft.getInstance().levelRenderer.allChanged();
	}

	private static int canal(float x) {
		return Math.clamp((int) (x + 0.5f), 0, 255);
	}

	private static int clarte(int o) {
		return 3 * (o >> 16 & 255) + 6 * (o >> 8 & 255) + (o & 255);
	}

	/** Le ton du milieu de trois. */
	private static int milieu(int a, int b, int c) {
		int x = clarte(a), y = clarte(b), z = clarte(c);
		return x >= y == x <= z ? a : y >= x == y <= z ? b : c;
	}

	private static int[] composer(Cle cle) {
		Toiles.Toile t = Toiles.toile(cle.m);
		int[] p = Toiles.pixels(cle.m), r = new int[T * T];
		int c = Toiles.carreau(cle.m), x0 = c % t.colonnes() * T, y0 = c / t.colonnes() * T, l = t.colonnes() * T;
		Base[] b = new Base[4];
		boolean moulure = t.nom().startsWith("corniche_") || t.nom().equals("rampant_plinthe") || t.nom().equals("rampant_cimaise");
		for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) {
			int v = p[(y0 + y) * l + x0 + x], a = v >>> 24;
			if (a == 0) continue;
			if (t.palette() >= 0) {
				int[] q = Toiles.PALETTES.get(t.palette());
				int o = q[Math.min(v >> 8 & 255, q.length - 1)];
				float k = (v >> 16 & 255) / 100f;
				r[y * T + x] = 0xFF000000 | canal((o >> 16 & 255) * k) << 16 | canal((o >> 8 & 255) * k) << 8 | canal((o & 255) * k);
				continue;
			}
			if (t.couleur() && a == 255) {
				r[y * T + x] = v;
				continue;
			}
			int g = t.couleur() ? 3 : v >> 8 & 3;
			if (b[g] == null) b[g] = base(cle.matieres.get(g));
			float k = (v >> 16 & 255) / 100f;
			float[] w = b[g].moyenne;
			if (!t.moyenne() && !t.couleur()) {
				boolean couche = (v >> 8 & 16) != 0 && b[g].fil;
				int px = cle.dx * T + x, py = cle.dy * T + y, n = b[g].c * T;
				if (couche) {
					int z = px;
					px = py;
					py = z;
				}
				px %= n;
				py %= n;
				int o = b[g].lire(px, py);
				// une moulure est d'une seule piece : les joints des planches n'y passent pas
				if (moulure) o = milieu(o, b[g].lire(couche ? px : px + 3, couche ? py + 3 : py), b[g].lire(couche ? px : px - 3, couche ? py - 3 : py));
				w = new float[] {(o >> 16 & 255) * b[g].teinte[0], (o >> 8 & 255) * b[g].teinte[1], (o & 255) * b[g].teinte[2]};
			}
			r[y * T + x] = 0xFF000000 | canal(w[0] * k) << 16 | canal(w[1] * k) << 8 | canal(w[2] * k);
		}
		return r;
	}

	private static Base base(BlockState e) {
		return BASES.computeIfAbsent(e, k -> {
			Identifier nom = Rendu.texture(k).contents().name();
			String court = nom.getPath().substring(nom.getPath().lastIndexOf('/') + 1);
			int[][] l = grande(nom, court);
			int c = (int) Math.round(Math.sqrt(l.length));
			int teinte = Ateliers1896.TEINTES.getOrDefault(k.getBlock(), -1);
			float[] q = {(teinte >> 16 & 255) / 255f, (teinte >> 8 & 255) / 255f, (teinte & 255) / 255f}, m = new float[3];
			for (int[] i : l) for (int o : i) for (int z = 0; z < 3; z++) m[z] += (o >> 16 - 8 * z & 255) * q[z] / (l.length * T * T);
			return new Base(c, l, m, q, court.contains("bois") || court.contains("menuiserie") || court.contains("parquet") || court.contains("planks"));
		});
	}

	/** Carreaux de la grande image d'une matiere du mod, ou la seule texture du bloc. */
	private static int[][] grande(Identifier nom, String court) {
		Optional<Resource> g = lire(Identifier.fromNamespaceAndPath(nom.getNamespace(), "textures/block/grand/" + court + ".png"));
		Identifier petite = Identifier.fromNamespaceAndPath(nom.getNamespace(), "textures/" + nom.getPath() + ".png");
		if (g.isEmpty() || !nom.getNamespace().equals(Ateliers1896.ID)) return new int[][] {image(petite)};
		try (InputStream a = g.get().open(); NativeImage i = NativeImage.read(a); InputStream b = lire(petite).orElseThrow().open(); NativeImage p = NativeImage.read(b)) {
			int l = p.getWidth(), c = i.getWidth() / l;
			int[][] r = new int[c * c][T * T];
			for (int k = 0; k < c * c; k++) for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) r[k][y * T + x] = i.getPixel(k % c * l + x * l / T, k / c * l + y * l / T);
			return r;
		} catch (IOException e) {
			Ateliers1896.JOURNAL.warn("Texture illisible : {}", nom, e);
			return new int[][] {image(petite)};
		}
	}

	private static Optional<Resource> lire(Identifier chemin) {
		return Minecraft.getInstance().getResourceManager().getResource(chemin);
	}

	/** Une image ramenee a 32 x 32 ; une texture animee ne donne que son premier carre. */
	private static int[] image(Identifier chemin) {
		int[] r = new int[T * T];
		Optional<Resource> s = lire(chemin);
		if (s.isEmpty()) {
			Ateliers1896.JOURNAL.warn("Texture introuvable : {}", chemin);
			java.util.Arrays.fill(r, 0xFF808080);
			return r;
		}
		try (InputStream flux = s.get().open(); NativeImage i = NativeImage.read(flux)) {
			int l = i.getWidth();
			for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) r[y * T + x] = i.getPixel(x * l / T, Math.min(i.getHeight() - 1, y * l / T));
		} catch (IOException e) {
			Ateliers1896.JOURNAL.warn("Texture illisible : {}", chemin, e);
		}
		return r;
	}

	private static int[] marge(int[] p) {
		int[] r = new int[C * C];
		for (int y = 0; y < C; y++) for (int x = 0; x < C; x++) r[y * C + x] = p[Math.clamp(y - M, 0, T - 1) * T + Math.clamp(x - M, 0, T - 1)];
		return r;
	}

	/** Moitie de taille ; les pixels vides ne comptent pas dans la couleur. */
	private static int[] reduire(int[] p, int l) {
		int[] r = new int[l * l / 4];
		for (int y = 0; y < l / 2; y++) for (int x = 0; x < l / 2; x++) {
			int a = 0, n = 0, v = 0, b = 0;
			for (int k = 0; k < 4; k++) {
				int o = p[(2 * y + k / 2) * l + 2 * x + k % 2];
				if (o >>> 24 == 0) continue;
				a++;
				n += o >> 16 & 255;
				v += o >> 8 & 255;
				b += o & 255;
			}
			if (a > 1) r[y * l / 2 + x] = 0xFF000000 | n / a << 16 | v / a << 8 | b / a;
		}
		return r;
	}

	private static int prechauffe = -1;
	/** Vrai pendant la preparation : tout part ensuite d'un coup. */
	private static volatile boolean prepare;

	/** A l'entree dans le monde, toutes les images des sols du mod sont preparees a part : poser ou casser un sol n'en demande plus aucune. */
	private static void preparer() {
		if (Minecraft.getInstance().level == null) return;
		synchronized (CLES) {
			if (prechauffe == tour && temoin == reserve(0)) return;
			if (temoin != reserve(0)) {
				temoin = reserve(0);
				vider();
				BASES.clear();
			}
			prechauffe = tour;
			prepare = true;
		}
		Thread t = new Thread(() -> {
			long debut = System.nanoTime();
			int n = 0;
			try {
				for (fr.ateliers1896.pieces.PieceObjet o : fr.ateliers1896.pieces.PieceObjet.TOUS) {
					if (!fr.ateliers1896.forme.Lot2.sousTapis(o.piece)) continue;
					List<BlockState> m = List.of(o.matieres());
					for (int[] c : Toiles.sols(o.piece)) {
						place(new Cle(c[0], m, c[1], c[2]));
						n++;
					}
				}
			} catch (RuntimeException e) {
				Ateliers1896.JOURNAL.warn("Sols : preparation interrompue", e);
			}
			prepare = false;
			Ateliers1896.JOURNAL.info("Sols : {} images preparees en {} ms, {} places prises sur {}", n, (System.nanoTime() - debut) / 1_000_000, prises, PLACES);
		}, "Ateliers 1896 : sols");
		t.setDaemon(true);
		t.start();
	}

	/** Un rectangle d'images voisines dans la meme reserve : une seule ecriture par niveau, au lieu d'une par image. */
	private static void ecrire(CommandEncoder c, GpuTexture planche, List<Envoi> lot, int de, int large, int haut) {
		int l = planche.getWidth(0), h = planche.getHeight(0), q = lot.get(de).place % (N * N);
		TextureAtlasSprite s = reserve(lot.get(de).place / (N * N));
		int x = Math.round(s.getU0() * l) + q % N * C, y = Math.round(s.getV0() * h) + q / N * C;
		int[][] p = new int[large * haut][];
		for (int i = 0; i < p.length; i++) p[i] = marge(lot.get(de + i).pixels);
		for (int k = 0; k < planche.getMipLevels() && C % (1 << k) == 0; k++) {
			int d = C >> k;
			try (NativeImage i = new NativeImage(d * large, d * haut, false)) {
				for (int n = 0; n < p.length; n++) {
					if (k > 0) p[n] = reduire(p[n], d * 2);
					for (int b = 0; b < d; b++) for (int a = 0; a < d; a++) i.setPixel(n % large * d + a, n / large * d + b, p[n][b * d + a]);
				}
				c.writeToTexture(planche, i, k, 0, x >> k, y >> k, d * large, d * haut, 0, 0);
			}
		}
	}

	/** Sur le fil de rendu : copie dans la planche les images composees depuis la derniere fois. */
	static void envoyer() {
		menage();
		preparer();
		if (ENVOIS.isEmpty() || panne || prepare) return;
		long debut = System.nanoTime();
		try {
			GpuTexture planche = Minecraft.getInstance().getTextureManager().getTexture(TextureAtlas.LOCATION_BLOCKS).getTexture();
			CommandEncoder c = RenderSystem.getDevice().createCommandEncoder();
			List<Envoi> lot = new ArrayList<>();
			for (Envoi e = ENVOIS.poll(); e != null; e = ENVOIS.poll()) if (e.tour == tour) lot.add(e);
			lot.sort(java.util.Comparator.comparingInt(Envoi::place));
			int ecritures = 0;
			for (int i = 0; i < lot.size();) {
				int p = lot.get(i).place, suite = 1;
				while (i + suite < lot.size() && lot.get(i + suite).place == p + suite && (p + suite) / (N * N) == p / (N * N)) suite++;
				int colonne = p % (N * N) % N, large = Math.min(suite, N - colonne), haut = colonne == 0 && suite >= N ? suite / N : 1;
				ecrire(c, planche, lot, i, large, haut);
				i += large * haut;
				ecritures++;
			}
			long t = (System.nanoTime() - debut) / 1_000_000;
			if (t > 12) Ateliers1896.JOURNAL.info("Toiles : envoi lent, {} images en {} ecritures, {} ms", lot.size(), ecritures, t);
		} catch (RuntimeException e) {
			panne = true;
			Ateliers1896.JOURNAL.error("Les toiles ne peuvent pas etre envoyees a la carte graphique", e);
		}
	}
}
