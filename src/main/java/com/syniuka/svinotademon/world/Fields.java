package com.syniuka.svinotademon.world;

import com.syniuka.svinotademon.ModContent;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.entity.NpcEntity;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.Heightmap;

/** Биом «Поля» и его жители. */
public final class Fields {
	public static final ResourceKey<Biome> BIOME = ResourceKey.create(Registries.BIOME,
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "fields"));

	public static void register() {
		// Раз в 10 секунд подселяем Кабанчика и Тракториста рядом с игроком, если их поблизости нет.
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (server.getTickCount() % 200 != 0) {
				return;
			}
			for (ServerPlayer player : server.getPlayerList().getPlayers()) {
				ServerLevel level = player.level();
				if (!player.isSpectator() && level.getBiome(player.blockPosition()).is(BIOME)) {
					populate(level, player, ModContent.KABANCHIK);
					populate(level, player, ModContent.DRIVER);
				}
			}
		});
	}

	private static <T extends NpcEntity> void populate(ServerLevel level, ServerPlayer player, EntityType<T> type) {
		if (!level.getEntitiesOfClass(NpcEntity.class, player.getBoundingBox().inflate(96.0),
				npc -> npc.getType() == type).isEmpty()) {
			return;
		}
		double angle = level.getRandom().nextDouble() * Math.PI * 2.0;
		double distance = 24.0 + level.getRandom().nextDouble() * 20.0;
		int x = (int) Math.floor(player.getX() + Math.cos(angle) * distance);
		int z = (int) Math.floor(player.getZ() + Math.sin(angle) * distance);
		if (!level.hasChunk(x >> 4, z >> 4)) {
			return;
		}
		BlockPos pos = new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
		if (level.getBiome(pos).is(BIOME) && level.getFluidState(pos.below()).isEmpty()) {
			T npc = type.create(level, EntitySpawnReason.EVENT);
			if (npc != null) {
				npc.snapTo(x + 0.5, pos.getY(), z + 0.5, level.getRandom().nextFloat() * 360.0F, 0.0F);
				level.addFreshEntity(npc);
			}
		}
	}
}
