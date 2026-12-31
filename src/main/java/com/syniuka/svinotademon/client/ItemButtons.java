package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.network.SummonPayload;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;
import org.lwjgl.glfw.GLFW;

/** Клавиши G, H, J и значки предметов в левом нижнем углу. */
public final class ItemButtons {
	private static final KeyMapping.Category CATEGORY = KeyMapping.Category.register(id("items"));
	private static final String[] NAMES = {"mangal", "matches", "kapa"};
	private static final int[] DEFAULT_KEYS = {GLFW.GLFW_KEY_G, GLFW.GLFW_KEY_H, GLFW.GLFW_KEY_J};
	private static final KeyMapping[] KEYS = new KeyMapping[NAMES.length];

	private static Identifier id(String path) {
		return Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, path);
	}

	public static void register() {
		for (int i = 0; i < NAMES.length; i++) {
			KEYS[i] = KeyMappingHelper.registerKeyMapping(new KeyMapping(
					"key.svinotademon." + NAMES[i], InputConstants.Type.KEYSYM, DEFAULT_KEYS[i], CATEGORY));
		}

		ClientTickEvents.END_CLIENT_TICK.register(client -> {
			for (int i = 0; i < KEYS.length; i++) {
				while (KEYS[i].consumeClick()) {
					if (client.player != null) {
						// Порядок кнопок совпадает с номерами в SummonPayload.
						ClientPlayNetworking.send(new SummonPayload(i));
					}
				}
			}
		});

		HudElementRegistry.addLast(id("item_buttons"), (graphics, delta) -> {
			Minecraft client = Minecraft.getInstance();
			for (int i = 0; i < NAMES.length; i++) {
				int x = 4 + i * 26;
				int y = graphics.guiHeight() - 28;
				Identifier icon = id(NAMES[i].equals("matches")
						? "textures/item/matches.png" : "textures/gui/" + NAMES[i] + ".png");
				graphics.fill(x, y, x + 24, y + 24, 0x80000000);
				graphics.blit(RenderPipelines.GUI_TEXTURED, icon, x, y, 0.0F, 0.0F, 24, 24, 24, 24);
				graphics.text(client.font, KEYS[i].getTranslatedKeyMessage(), x + 1, y + 16, 0xFFFFFF55, true);
			}
		});
	}
}
