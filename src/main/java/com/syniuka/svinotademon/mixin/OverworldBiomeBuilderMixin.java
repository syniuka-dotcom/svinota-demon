package com.syniuka.svinotademon.mixin;

import com.mojang.datafixers.util.Pair;
import com.syniuka.svinotademon.world.Fields;
import java.util.function.Consumer;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.OverworldBiomeBuilder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Отдаёт «Полям» часть мест, где в обычном мире были бы равнины. */
@Mixin(OverworldBiomeBuilder.class)
public class OverworldBiomeBuilderMixin {
	@ModifyVariable(method = "addBiomes", at = @At("HEAD"), argsOnly = true)
	private Consumer<Pair<Climate.ParameterPoint, ResourceKey<Biome>>> svinota$addFields(
			Consumer<Pair<Climate.ParameterPoint, ResourceKey<Biome>>> original) {
		return pair -> {
			if (pair.getSecond() == Biomes.PLAINS && pair.getFirst().weirdness().min() >= 0L) {
				original.accept(Pair.of(pair.getFirst(), Fields.BIOME));
			} else {
				original.accept(pair);
			}
		};
	}
}
