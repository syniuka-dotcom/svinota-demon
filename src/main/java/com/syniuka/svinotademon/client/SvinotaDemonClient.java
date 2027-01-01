package com.syniuka.svinotademon.client;

import com.syniuka.svinotademon.ModContent;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.entity.EntityRenderers;

public class SvinotaDemonClient implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		EntityRenderers.register(ModContent.KUMASIK, KumasikRenderer::new);
		EntityRenderers.register(ModContent.MANGAL, context -> new LightableRenderer(context, "mangal", 1.8F));
		EntityRenderers.register(ModContent.KAPA, context -> new LightableRenderer(context, "kapa", 1.7F));
		EntityRenderers.register(ModContent.DISKETYCH, DisketychRenderer::new);
		EntityRenderers.register(ModContent.KABANCHIK, KabanchikRenderer::new);
		EntityRenderers.register(ModContent.DRIVER, DriverRenderer::new);
		EntityRenderers.register(ModContent.TRACTOR, TractorRenderer::new);
		EntityRenderers.register(ModContent.BUS_STOP, context -> new StaticModelRenderer<>(context, "bus_stop"));
		EntityRenderers.register(ModContent.BENCH, context -> new StaticModelRenderer<>(context, null));
		EntityRenderers.register(ModContent.HOUSE, context -> new StaticModelRenderer<>(context, "house"));
		EntityRenderers.register(ModContent.PIGSTY, context -> new StaticModelRenderer<>(context, "pigsty"));
		EntityRenderers.register(ModContent.CELLAR, context -> new StaticModelRenderer<>(context, "cellar"));
		EntityRenderers.register(ModContent.SVINOTA,
				context -> new StaticModelRenderer<>(context, "svinota_lying", 0.012F));
		ItemButtons.register();
	}
}
