package com.syniuka.svinotademon.entity;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

public class KumasikEntity extends PathfinderMob {
	private static final int LINE_COUNT = 5;
	private int nextLine = 0;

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
		if (player instanceof ServerPlayer serverPlayer) {
			serverPlayer.sendSystemMessage(Component.translatable(
					"dialogue.svinotademon.kumasik." + nextLine, serverPlayer.getName()));
			nextLine = (nextLine + 1) % LINE_COUNT;
		}
		return InteractionResult.SUCCESS;
	}
}
