package fr.ateliers1896.meubles;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** Un petit objet se pose la ou l'on vise, tourne vers le joueur ; accroupi, il reste droit. */
public class PetitObjet extends BlockItem {
	private final Meubles.Desc desc;

	public PetitObjet(Meuble bloc, Properties p) {
		super(bloc, p);
		desc = bloc.desc;
	}

	private static boolean porteur(BlockState e) {
		return e.getBlock() instanceof Composition || e.getBlock() instanceof Meuble m && m.desc.petit();
	}

	@Override
	public InteractionResult useOn(UseOnContext c) {
		Player joueur = c.getPlayer();
		if (joueur == null || c.getClickedFace() != Direction.UP && !porteur(c.getLevel().getBlockState(c.getClickedPos())) && !rangeable(c)) return super.useOn(c);
		if (c.getLevel().isClientSide()) return InteractionResult.SUCCESS;
		return fini(c, c.getClickedPos(), poser(c, desc, sens(joueur)));
	}

	/** Une etagere ouverte est visee. */
	private static boolean rangeable(UseOnContext c) {
		Player j = c.getPlayer();
		BlockState e = c.getLevel().getBlockState(c.getClickedPos());
		return e.getBlock() instanceof Meuble m && m.desc.garni == 1 && m.etagere(c.getLevel(), m.base(e, c.getClickedPos()), j.getEyePosition(), j.getLookAngle()) != null;
	}

	/** Pose un objet la ou l'on vise : etagere, autre objet, ou dessus d'un bloc. Renvoie null, ou la raison du refus. */
	static String poser(UseOnContext c, Meubles.Desc desc, int tour) {
		Level monde = c.getLevel();
		Player joueur = c.getPlayer();
		BlockPos vise = c.getClickedPos();
		Direction f = c.getClickedFace();
		if (!joueur.mayUseItemAt(vise, f, c.getItemInHand())) return "Impossible ici.";
		if (rangeable(c)) {
			Meuble m = (Meuble) monde.getBlockState(vise).getBlock();
			return m.ranger(monde, m.base(monde.getBlockState(vise), vise), desc, joueur.getEyePosition(), joueur.getLookAngle(), tour);
		}
		boolean dessus = porteur(monde.getBlockState(vise));
		if (!dessus && f != Direction.UP) return "Vise le dessus d'un bloc, d'un meuble ou une étagère.";
		BlockPos pos = dessus ? vise : new BlockPlaceContext(c).getClickedPos();
		if (!monde.isInWorldBounds(pos)) return "Impossible ici.";
		double x = c.getClickLocation().x - pos.getX(), z = c.getClickLocation().z - pos.getZ();
		if (dessus && f.getAxis().isHorizontal()) {
			// vise sur le cote d'un objet : on pose a cote de lui
			float r = new CompositionEntite.Objet(desc, 0, 0, 0, tour).demi(f.getAxis() == Direction.Axis.X);
			x += f.getStepX() * r;
			z += f.getStepZ() * r;
		}
		return Composition.ajouter(monde, pos, desc, x, z, tour);
	}

	/** Tourne vers le joueur. */
	static int sens(Player joueur) {
		return Math.round(joueur.getYRot() / (joueur.isShiftKeyDown() ? 90 : 22.5f)) * (joueur.isShiftKeyDown() ? 4 : 1) & 15;
	}

	private static InteractionResult fini(UseOnContext c, BlockPos pos, String non) {
		Player joueur = c.getPlayer();
		if (non != null) {
			joueur.displayClientMessage(Component.literal(non), true);
			return InteractionResult.FAIL;
		}
		if (!joueur.getAbilities().instabuild) c.getItemInHand().shrink(1);
		c.getLevel().playSound(null, pos, SoundType.WOOD.getPlaceSound(), SoundSource.BLOCKS, 0.7f, 1.1f);
		return InteractionResult.SUCCESS;
	}
}
