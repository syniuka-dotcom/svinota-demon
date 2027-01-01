package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.ModContent;
import com.syniuka.svinotademon.world.BusStopPiece;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** Место на лавочке. Если посидеть, может приехать тракторист. */
public class BenchEntity extends Entity {
	private int sitTicks = 0;
	private int waitTicks = 0;

	public BenchEntity(EntityType<? extends BenchEntity> type, Level level) {
		super(type, level);
	}

	@Override
	public boolean isPickable() {
		return true;
	}

	@Override
	public InteractionResult interact(Player player, InteractionHand hand, Vec3 location) {
		if (player.isShiftKeyDown() || !getPassengers().isEmpty()) {
			return InteractionResult.PASS;
		}
		if (!level().isClientSide()) {
			player.startRiding(this);
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	public void tick() {
		super.tick();
		if (level().isClientSide()) {
			return;
		}
		if (getFirstPassenger() instanceof ServerPlayer player) {
			if (sitTicks == 0) {
				// Ждать от 10 до 30 секунд.
				waitTicks = 200 + random.nextInt(400);
			}
			if (++sitTicks == waitTicks) {
				callDriver((ServerLevel) level(), player);
			}
		} else {
			sitTicks = 0;
		}
	}

	private void callDriver(ServerLevel level, ServerPlayer player) {
		DriverEntity driver = level.getEntitiesOfClass(DriverEntity.class, getBoundingBox().inflate(64.0))
				.stream().filter(d -> d.getAction() == 0).findFirst().orElse(null);
		Vec3 stop = new Vec3(getX(), getY(), getZ() + BusStopPiece.ROAD_OFFSET);
		if (driver == null) {
			driver = ModContent.DRIVER.create(level, EntitySpawnReason.EVENT);
			if (driver == null) {
				return;
			}
			driver.snapTo(stop.x + 32.0, stop.y, stop.z, 90.0F, 0.0F);
			level.addFreshEntity(driver);
		}
		driver.startVisit(player, stop.add(32.0, 0.0, 0.0), stop);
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
