package com.syniuka.svinotademon.world;

import com.syniuka.svinotademon.ModContent;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/** Площадка с остановкой и длинная дорога вдоль неё (по оси X). */
public class BusStopPiece extends StructurePiece {
	private static final int ROAD_HALF = 60;
	/** Расстояние от лавочки до середины дороги по оси Z. */
	public static final int ROAD_OFFSET = 7;

	private final BlockPos center;

	public BusStopPiece(BlockPos center) {
		super(WorldContent.BUS_STOP_PIECE, 0, new BoundingBox(
				center.getX() - ROAD_HALF, center.getY() - 20, center.getZ() - 4,
				center.getX() + ROAD_HALF, center.getY() + 30, center.getZ() + 9));
		this.center = center;
	}

	public BusStopPiece(CompoundTag tag) {
		super(WorldContent.BUS_STOP_PIECE, tag);
		this.center = new BlockPos(tag.getIntOr("CX", 0), tag.getIntOr("CY", 64), tag.getIntOr("CZ", 0));
	}

	@Override
	protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
		tag.putInt("CX", center.getX());
		tag.putInt("CY", center.getY());
		tag.putInt("CZ", center.getZ());
	}

	@Override
	public void postProcess(WorldGenLevel level, StructureManager structureManager, ChunkGenerator generator,
			RandomSource random, BoundingBox chunkBox, ChunkPos chunkPos, BlockPos pivot) {
		// Дорога повторяет рельеф.
		for (int x = center.getX() - ROAD_HALF; x <= center.getX() + ROAD_HALF; x++) {
			for (int z = center.getZ() + 4; z <= center.getZ() + 8; z++) {
				if (x < chunkBox.minX() || x > chunkBox.maxX() || z < chunkBox.minZ() || z > chunkBox.maxZ()) {
					continue;
				}
				BlockPos top = new BlockPos(x, level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1, z);
				boolean edge = z == center.getZ() + 4 || z == center.getZ() + 8;
				if (!edge || random.nextInt(3) == 0) {
					level.setBlock(top, (edge || random.nextInt(5) == 0
							? Blocks.COARSE_DIRT : Blocks.GRAVEL).defaultBlockState(), 2);
					level.setBlock(top.above(), Blocks.AIR.defaultBlockState(), 2);
				}
			}
		}
		// Ровная площадка под остановку.
		for (int dx = -5; dx <= 5; dx++) {
			for (int dz = -3; dz <= 3; dz++) {
				BlockPos floor = center.offset(dx, -1, dz);
				if (!chunkBox.isInside(floor)) {
					continue;
				}
				level.setBlock(floor, Blocks.SMOOTH_STONE.defaultBlockState(), 2);
				for (int down = 1; down <= 6; down++) {
					level.setBlock(floor.below(down), Blocks.DIRT.defaultBlockState(), 2);
				}
				for (int up = 1; up <= 5; up++) {
					level.setBlock(floor.above(up), Blocks.AIR.defaultBlockState(), 2);
				}
			}
		}
		// Бочка с находками.
		BlockPos barrel = center.offset(-5, 0, -2);
		if (chunkBox.isInside(barrel)) {
			level.setBlock(barrel, Blocks.BARREL.defaultBlockState(), 2);
			if (level.getBlockEntity(barrel) instanceof BarrelBlockEntity container) {
				container.setItem(4, new ItemStack(ModContent.SHAMPUR));
				container.setItem(13, new ItemStack(Items.BREAD, 3));
			}
		}
		spawn(level, chunkBox, ModContent.BUS_STOP, 0.0, 0.0);
		spawn(level, chunkBox, ModContent.BENCH, -0.9, -0.62);
		spawn(level, chunkBox, ModContent.BENCH, 0.9, -0.62);
	}

	private void spawn(WorldGenLevel level, BoundingBox chunkBox, EntityType<?> type, double dx, double dz) {
		double x = center.getX() + 0.5 + dx;
		double z = center.getZ() + 0.5 + dz;
		if (!chunkBox.isInside(BlockPos.containing(x, center.getY(), z))) {
			return;
		}
		Entity entity = type.create(level.getLevel(), EntitySpawnReason.STRUCTURE);
		if (entity != null) {
			entity.snapTo(x, center.getY(), z, 0.0F, 0.0F);
			level.addFreshEntity(entity);
		}
	}
}
