package com.syniuka.svinotademon;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.network.chat.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class SvinotaDemon implements ModInitializer {
	public static final String MOD_ID = "svinotademon";
	public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

	@Override
	public void onInitialize() {
		ModContent.register();
		Summoning.register();
		LOGGER.info("The Svinota Demon loaded");

		// Проверка этапа 1: сообщение в чат при входе в мир.
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) ->
				handler.getPlayer().sendSystemMessage(Component.literal("[The Svinota Demon] Мод загружен")));
	}
}
