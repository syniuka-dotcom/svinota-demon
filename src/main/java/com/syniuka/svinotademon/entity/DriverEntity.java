package com.syniuka.svinotademon.entity;

import com.syniuka.svinotademon.ModContent;
import com.syniuka.svinotademon.Voices;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Уговаривает сказать 300. Если написать 300 в чат, приезжает на тракторе и смеётся. */
public class DriverEntity extends NpcEntity {
	public static final int RIDING = 1;
	public static final int LAUGHING = 2;
	public static final int FALLEN = 3;
	private static final int LAUGH_LINE = 3;

	private int nextLine = 0;
	private int nagCooldown = 100;
	private int sceneTicks = 0;
	private TractorEntity tractor;
	private ServerPlayer target;
	/** Куда ехать к остановке; null значит «к игроку, чтобы посмеяться». */
	private Vec3 busStop;

	public DriverEntity(EntityType<? extends DriverEntity> type, Level level) {
		super(type, level);
	}

	@Override
	protected void registerGoals() {
		goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 10.0F, 1.0F));
		goalSelector.addGoal(2, new RandomLookAroundGoal(this));
	}

	@Override
	protected InteractionResult mobInteract(Player player, InteractionHand hand) {
		if (hand != InteractionHand.MAIN_HAND) {
			return InteractionResult.PASS;
		}
		if (player instanceof ServerPlayer serverPlayer && !isSpeaking() && getAction() == 0) {
			nag(serverPlayer);
		}
		return InteractionResult.SUCCESS;
	}

	private void nag(ServerPlayer player) {
		say(player, "driver", nextLine, Voices.DRIVER[nextLine]);
		nextLine = (nextLine + 1) % LAUGH_LINE;
		nagCooldown = 300;
	}

	/** Игрок написал 300: начинаем сцену с трактором. */
	public void startScene(ServerPlayer player) {
		if (getAction() != 0) {
			return;
		}
		busStop = null;
		Vec3 forward = Vec3.directionFromRotation(0.0F, player.getYRot());
		drive(player, player.position().add(forward.scale(20.0)), player.getYRot() + 180.0F);
	}

	/** Игрок долго сидит на остановке: приезжаем по дороге. */
	public void startVisit(ServerPlayer player, Vec3 from, Vec3 stop) {
		if (getAction() != 0) {
			return;
		}
		busStop = stop;
		drive(player, from, 90.0F);
	}

	private void drive(ServerPlayer player, Vec3 from, float yaw) {
		if (tractor != null) {
			tractor.discard();
		}
		target = player;
		Vec3 start = onGround(from, player.getY());
		tractor = new TractorEntity(ModContent.TRACTOR, level());
		tractor.snapTo(start.x, start.y, start.z, yaw, 0.0F);
		level().addFreshEntity(tractor);
		sceneTicks = 0;
		setAction(RIDING);
	}

	private Vec3 onGround(Vec3 point, double nearY) {
		BlockPos base = BlockPos.containing(point.x, nearY, point.z);
		for (int dy = 6; dy >= -8; dy--) {
			BlockPos pos = base.above(dy);
			if (!level().getBlockState(pos.below()).getCollisionShape(level(), pos.below()).isEmpty()
					&& level().getBlockState(pos).getCollisionShape(level(), pos).isEmpty()) {
				return new Vec3(point.x, pos.getY(), point.z);
			}
		}
		return new Vec3(point.x, nearY, point.z);
	}

	private void face(Vec3 point) {
		float yaw = (float) (Math.toDegrees(Math.atan2(point.z - getZ(), point.x - getX())) - 90.0);
		setYRot(yaw);
		setYBodyRot(yaw);
		setYHeadRot(yaw);
	}

	@Override
	public void tick() {
		super.tick();
		if (level().isClientSide()) {
			return;
		}
		if (getAction() == 0) {
			// Припаркованный у остановки трактор не исчезает, пока тракторист рядом.
			if (tractor != null) {
				tractor.keepAlive();
			}
			if (--nagCooldown <= 0) {
				Player near = level().getNearestPlayer(this, 8.0);
				if (near instanceof ServerPlayer player && !isSpeaking()) {
					nag(player);
				}
			}
			return;
		}
		runScene();
	}

	private void runScene() {
		sceneTicks++;
		if (target == null || target.isRemoved() || target.level() != level()) {
			endScene();
			return;
		}
		if (tractor != null) {
			tractor.keepAlive();
		}
		setDeltaMovement(Vec3.ZERO);

		if (getAction() == RIDING) {
			if (tractor == null || tractor.isRemoved()) {
				endScene();
				return;
			}
			Vec3 goal = busStop != null ? busStop : target.position();
			Vec3 to = goal.subtract(tractor.position()).multiply(1.0, 0.0, 1.0);
			if (to.length() > (busStop != null ? 0.5 : 5.0) && sceneTicks < 200) {
				Vec3 step = to.normalize().scale(0.25);
				Vec3 next = onGround(tractor.position().add(step), tractor.getY());
				float yaw = (float) (Math.toDegrees(Math.atan2(step.z, step.x)) - 90.0);
				tractor.snapTo(next.x, next.y, next.z, yaw, 0.0F);
				// Сиденье чуть позади центра трактора.
				Vec3 seat = next.subtract(step.normalize().scale(0.95));
				setPos(seat.x, next.y + 0.47, seat.z);
				face(target.position());
				if (sceneTicks % 8 == 0) {
					playSound(SoundEvents.MINECART_RIDING, 0.5F, 0.6F);
				}
			} else {
				// Вылезает из кабины рядом с трактором.
				Vec3 side = Vec3.directionFromRotation(0.0F, tractor.getYRot() + 90.0F).scale(1.8);
				Vec3 exit = onGround(tractor.position().add(side), tractor.getY());
				setPos(exit.x, exit.y, exit.z);
				face(target.position());
				if (busStop != null) {
					// Приехал в гости: заводит своё «скажи триста».
					setAction(0);
					nag(target);
					return;
				}
				setAction(LAUGHING);
				say(target, "driver", LAUGH_LINE, Voices.DRIVER[LAUGH_LINE]);
				sceneTicks = 0;
			}
		} else if (getAction() == LAUGHING) {
			face(target.position());
			if (sceneTicks > 100) {
				setAction(FALLEN);
				sceneTicks = 0;
			}
		} else if (sceneTicks > 100) {
			endScene();
		}
	}

	private void endScene() {
		if (tractor != null) {
			tractor.discard();
			tractor = null;
		}
		setAction(0);
		nagCooldown = 600;
	}
}
