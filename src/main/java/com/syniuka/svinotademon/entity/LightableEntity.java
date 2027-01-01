package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.Matches;
import com.syniuka.svinotademon.ModContent;
import java.util.UUID;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** Мангал и Капа: стоят на земле и разжигаются спичками. */
public class LightableEntity extends Entity {
	private static final EntityDataAccessor<Boolean> LIT =
			SynchedEntityData.defineId(LightableEntity.class, EntityDataSerializers.BOOLEAN);

	private UUID owner;

	public LightableEntity(EntityType<? extends LightableEntity> type, Level level) {
		super(type, level);
	}

	public void setOwner(UUID owner) {
		this.owner = owner;
	}

	public boolean isOwnedBy(Player player) {
		return player.getUUID().equals(owner);
	}

	public boolean isLit() {
		return entityData.get(LIT);
	}

	@Override
	protected void defineSynchedData(SynchedEntityData.Builder builder) {
		builder.define(LIT, false);
	}

	@Override
	protected void readAdditionalSaveData(ValueInput input) {
		entityData.set(LIT, input.getBooleanOr("Lit", false));
		owner = input.read("Owner", UUIDUtil.CODEC).orElse(null);
	}

	@Override
	protected void addAdditionalSaveData(ValueOutput output) {
		output.putBoolean("Lit", isLit());
		output.storeNullable("Owner", UUIDUtil.CODEC, owner);
	}

	@Override
	public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
		return false;
	}

	@Override
	public boolean isPickable() {
		return true;
	}

	@Override
	public InteractionResult interact(Player player, InteractionHand hand, Vec3 location) {
		// Спички лежат в левой руке, но клик сначала приходит от правой, поэтому проверяем обе.
		if (isLit() || !(Matches.is(player.getMainHandItem()) || Matches.is(player.getOffhandItem()))) {
			return InteractionResult.PASS;
		}
		if (player instanceof ServerPlayer serverPlayer) {
			entityData.set(LIT, true);
			level().playSound(null, getX(), getY(), getZ(), SoundEvents.FLINTANDSTEEL_USE,
					SoundSource.BLOCKS, 1.0F, 1.0F);
			Matches.use(serverPlayer);
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	public void tick() {
		super.tick();
		setDeltaMovement(0.0, onGround() ? -0.04 : getDeltaMovement().y - 0.04, 0.0);
		move(MoverType.SELF, getDeltaMovement());

		if (level().isClientSide() && isLit()) {
			double x = getX() + (random.nextDouble() - 0.5) * 0.6;
			double z = getZ() + (random.nextDouble() - 0.5) * 0.3;
			if (random.nextInt(4) == 0) {
				level().addParticle(ParticleTypes.SMOKE, x, getY() + getBbHeight(), z, 0.0, 0.03, 0.0);
			}
			if (getType() == ModContent.KAPA) {
				// Пар из крышки и бульканье.
				if (random.nextInt(5) == 0) {
					level().addParticle(ParticleTypes.CLOUD, getX(), getY() + 2.4, getZ(), 0.0, 0.04, 0.0);
				}
				if (random.nextInt(25) == 0) {
					level().playLocalSound(getX(), getY(), getZ(), SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT,
							SoundSource.BLOCKS, 0.8F, 0.8F, false);
				}
			}
			if (random.nextInt(60) == 0) {
				level().playLocalSound(getX(), getY(), getZ(), SoundEvents.CAMPFIRE_CRACKLE,
						SoundSource.BLOCKS, 0.7F, 1.0F, false);
			}
		}
	}
}
