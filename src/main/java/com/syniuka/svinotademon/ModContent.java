package com.syniuka.svinotademon;

import com.syniuka.svinotademon.entity.KumasikEntity;
import com.syniuka.svinotademon.entity.LightableEntity;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;

public final class ModContent {
	private static final ResourceKey<EntityType<?>> KUMASIK_KEY =
			ResourceKey.create(Registries.ENTITY_TYPE, id("kumasik"));
	private static final ResourceKey<Item> KUMASIK_EGG_KEY =
			ResourceKey.create(Registries.ITEM, id("kumasik_spawn_egg"));

	public static final EntityType<KumasikEntity> KUMASIK = Registry.register(
			BuiltInRegistries.ENTITY_TYPE, KUMASIK_KEY,
			EntityType.Builder.of(KumasikEntity::new, MobCategory.MISC).sized(0.6F, 1.95F).build(KUMASIK_KEY));

	public static final Item KUMASIK_SPAWN_EGG = Registry.register(
			BuiltInRegistries.ITEM, KUMASIK_EGG_KEY,
			new SpawnEggItem(new Item.Properties().spawnEgg(KUMASIK).setId(KUMASIK_EGG_KEY)));

	public static final EntityType<LightableEntity> MANGAL = lightable("mangal", 1.0F, 0.8F);
	public static final EntityType<LightableEntity> KAPA = lightable("kapa", 1.0F, 1.3F);

	private static final ResourceKey<Item> MATCHES_KEY = ResourceKey.create(Registries.ITEM, id("matches"));
	public static final Item MATCHES = Registry.register(BuiltInRegistries.ITEM, MATCHES_KEY,
			new Item(new Item.Properties().stacksTo(1).setId(MATCHES_KEY)));

	private static EntityType<LightableEntity> lightable(String name, float width, float height) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(name));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.<LightableEntity>of(LightableEntity::new, MobCategory.MISC)
						.sized(width, height).build(key));
	}

	public static final SoundEvent[] KUMASIK_LINES = new SoundEvent[5];

	static {
		for (int i = 0; i < KUMASIK_LINES.length; i++) {
			Identifier sound = id("kumasik.line" + i);
			KUMASIK_LINES[i] = Registry.register(BuiltInRegistries.SOUND_EVENT, sound,
					SoundEvent.createVariableRangeEvent(sound));
		}
	}

	private static Identifier id(String path) {
		return Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, path);
	}

	public static void register() {
		FabricDefaultAttributeRegistry.register(KUMASIK, Mob.createMobAttributes());
		CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.SPAWN_EGGS)
				.register(entries -> entries.accept(KUMASIK_SPAWN_EGG));
	}
}
