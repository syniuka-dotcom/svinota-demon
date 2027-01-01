package com.syniuka.svinotademon.world;

import com.mojang.serialization.MapCodec;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

public class BusStopStructure extends Structure {
	public static final MapCodec<BusStopStructure> CODEC = simpleCodec(BusStopStructure::new);

	public BusStopStructure(Structure.StructureSettings settings) {
		super(settings);
	}

	@Override
	public Optional<Structure.GenerationStub> findGenerationPoint(Structure.GenerationContext context) {
		return onTopOfChunkCenter(context, Heightmap.Types.WORLD_SURFACE_WG, builder -> {
			ChunkPos chunk = context.chunkPos();
			int x = chunk.getMiddleBlockX();
			int z = chunk.getMiddleBlockZ();
			int y = context.chunkGenerator().getFirstFreeHeight(x, z, Heightmap.Types.WORLD_SURFACE_WG,
					context.heightAccessor(), context.randomState());
			builder.addPiece(new BusStopPiece(new BlockPos(x, y, z)));
		});
	}

	@Override
	public StructureType<?> type() {
		return WorldContent.BUS_STOP_STRUCTURE;
	}
}
