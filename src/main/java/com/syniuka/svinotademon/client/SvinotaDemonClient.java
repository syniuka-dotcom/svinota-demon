package com.syniuka.svinotademon.client;

import com.syniuka.svinotademon.ModContent;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.entity.EntityRenderers;

public class SvinotaDemonClient implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		EntityRenderers.register(ModContent.KUMASIK, KumasikRenderer::new);
	}
}
