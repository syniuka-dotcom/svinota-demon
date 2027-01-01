package com.syniuka.svinotademon.world;

import com.mojang.brigadier.context.CommandContext;
import com.syniuka.svinotademon.ModContent;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Усадьба Кумасика: хата с погребом и свинарник. Внешний вид рисуют 3D-модели (tools/home.py),
 * а стены и мебель держат невидимые барьеры. Все координаты считаются от центра хаты на уровне пола.
 */
public final class Homestead {
	/** Смещение центра свинарника от центра хаты по X. */
	private static final int PEN = 14;

	private static boolean freshWorld;
	private static BlockPos home;
	private static final Map<UUID, Integer> arriving = new HashMap<>();

	private Homestead() {
	}

	public static void register() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			freshWorld = server.overworld().getGameTime() < 100;
			home = null;
			arriving.clear();
		});
		// В новом мире игрока чуть позже после входа переносим в хату.
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> {
			if (freshWorld && server.overworld().getGameTime() < 200) {
				arriving.put(handler.getPlayer().getUUID(), 20);
			}
		});
		ServerTickEvents.END_SERVER_TICK.register(Homestead::tick);
		// Для старого мира: /svinota dom строит усадьбу там, где стоит игрок.
		CommandRegistrationCallback.EVENT.register((dispatcher, registry, environment) -> dispatcher.register(
				Commands.literal("svinota").then(Commands.literal("dom").executes(Homestead::command))));
	}

	private static int command(CommandContext<CommandSourceStack> context) {
		CommandSourceStack source = context.getSource();
		BlockPos at = BlockPos.containing(source.getPosition());
		BlockPos center = build(source.getLevel(), at.getX(), at.getZ());
		ServerPlayer player = source.getPlayer();
		if (player != null) {
			moveIn(source.getServer(), player, center);
		}
		return 1;
	}

	private static void tick(MinecraftServer server) {
		var iterator = arriving.entrySet().iterator();
		while (iterator.hasNext()) {
			var entry = iterator.next();
			entry.setValue(entry.getValue() - 1);
			if (entry.getValue() > 0) {
				continue;
			}
			iterator.remove();
			ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());
			if (player != null) {
				if (home == null) {
					home = build(server.overworld(), player.blockPosition().getX(), player.blockPosition().getZ());
				}
				moveIn(server, player, home);
			}
		}
	}

	private static void moveIn(MinecraftServer server, ServerPlayer player, BlockPos center) {
		BlockPos spawn = center.offset(-2, 0, 1);
		String name = player.getScoreboardName();
		String where = spawn.getX() + " " + spawn.getY() + " " + spawn.getZ();
		run(server, "setworldspawn " + where);
		run(server, "spawnpoint " + name + " " + where);
		run(server, "tp " + name + " " + (spawn.getX() + 0.5) + " " + spawn.getY() + " " + (spawn.getZ() + 0.5)
				+ " -124 5");
	}

	private static void run(MinecraftServer server, String command) {
		server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
	}

	/** Высота земли: середина из нескольких замеров, чтобы не встать на дерево или в яму. */
	private static int ground(ServerLevel level, int x, int z) {
		int[] heights = new int[12];
		int i = 0;
		for (int dx = -5; dx <= 20; dx += 8) {
			for (int dz = -5; dz <= 5; dz += 5) {
				level.getChunk((x + dx) >> 4, (z + dz) >> 4);
				heights[i++] = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x + dx, z + dz);
			}
		}
		Arrays.sort(heights);
		return Math.max(heights[i / 2], level.getSeaLevel() + 1);
	}

	public static BlockPos build(ServerLevel level, int x, int z) {
		BlockPos o = new BlockPos(x, ground(level, x, z), z);

		// Ровная площадка под всю усадьбу.
		fill(level, o, -9, -7, -10, 24, -2, 10, Blocks.DIRT.defaultBlockState());
		fill(level, o, -9, -1, -10, 24, -1, 10, Blocks.GRASS_BLOCK.defaultBlockState());
		fill(level, o, -9, 0, -10, 24, 20, 10, Blocks.AIR.defaultBlockState());

		house(level, o);
		cellar(level, o);
		BlockPos pen = o.offset(PEN, 0, 0);
		pigsty(level, pen);

		prop(level, ModContent.HOUSE, o);
		prop(level, ModContent.CELLAR, o.below(5));
		prop(level, ModContent.PIGSTY, pen);
		prop(level, ModContent.SVINOTA, pen);
		prop(level, ModContent.KUMASIK, o.offset(1, 0, -1));
		for (int[] p : new int[][] {{-5, -3}, {5, -2}, {-4, 3}, {4, 3}, {-5, 1}}) {
			Entity pig = EntityType.PIG.spawn(level, pen.offset(p[0], 0, p[1]), EntitySpawnReason.STRUCTURE);
			if (pig instanceof Mob mob) {
				mob.setPersistenceRequired();
			}
		}
		return o;
	}

	private static void house(ServerLevel level, BlockPos o) {
		BlockState barrier = Blocks.BARRIER.defaultBlockState();
		fill(level, o, -5, -1, -4, 5, -1, 4, Blocks.OAK_PLANKS.defaultBlockState());
		// стены и потолок
		fill(level, o, -5, 0, -4, 5, 3, -4, barrier);
		fill(level, o, -5, 0, 4, 5, 3, 4, barrier);
		fill(level, o, -5, 0, -3, -5, 3, 3, barrier);
		fill(level, o, 5, 0, -3, 5, 3, 3, barrier);
		fill(level, o, -4, 4, -3, 4, 4, 3, barrier);
		fill(level, o, 0, 0, 4, 0, 2, 4, Blocks.AIR.defaultBlockState());
		// печь, кровать, стол
		fill(level, o, 3, 0, -3, 4, 1, -2, barrier);
		fill(level, o, 3, 2, -3, 4, 2, -3, barrier);
		fill(level, o, -4, 0, 1, -4, 0, 2, barrier);
		fill(level, o, 3, 0, 2, 4, 0, 2, barrier);
		light(level, o, 0, 2, 0);
		light(level, o, -3, 3, 2);
		light(level, o, 3, 3, 1);
	}

	private static void cellar(ServerLevel level, BlockPos o) {
		BlockState bricks = Blocks.STONE_BRICKS.defaultBlockState();
		BlockState air = Blocks.AIR.defaultBlockState();
		fill(level, o, -5, -6, -4, 3, -2, 2, bricks);
		fill(level, o, -4, -5, -3, 2, -3, 1, air);
		// лаз с лестницей в дальнем левом углу
		fill(level, o, -5, -5, -3, -5, -1, -3, bricks);
		BlockState ladder = Blocks.LADDER.defaultBlockState().setValue(LadderBlock.FACING, Direction.EAST);
		fill(level, o, -4, -5, -3, -4, -1, -3, ladder);
		// бочки
		BlockState barrier = Blocks.BARRIER.defaultBlockState();
		fill(level, o, 2, -5, 0, 2, -5, 1, barrier);
		fill(level, o, 1, -5, 1, 1, -5, 1, barrier);
		light(level, o, 0, -4, 0);
		light(level, o, -3, -3, 0);
	}

	private static void pigsty(ServerLevel level, BlockPos pen) {
		BlockState barrier = Blocks.BARRIER.defaultBlockState();
		for (int dx = -7; dx <= 7; dx++) {
			for (int dz = -6; dz <= 6; dz++) {
				BlockState ground = Math.floorMod(dx * 31 + dz * 17, 5) < 2
						? Blocks.PACKED_MUD.defaultBlockState() : Blocks.COARSE_DIRT.defaultBlockState();
				set(level, pen.offset(dx, -1, dz), ground);
				if (Math.abs(dx) == 7 || Math.abs(dz) == 6) {
					set(level, pen.offset(dx, 0, dz), barrier);
					set(level, pen.offset(dx, 1, dz), barrier);
				}
			}
		}
		// калитка
		BlockState gate = Blocks.OAK_FENCE_GATE.defaultBlockState().setValue(FenceGateBlock.FACING, Direction.SOUTH);
		for (int dx = 0; dx <= 1; dx++) {
			set(level, pen.offset(dx, 0, 6), gate);
			set(level, pen.offset(dx, 1, 6), Blocks.AIR.defaultBlockState());
		}
		// чтобы сквозь Свиноту нельзя было ходить
		fill(level, pen, -1, 0, -2, 1, 1, 2, barrier);
		light(level, pen, 0, 2, 0);
	}

	private static void prop(ServerLevel level, EntityType<?> type, BlockPos pos) {
		Entity entity = type.create(level, EntitySpawnReason.STRUCTURE);
		if (entity != null) {
			entity.snapTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0.0F, 0.0F);
			level.addFreshEntity(entity);
		}
	}

	private static void light(ServerLevel level, BlockPos o, int x, int y, int z) {
		set(level, o.offset(x, y, z), Blocks.LIGHT.defaultBlockState());
	}

	private static void set(ServerLevel level, BlockPos pos, BlockState state) {
		level.setBlock(pos, state, Block.UPDATE_CLIENTS);
	}

	private static void fill(ServerLevel level, BlockPos o, int x0, int y0, int z0, int x1, int y1, int z1,
			BlockState state) {
		for (BlockPos pos : BlockPos.betweenClosed(o.offset(x0, y0, z0), o.offset(x1, y1, z1))) {
			level.setBlock(pos, state, Block.UPDATE_CLIENTS);
		}
	}
}
