package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.ModContent;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.JukeboxBlockEntity;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Убегает от игрока; если догнать и нажать ПКМ, танцует гопак. */
public class KabanchikEntity extends NpcEntity {
	public static final int DANCING = 1;
	private static final int DANCE_TICKS = 203 * 20;

	private int danceTicks = 0;
	private boolean gaveDisc = false;

	public KabanchikEntity(EntityType<? extends KabanchikEntity> type, Level level) {
		super(type, level);
	}

	@Override
	protected void registerGoals() {
		goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Player.class, 10.0F, 1.0, 1.25) {
			@Override
			public boolean canUse() {
				return getAction() != DANCING && super.canUse();
			}

			@Override
			public boolean canContinueToUse() {
				return getAction() != DANCING && super.canContinueToUse();
			}
		});
		goalSelector.addGoal(2, new WaterAvoidingRandomStrollGoal(this, 0.8) {
			@Override
			public boolean canUse() {
				return getAction() != DANCING && super.canUse();
			}
		});
		goalSelector.addGoal(3, new LookAtPlayerGoal(this, Player.class, 16.0F));
	}

	@Override
	protected InteractionResult mobInteract(Player player, InteractionHand hand) {
		if (hand != InteractionHand.MAIN_HAND) {
			return InteractionResult.PASS;
		}
		if (!level().isClientSide() && getAction() != DANCING) {
			setAction(DANCING);
			getNavigation().stop();
			playSound(SoundEvents.NOTE_BLOCK_BELL.value(), 1.0F, 1.2F);
			if (!gaveDisc) {
				gaveDisc = true;
				placeJukebox();
				danceTicks = DANCE_TICKS;
			} else {
				danceTicks = 200;
			}
		}
		return InteractionResult.SUCCESS;
	}

	/** Ставит рядом проигрыватель с пластинкой, он сразу начинает играть. */
	private void placeJukebox() {
		for (Direction direction : Direction.Plane.HORIZONTAL) {
			BlockPos pos = blockPosition().relative(direction, 2);
			if (level().getBlockState(pos).canBeReplaced()
					&& level().getBlockState(pos.below()).isFaceSturdy(level(), pos.below(), Direction.UP)) {
				level().setBlockAndUpdate(pos, Blocks.JUKEBOX.defaultBlockState());
				if (level().getBlockEntity(pos) instanceof JukeboxBlockEntity jukebox) {
					jukebox.setTheItem(new ItemStack(ModContent.KOBANCHIK_DISC));
					return;
				}
			}
		}
		// Места нет: отдаём пластинку просто так.
		level().addFreshEntity(new net.minecraft.world.entity.item.ItemEntity(
				level(), getX(), getY() + 0.5, getZ(), new ItemStack(ModContent.KOBANCHIK_DISC)));
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide() && danceTicks > 0) {
			getNavigation().stop();
			if (--danceTicks == 0) {
				setAction(0);
			}
		}
	}

	@Override
	protected void readAdditionalSaveData(ValueInput input) {
		super.readAdditionalSaveData(input);
		gaveDisc = input.getBooleanOr("GaveDisc", false);
	}

	@Override
	protected void addAdditionalSaveData(ValueOutput output) {
		super.addAdditionalSaveData(output);
		output.putBoolean("GaveDisc", gaveDisc);
	}
}
