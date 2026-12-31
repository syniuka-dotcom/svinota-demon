package com.syniuka.svinotademon;

import com.syniuka.svinotademon.entity.LightableEntity;
import com.syniuka.svinotademon.network.SummonPayload;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;

public final class Summoning {
	public static void register() {
		PayloadTypeRegistry.serverboundPlay().register(SummonPayload.TYPE, SummonPayload.CODEC);
		ServerPlayNetworking.registerGlobalReceiver(SummonPayload.TYPE, (payload, context) -> {
			ServerPlayer player = context.player();
			if (player.isSpectator() || !player.isAlive()) {
				return;
			}
			switch (payload.item()) {
				case SummonPayload.MANGAL -> toggle(player, ModContent.MANGAL);
				case SummonPayload.MATCHES -> Matches.toggle(player);
				case SummonPayload.KAPA -> toggle(player, ModContent.KAPA);
				default -> { }
			}
		});
	}

	/** Первое нажатие ставит предмет перед игроком, второе убирает. */
	private static void toggle(ServerPlayer player, EntityType<LightableEntity> type) {
		List<Entity> mine = new ArrayList<>();
		for (ServerLevel level : player.level().getServer().getAllLevels()) {
			for (Entity entity : level.getAllEntities()) {
				if (entity.getType() == type && ((LightableEntity) entity).isOwnedBy(player)) {
					mine.add(entity);
				}
			}
		}
		if (!mine.isEmpty()) {
			mine.forEach(Entity::discard);
			return;
		}

		ServerLevel level = player.level();
		Vec3 forward = Vec3.directionFromRotation(0.0F, player.getYRot());
		BlockPos target = BlockPos.containing(player.position().add(forward.scale(2.0)));
		for (int dy = 1; dy >= -3; dy--) {
			BlockPos pos = target.above(dy);
			Vec3 spot = Vec3.atBottomCenterOf(pos);
			boolean hasFloor = !level.getBlockState(pos.below()).getCollisionShape(level, pos.below()).isEmpty();
			if (hasFloor && level.noCollision(type.getDimensions().makeBoundingBox(spot))) {
				LightableEntity entity = new LightableEntity(type, level);
				entity.setOwner(player.getUUID());
				entity.snapTo(spot.x, spot.y, spot.z, player.getYRot() + 180.0F, 0.0F);
				level.addFreshEntity(entity);
				return;
			}
		}
		player.sendOverlayMessage(Component.translatable("message.svinotademon.no_room"));
	}
}
