package com.syniuka.svinotademon;

import com.syniuka.svinotademon.entity.KumasikEntity;
import com.syniuka.svinotademon.entity.LightableEntity;
import com.syniuka.svinotademon.entity.BenchEntity;
import com.syniuka.svinotademon.entity.BusStopEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import com.syniuka.svinotademon.entity.DisketychEntity;
import com.syniuka.svinotademon.entity.DriverEntity;
import com.syniuka.svinotademon.entity.KabanchikEntity;
import com.syniuka.svinotademon.entity.TractorEntity;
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
import net.minecraft.world.entity.ai.attributes.Attributes;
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
			EntityType.Builder.of(KumasikEntity::new, MobCategory.MISC).sized(0.8F, 2.55F).build(KUMASIK_KEY));

	public static final Item KUMASIK_SPAWN_EGG = Registry.register(
			BuiltInRegistries.ITEM, KUMASIK_EGG_KEY,
			new SpawnEggItem(new Item.Properties().spawnEgg(KUMASIK).setId(KUMASIK_EGG_KEY)));

	public static final EntityType<LightableEntity> MANGAL = lightable("mangal", 2.0F, 1.4F);
	public static final EntityType<LightableEntity> KAPA = lightable("kapa", 2.0F, 2.5F);

	private static final ResourceKey<Item> MATCHES_KEY = ResourceKey.create(Registries.ITEM, id("matches"));
	public static final Item MATCHES = Registry.register(BuiltInRegistries.ITEM, MATCHES_KEY,
			new Item(new Item.Properties().stacksTo(1).setId(MATCHES_KEY)));

	private static EntityType<LightableEntity> lightable(String name, float width, float height) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(name));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.<LightableEntity>of(LightableEntity::new, MobCategory.MISC)
						.sized(width, height).build(key));
	}

	public static final EntityType<DisketychEntity> DISKETYCH = npc("disketych", DisketychEntity::new, 1.4F, 1.6F);
	public static final EntityType<KabanchikEntity> KABANCHIK = npc("kabanchik", KabanchikEntity::new, 1.1F, 1.2F);
	public static final EntityType<DriverEntity> DRIVER = npc("driver", DriverEntity::new, 0.8F, 2.55F);
	public static final EntityType<TractorEntity> TRACTOR = tractor();

	public static final Item DISKETYCH_SPAWN_EGG = egg("disketych_spawn_egg", DISKETYCH);
	public static final Item KABANCHIK_SPAWN_EGG = egg("kabanchik_spawn_egg", KABANCHIK);
	public static final Item DRIVER_SPAWN_EGG = egg("driver_spawn_egg", DRIVER);

	private static final ResourceKey<Item> DISC_KEY = ResourceKey.create(Registries.ITEM, id("kobanchik_disc"));
	public static final Item KOBANCHIK_DISC = Registry.register(BuiltInRegistries.ITEM, DISC_KEY,
			new Item(new Item.Properties().stacksTo(1)
					.jukeboxPlayable(ResourceKey.create(Registries.JUKEBOX_SONG, id("kobanchik")))
					.setId(DISC_KEY)));

	static {
		Identifier music = id("music.kobanchik");
		Registry.register(BuiltInRegistries.SOUND_EVENT, music, SoundEvent.createVariableRangeEvent(music));
	}

	private static <T extends Mob> EntityType<T> npc(String name, EntityType.EntityFactory<T> factory,
			float width, float height) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(name));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.of(factory, MobCategory.MISC).sized(width, height).build(key));
	}

	private static EntityType<TractorEntity> tractor() {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id("tractor"));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.<TractorEntity>of(TractorEntity::new, MobCategory.MISC)
						.sized(2.2F, 3.0F).noSave().updateInterval(1).build(key));
	}

	private static Item egg(String name, EntityType<? extends Mob> type) {
		ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id(name));
		return Registry.register(BuiltInRegistries.ITEM, key,
				new SpawnEggItem(new Item.Properties().spawnEgg(type).setId(key)));
	}

	public static final EntityType<BusStopEntity> BUS_STOP = prop("bus_stop", BusStopEntity::new, 6.0F, 3.4F);
	public static final EntityType<BenchEntity> BENCH = prop("bench", BenchEntity::new, 1.4F, 0.6F);

	// Хата, свинарник, погреб и Свинота: неподвижные модели, eyeHeight выбирает, откуда брать освещение.
	public static final EntityType<BusStopEntity> HOUSE = scenery("house", 12.0F, 8.0F, 2.5F);
	public static final EntityType<BusStopEntity> PIGSTY = scenery("pigsty", 15.0F, 2.5F, 2.0F);
	public static final EntityType<BusStopEntity> CELLAR = scenery("cellar", 8.0F, 3.0F, 1.5F);
	public static final EntityType<BusStopEntity> SVINOTA = scenery("svinota", 6.0F, 3.0F, 2.5F);

	private static EntityType<BusStopEntity> scenery(String name, float width, float height, float eyes) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(name));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.<BusStopEntity>of(BusStopEntity::new, MobCategory.MISC)
						.sized(width, height).eyeHeight(eyes).build(key));
	}

	private static final ResourceKey<Item> SHAMPUR_KEY = ResourceKey.create(Registries.ITEM, id("shampur"));
	public static final Item SHAMPUR = Registry.register(BuiltInRegistries.ITEM, SHAMPUR_KEY,
			new ShampurItem(new Item.Properties().sword(ToolMaterial.IRON, 3.0F, -2.4F).setId(SHAMPUR_KEY)));

	private static final ResourceKey<Block> WHEAT_KEY = ResourceKey.create(Registries.BLOCK, id("tall_wheat"));
	public static final Block TALL_WHEAT = Registry.register(BuiltInRegistries.BLOCK, WHEAT_KEY,
			new DoublePlantBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.TALL_GRASS).setId(WHEAT_KEY)));
	private static final ResourceKey<Item> WHEAT_ITEM_KEY = ResourceKey.create(Registries.ITEM, id("tall_wheat"));
	public static final BlockItem TALL_WHEAT_ITEM = Registry.register(BuiltInRegistries.ITEM, WHEAT_ITEM_KEY,
			new DoubleHighBlockItem(TALL_WHEAT, new Item.Properties().useBlockDescriptionPrefix().setId(WHEAT_ITEM_KEY)));

	private static <T extends net.minecraft.world.entity.Entity> EntityType<T> prop(String name,
			EntityType.EntityFactory<T> factory, float width, float height) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(name));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.of(factory, MobCategory.MISC).sized(width, height).build(key));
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
		CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.COMBAT)
				.register(entries -> entries.accept(SHAMPUR));
		CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.NATURAL_BLOCKS)
				.register(entries -> entries.accept(TALL_WHEAT_ITEM));
		FabricDefaultAttributeRegistry.register(KUMASIK, Mob.createMobAttributes());
		FabricDefaultAttributeRegistry.register(DISKETYCH, Mob.createMobAttributes());
		FabricDefaultAttributeRegistry.register(KABANCHIK,
				Mob.createMobAttributes().add(Attributes.MOVEMENT_SPEED, 0.27));
		FabricDefaultAttributeRegistry.register(DRIVER, Mob.createMobAttributes());
		CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.SPAWN_EGGS)
				.register(entries -> {
					entries.accept(KUMASIK_SPAWN_EGG);
					entries.accept(DISKETYCH_SPAWN_EGG);
					entries.accept(KABANCHIK_SPAWN_EGG);
					entries.accept(DRIVER_SPAWN_EGG);
				});
	}
}
