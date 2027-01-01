package com.syniuka.svinotademon.entity;

import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Трактор только для сцены: двигает его тракторист, без него он исчезает. */
public class TractorEntity extends Entity {
	private int idleTicks = 0;

	public TractorEntity(EntityType<? extends TractorEntity> type, Level level) {
		super(type, level);
	}

	public void keepAlive() {
		idleTicks = 0;
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide() && ++idleTicks > 40) {
			discard();
		}
	}

	@Override
	protected void defineSynchedData(SynchedEntityData.Builder builder) {
	}

	@Override
	protected void readAdditionalSaveData(ValueInput input) {
	}

	@Override
	protected void addAdditionalSaveData(ValueOutput output) {
	}

	@Override
	public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
		return false;
	}
}
