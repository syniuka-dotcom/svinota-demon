package com.syniuka.svinotademon;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** ЛКМ: удар как мечом. Зажатая ПКМ: выставить вперёд как копьё. */
public class ShampurItem extends Item {
	private static final float PIKE_DAMAGE = 6.0F;
	private static final double REACH = 3.8;

	public ShampurItem(Item.Properties properties) {
		super(properties);
	}

	@Override
	public InteractionResult use(Level level, Player player, InteractionHand hand) {
		player.startUsingItem(hand);
		return InteractionResult.CONSUME;
	}

	@Override
	public int getUseDuration(ItemStack stack, LivingEntity user) {
		return 72000;
	}

	@Override
	public void onUseTick(Level level, LivingEntity user, ItemStack stack, int ticksLeft) {
		if (!(level instanceof ServerLevel serverLevel) || !(user instanceof Player player) || ticksLeft % 5 != 0) {
			return;
		}
		Vec3 eye = player.getEyePosition();
		Vec3 look = player.getLookAngle();
		// Колет всех, кто оказался на острие и не за стеной.
		for (LivingEntity target : serverLevel.getEntitiesOfClass(LivingEntity.class,
				player.getBoundingBox().inflate(REACH), e -> e != player && e.isAlive())) {
			boolean onPoint = target.getBoundingBox().inflate(0.25).clip(eye, eye.add(look.scale(REACH))).isPresent();
			if (onPoint && player.hasLineOfSight(target)
					&& target.hurtServer(serverLevel, level.damageSources().playerAttack(player), PIKE_DAMAGE)) {
				target.knockback(0.6, -look.x, -look.z);
			}
		}
	}
}
