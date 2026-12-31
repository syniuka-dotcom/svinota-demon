package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.ModContent;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

public class KumasikEntity extends PathfinderMob {
	/** Длина озвучки каждой реплики в тиках (см. tools/voice.py). */
	private static final int[] LINE_TICKS = {77, 88, 90, 78, 73};
	private static final byte TALK_EVENT = 100;

	private int nextLine = 0;
	// сервер
	private int speakTicks = 0;
	private ServerPlayer listener;
	private Component subtitle;
	// клиент: для анимации разговора
	private int talkTicks = 0;

	public KumasikEntity(EntityType<? extends KumasikEntity> type, Level level) {
		super(type, level);
		setPersistenceRequired();
	}

	@Override
	protected void registerGoals() {
		goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 8.0F));
		goalSelector.addGoal(2, new RandomLookAroundGoal(this));
	}

	@Override
	protected InteractionResult mobInteract(Player player, InteractionHand hand) {
		if (hand != InteractionHand.MAIN_HAND) {
			return InteractionResult.PASS;
		}
		// Пока он говорит, новые клики не перебивают реплику.
		if (player instanceof ServerPlayer serverPlayer && speakTicks <= 0) {
			listener = serverPlayer;
			subtitle = Component.translatable("dialogue.svinotademon.kumasik." + nextLine, serverPlayer.getName());
			speakTicks = LINE_TICKS[nextLine];
			serverPlayer.sendOverlayMessage(subtitle);
			level().playSound(null, getX(), getEyeY(), getZ(), ModContent.KUMASIK_LINES[nextLine],
					SoundSource.NEUTRAL, 1.0F, 1.0F);
			level().broadcastEntityEvent(this, (byte) (TALK_EVENT + nextLine));
			nextLine = (nextLine + 1) % LINE_TICKS.length;
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	public void tick() {
		super.tick();
		if (talkTicks > 0) {
			talkTicks--;
		}
		if (!level().isClientSide() && speakTicks > 0) {
			speakTicks--;
			getLookControl().setLookAt(listener);
			// Надпись над полоской опыта гаснет сама, поэтому обновляем её, пока звучит голос.
			if (speakTicks > 0 && speakTicks % 20 == 0) {
				listener.sendOverlayMessage(subtitle);
			}
		}
	}

	@Override
	public void handleEntityEvent(byte id) {
		int line = id - TALK_EVENT;
		if (line >= 0 && line < LINE_TICKS.length) {
			talkTicks = LINE_TICKS[line];
		} else {
			super.handleEntityEvent(id);
		}
	}

	public int getTalkTicks() {
		return talkTicks;
	}
}
