package com.syniuka.svinotademon;

import com.syniuka.svinotademon.entity.DriverEntity;
import com.syniuka.svinotademon.world.Homestead;
import com.syniuka.svinotademon.world.WorldContent;
import java.util.Comparator;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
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
		WorldContent.register();
		Homestead.register();

		// «300» в чате зовёт ближайшего тракториста.
		ServerMessageEvents.CHAT_MESSAGE.register((message, sender, params) -> {
			if (message.signedContent().matches("(?s)(.*\\D)?300(\\D.*)?")) {
				sender.level().getEntitiesOfClass(DriverEntity.class, sender.getBoundingBox().inflate(64.0))
						.stream()
						.min(Comparator.comparingDouble(driver -> driver.distanceToSqr(sender)))
						.ifPresent(driver -> driver.startScene(sender));
			}
		});
		LOGGER.info("The Svinota Demon loaded");

		// Проверка этапа 1: сообщение в чат при входе в мир.
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) ->
				handler.getPlayer().sendSystemMessage(Component.literal("[The Svinota Demon] Мод загружен")));
	}
}
