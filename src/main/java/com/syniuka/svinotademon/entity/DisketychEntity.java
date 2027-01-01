package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.Voices;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

public class DisketychEntity extends NpcEntity {
	public static final int CRYING = 1;
	private static final int CRY_LINE = 4;

	private int nextLine = 0;
	private int cryTicks = 0;

	public DisketychEntity(EntityType<? extends DisketychEntity> type, Level level) {
		super(type, level);
	}

	@Override
	protected void registerGoals() {
		goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 10.0F, 1.0F));
	}

	@Override
	protected InteractionResult mobInteract(Player player, InteractionHand hand) {
		if (hand != InteractionHand.MAIN_HAND) {
			return InteractionResult.PASS;
		}
		if (player instanceof ServerPlayer serverPlayer && !isSpeaking() && cryTicks == 0) {
			say(serverPlayer, "disketych", nextLine, Voices.DISKETYCH[nextLine]);
			nextLine = (nextLine + 1) % CRY_LINE;
		}
		return InteractionResult.SUCCESS;
	}

	/** Удар игрока не ранит, а доводит до слёз. */
	@Override
	public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
		if (source.getEntity() instanceof ServerPlayer player) {
			if (cryTicks == 0) {
				say(player, "disketych", CRY_LINE, Voices.DISKETYCH[CRY_LINE]);
			}
			cryTicks = 120;
			setAction(CRYING);
			return false;
		}
		return super.hurtServer(level, source, damage);
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide() && cryTicks > 0 && --cryTicks == 0) {
			setAction(0);
		}
	}
}
