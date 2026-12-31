package fr.ateliers1896.meubles;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import fr.ateliers1896.Ateliers1896;
import net.fabricmc.fabric.api.blockview.v2.RenderDataBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Les petits objets d'un bloc. Ne fait rien a chaque instant. */
public class CompositionEntite extends BlockEntity implements RenderDataBlockEntity {
	/** x, z : centre dans le bloc. y : hauteur au-dessus du support. tour : seiziemes de tour ; au-dela de 16, le dessin choisi. En blocs. */
	public record Objet(Meubles.Desc desc, float x, float y, float z, int tour) {
		/** Demi-largeur ou demi-profondeur, une fois tourne. */
		public float demi(boolean largeur) {
			double a = tour * Math.PI / 8, c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a));
			float w = Math.max(Math.abs(desc.boite[0] - 0.5f), Math.abs(desc.boite[3] - 0.5f)), d = Math.max(Math.abs(desc.boite[2] - 0.5f), Math.abs(desc.boite[5] - 0.5f));
			return (float) (largeur ? w * c + d * s : w * s + d * c);
		}

		/** Ce qu'il faut dessiner : un seul dessin s'il y en a plusieurs au choix. */
		public List<Meubles.Modele> modeles() {
			return desc.variantes < 2 ? List.of(desc.modeles) : List.of(desc.modeles[(tour >> 4) % desc.variantes]);
		}

		Objet tourne(int seiziemes) {
			return new Objet(desc, x, y, z, tour & ~15 | tour + seiziemes & 15);
		}

		Objet place(float a, float b, float c) {
			return new Objet(desc, a, b, c, tour);
		}

		/** Au-dessus de ce point, a peu pres. */
		boolean sous(double a, double b) {
			return Math.abs(a - x) < demi(true) * 0.8f && Math.abs(b - z) < demi(false) * 0.8f;
		}

		public float haut() {
			return y + desc.boite[4];
		}
	}

	private static final Map<String, Meubles.Desc> PETITS = new HashMap<>();
	private volatile List<Objet> objets = List.of();

	static {
		for (Meubles.Desc d : Meubles.TOUS.meubles) if (d.petit()) PETITS.put(d.id, d);
	}

	public CompositionEntite(BlockPos pos, BlockState etat) {
		super(Ateliers1896.COMPOSITION_ENTITE, pos, etat);
	}

	public static Meubles.Desc petit(String id) {
		return PETITS.get(id);
	}

	public List<Objet> objets() {
		return objets;
	}

	public void changer(List<Objet> l) {
		objets = List.copyOf(l);
		setChanged();
		if (level == null) return;
		int n = 0;
		for (Objet o : objets) n = Math.max(n, o.desc.lumiere);
		BlockState e = getBlockState();
		if (e.getValue(Composition.LUMIERE) != n) level.setBlock(worldPosition, e.setValue(Composition.LUMIERE, n), Block.UPDATE_ALL);
		level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
	}

	@Override
	public Object getRenderData() {
		return objets;
	}

	@Override
	protected void saveAdditional(ValueOutput sortie) {
		super.saveAdditional(sortie);
		sortie.putString("objets", ecrire(objets));
	}

	static String ecrire(List<Objet> l) {
		StringBuilder t = new StringBuilder();
		for (Objet o : l) t.append(o.desc.id).append(' ').append(o.x).append(' ').append(o.y).append(' ').append(o.z).append(' ').append(o.tour).append(';');
		return t.toString();
	}

	static List<Objet> lire(String texte) {
		List<Objet> l = new ArrayList<>();
		for (String t : texte.split(";")) {
			String[] m = t.split(" ");
			if (m.length != 5 || petit(m[0]) == null) continue;
			try {
				l.add(new Objet(petit(m[0]), Float.parseFloat(m[1]), Float.parseFloat(m[2]), Float.parseFloat(m[3]), Integer.parseInt(m[4]) & 127));
			} catch (NumberFormatException x) {
				Ateliers1896.JOURNAL.warn("Petit objet illisible : {}", t);
			}
		}
		return List.copyOf(l);
	}

	@Override
	protected void loadAdditional(ValueInput entree) {
		super.loadAdditional(entree);
		objets = lire(entree.getStringOr("objets", ""));
		if (level != null && level.isClientSide()) level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 0);
	}

	@Override
	public ClientboundBlockEntityDataPacket getUpdatePacket() {
		return ClientboundBlockEntityDataPacket.create(this);
	}

	@Override
	public CompoundTag getUpdateTag(HolderLookup.Provider registres) {
		return saveCustomOnly(registres);
	}
}
