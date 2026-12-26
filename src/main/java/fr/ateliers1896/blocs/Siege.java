package fr.ateliers1896.blocs;

import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Entite invisible, presente seulement pendant qu'un joueur est assis. Jamais sauvegardee. */
public class Siege extends Entity {
	public Siege(EntityType<? extends Siege> type, Level monde) {
		super(type, monde);
		noPhysics = true;
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide() && (getPassengers().isEmpty() || !(level().getBlockState(blockPosition()).getBlock() instanceof Banc))) discard();
	}

	@Override
	protected void defineSynchedData(SynchedEntityData.Builder donnees) {
	}

	@Override
	public boolean hurtServer(ServerLevel monde, DamageSource source, float degats) {
		return false;
	}

	@Override
	protected void readAdditionalSaveData(ValueInput donnees) {
	}

	@Override
	protected void addAdditionalSaveData(ValueOutput donnees) {
	}
}
