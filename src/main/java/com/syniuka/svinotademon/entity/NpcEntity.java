package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.SvinotaDemon;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.level.Level;

/** Общая основа персонажей: действие для анимации и реплики над полоской опыта. */
public abstract class NpcEntity extends PathfinderMob {
	private static final EntityDataAccessor<Integer> ACTION =
			SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.INT);
	private static final EntityDataAccessor<Boolean> TALKING =
			SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.BOOLEAN);

	private int speakTicks = 0;
	private ServerPlayer listener;
	private Component subtitle;

	protected NpcEntity(EntityType<? extends NpcEntity> type, Level level) {
		super(type, level);
		setPersistenceRequired();
	}

	@Override
	protected void defineSynchedData(SynchedEntityData.Builder builder) {
		super.defineSynchedData(builder);
		builder.define(ACTION, 0);
		builder.define(TALKING, false);
	}

	public int getAction() {
		return entityData.get(ACTION);
	}

	protected void setAction(int action) {
		entityData.set(ACTION, action);
	}

	public boolean isTalking() {
		return entityData.get(TALKING);
	}

	protected boolean isSpeaking() {
		return speakTicks > 0;
	}

	protected void say(ServerPlayer player, String who, int line, int ticks) {
		listener = player;
		subtitle = Component.translatable("dialogue.svinotademon." + who + "." + line, player.getName());
		speakTicks = ticks;
		entityData.set(TALKING, true);
		player.sendOverlayMessage(subtitle);
		level().playSound(null, getX(), getEyeY(), getZ(),
				SoundEvent.createVariableRangeEvent(
						Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, who + ".line" + line)),
				SoundSource.NEUTRAL, 1.0F, 1.0F);
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide() && speakTicks > 0) {
			speakTicks--;
			if (speakTicks == 0) {
				entityData.set(TALKING, false);
			} else if (speakTicks % 20 == 0) {
				listener.sendOverlayMessage(subtitle);
			}
		}
	}
}
