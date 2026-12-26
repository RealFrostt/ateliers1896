package fr.ateliers1896.client;

import java.util.ArrayList;
import java.util.List;

import fr.ateliers1896.Ateliers1896;
import fr.ateliers1896.compas.Choix;
import fr.ateliers1896.compas.Compas;
import fr.ateliers1896.compas.Dessin.Forme;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.Component;

/** Toutes les formes du compas en images. Un clic choisit et ferme. */
public class MenuCompas extends Screen {
	private record Rang(String titre, int colonne, Forme... formes) {
	}

	private record Case(Forme forme, int x, int y) {
	}

	private record Titre(String texte, int x, int y) {
	}

	private static final Rang[][] RANGS = {
			{new Rang("Arcs", 0, Forme.CINTRE, Forme.BRISE, Forme.SURBAISSE, Forme.FESTONS), new Rang("Voûtes", 4, Forme.CAISSONS, Forme.ARETES, Forme.EVENTAIL, Forme.COUPOLE)},
			{new Rang("Plafonds et charpentes", 0, Forme.PLATS, Forme.OCTOGONES, Forme.PENDENTIFS, Forme.CHARPENTE), new Rang("Murs", 4, Forme.PANNEAUX, Forme.ARCATURE, Forme.BOISERIE)},
			{new Rang("Verrières et portes", 0, Forme.VERRIERE_PORTE, Forme.VERRIERE, Forme.LANCETTES, Forme.CLOISON, Forme.PORTAIL)},
			{new Rang("Escaliers", 0, Forme.RAMPE, Forme.RAMPE_PLEINE, Forme.RAMPE_LAMBRIS), new Rang("Lumières", 4, Forme.LANTERNE, Forme.LUSTRE_ROUE, Forme.LUSTRE_BRAS, Forme.APPLIQUE)}};
	private static final int LARGE = 50, HAUT = 38, PAS_X = 53, PAS_Y = 50;
	private static Forme forme = Forme.CINTRE;
	private static int hauteur;
	private final List<Case> cases = new ArrayList<>();
	private final List<Titre> titres = new ArrayList<>();

	public MenuCompas() {
		super(Component.literal("Compas"));
	}

	private static void envoyer() {
		ClientPlayNetworking.send(new Choix(forme.id, hauteur));
	}

	@Override
	protected void init() {
		cases.clear();
		titres.clear();
		int x0 = width / 2 - PAS_X * 4, y0 = Math.max(2, height / 2 - 114);
		for (int r = 0; r < RANGS.length; r++) for (Rang rang : RANGS[r]) {
			int x = x0 + rang.colonne * PAS_X, y = y0 + r * PAS_Y;
			titres.add(new Titre(rang.titre, x + 2, y));
			for (Forme f : rang.formes) {
				Case c = new Case(f, x, y + 10);
				cases.add(c);
				addRenderableWidget(Button.builder(Component.empty(), b -> {
					forme = f;
					envoyer();
					onClose();
				}).pos(c.x, c.y).size(LARGE, HAUT).tooltip(Tooltip.create(Component.literal(f.nom + "\nClic droit sur " + f.famille.cible))).build());
				x += PAS_X;
			}
		}
		addRenderableWidget(Button.builder(texteHauteur(), b -> {
			hauteur = (hauteur + 1) % Compas.HAUTEURS.length;
			b.setMessage(texteHauteur());
			envoyer();
		}).pos(x0, y0 + 4 * PAS_Y + 4).size(PAS_X * 4 - 3, 20).tooltip(Tooltip.create(Component.literal("Hauteur des voûtes et des charpentes. Pour les lustres : longueur de la chaîne."))).build());
	}

	private static Component texteHauteur() {
		return Component.literal("Hauteur : " + Compas.NOMS_HAUTEURS[hauteur]);
	}

	@Override
	public void render(GuiGraphics dessin, int souris, int sourisY, float delta) {
		super.render(dessin, souris, sourisY, delta);
		for (Titre t : titres) dessin.drawString(font, t.texte, t.x, t.y, 0xFFE8D9B0);
		for (Case c : cases) {
			boolean survol = souris >= c.x && souris < c.x + LARGE && sourisY >= c.y && sourisY < c.y + HAUT;
			dessin.fill(c.x, c.y, c.x + LARGE, c.y + HAUT, c.forme == forme ? 0xFFE0B040 : survol ? 0xFFFFFFFF : 0xFF3A2A1C);
			dessin.blit(RenderPipelines.GUI_TEXTURED, Ateliers1896.id("textures/gui/compas/" + c.forme.id + ".png"), c.x + 1, c.y + 1, 0, 0, LARGE - 2, HAUT - 2, LARGE - 2, HAUT - 2);
		}
	}

	@Override
	public boolean isPauseScreen() {
		return false;
	}
}
