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
		Level monde = c.getLevel();
		Player joueur = c.getPlayer();
		BlockPos vise = c.getClickedPos();
		Direction f = c.getClickedFace();
		boolean dessus = porteur(monde.getBlockState(vise));
		// une etagere ouverte : l'objet s'y range
		if (joueur != null && monde.getBlockState(vise).getBlock() instanceof Meuble m && m.desc.garni == 1 && joueur.mayUseItemAt(vise, f, c.getItemInHand())) {
			BlockPos b = m.base(monde.getBlockState(vise), vise);
			if (m.etagere(monde, b, joueur.getEyePosition(), joueur.getLookAngle()) != null) {
				if (monde.isClientSide()) return InteractionResult.SUCCESS;
				return fini(c, vise, m.ranger(monde, b, desc, joueur.getEyePosition(), joueur.getLookAngle(), sens(joueur)));
			}
		}
		if (joueur == null || !dessus && f != Direction.UP) return super.useOn(c);
		BlockPos pos = dessus ? vise : new BlockPlaceContext(c).getClickedPos();
		if (!joueur.mayUseItemAt(pos, f, c.getItemInHand()) || !monde.isInWorldBounds(pos)) return InteractionResult.FAIL;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		double x = c.getClickLocation().x - pos.getX(), z = c.getClickLocation().z - pos.getZ();
		int tour = sens(joueur);
		if (dessus && f.getAxis().isHorizontal()) {
			// vise sur le cote d'un objet : on pose a cote de lui
			float r = new CompositionEntite.Objet(desc, 0, 0, 0, tour).demi(f.getAxis() == Direction.Axis.X);
			x += f.getStepX() * r;
			z += f.getStepZ() * r;
		}
		return fini(c, pos, Composition.ajouter(monde, pos, desc, x, z, tour));
	}

	/** Tourne vers le joueur. */
	private static int sens(Player joueur) {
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
