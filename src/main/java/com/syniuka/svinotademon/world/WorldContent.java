package com.syniuka.svinotademon.world;

import com.syniuka.svinotademon.SvinotaDemon;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;

public final class WorldContent {
	private static final Identifier BUS_STOP_ID =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "bus_stop");

	public static final StructurePieceType BUS_STOP_PIECE = Registry.register(
			BuiltInRegistries.STRUCTURE_PIECE, BUS_STOP_ID,
			(StructurePieceType.ContextlessType) BusStopPiece::new);

	public static final StructureType<BusStopStructure> BUS_STOP_STRUCTURE = Registry.register(
			BuiltInRegistries.STRUCTURE_TYPE, BUS_STOP_ID, () -> BusStopStructure.CODEC);

	public static void register() {
		Fields.register();
	}
}
