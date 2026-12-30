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
		if (joueur == null || !dessus && f != Direction.UP) return super.useOn(c);
		BlockPos pos = dessus ? vise : new BlockPlaceContext(c).getClickedPos();
		if (!joueur.mayUseItemAt(pos, f, c.getItemInHand()) || !monde.isInWorldBounds(pos)) return InteractionResult.FAIL;
		if (monde.isClientSide()) return InteractionResult.SUCCESS;
		double x = c.getClickLocation().x - pos.getX(), z = c.getClickLocation().z - pos.getZ();
		int tour = Math.round((joueur.getYRot() + 180) / (joueur.isShiftKeyDown() ? 90 : 22.5f)) * (joueur.isShiftKeyDown() ? 4 : 1) & 15;
		if (dessus && f.getAxis().isHorizontal()) {
			// vise sur le cote d'un objet : on pose a cote de lui
			float r = new CompositionEntite.Objet(desc, 0, 0, 0, tour).demi(f.getAxis() == Direction.Axis.X);
			x += f.getStepX() * r;
			z += f.getStepZ() * r;
		}
		String non = Composition.ajouter(monde, pos, desc, x, z, tour);
		if (non != null) {
			joueur.displayClientMessage(Component.literal(non), true);
			return InteractionResult.FAIL;
		}
		if (!joueur.getAbilities().instabuild) c.getItemInHand().shrink(1);
		monde.playSound(null, pos, SoundType.WOOD.getPlaceSound(), SoundSource.BLOCKS, 0.7f, 1.1f);
		return InteractionResult.SUCCESS;
	}
}
