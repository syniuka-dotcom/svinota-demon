package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.entity.LightableEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

public class LightableRenderer extends EntityRenderer<LightableEntity, LightableRenderState> {
	private static final Identifier TEXTURE =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "textures/entity/white.png");
	private static final int FULL_BRIGHT = 0xF000F0;

	private final TriangleModel model;
	private final float scale;

	public LightableRenderer(EntityRendererProvider.Context context, String name, float scale) {
		super(context);
		model = TriangleModel.load("/assets/svinotademon/models/" + name + ".tris");
		this.scale = scale;
		shadowRadius = scale * 0.5F;
	}

	@Override
	public LightableRenderState createRenderState() {
		return new LightableRenderState();
	}

	@Override
	public void extractRenderState(LightableEntity entity, LightableRenderState state, float partialTick) {
		super.extractRenderState(entity, state, partialTick);
		state.yRot = entity.getYRot();
		state.lit = entity.isLit();
	}

	private static void animate(String part, float time, PoseStack poseStack) {
		switch (part) {
			case "fire" -> {
				float flicker = 1.0F + Mth.sin(time * 0.9F) * 0.08F;
				poseStack.scale(1.0F, flicker, 1.0F);
			}
			// Куб Капы кипит и трясётся.
			case "pot" -> shake(time, poseStack);
			case "needle" -> {
				shake(time, poseStack);
				// Стрелка мечется вокруг центра манометра.
				poseStack.translate(-0.26F, 0.575F, 0.0F);
				poseStack.mulPose(Axis.ZP.rotationDegrees(-40.0F + Mth.sin(time * 0.3F) * 25.0F + Mth.sin(time * 2.1F) * 5.0F));
				poseStack.translate(0.26F, -0.575F, 0.0F);
			}
			// Капля падает из трубки в банку.
			case "drop" -> {
				float fall = (time % 20.0F) / 20.0F;
				poseStack.translate(0.0F, -0.17F * fall * fall, 0.0F);
			}
			default -> { }
		}
	}

	private static void shake(float time, PoseStack poseStack) {
		poseStack.translate(Mth.sin(time * 1.9F) * 0.006F, Math.abs(Mth.sin(time * 1.3F)) * 0.006F, 0.0F);
	}

	@Override
	public void submit(LightableRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.yRot));
		poseStack.scale(scale, scale, scale);
		for (String part : model.partNames()) {
			boolean fire = part.equals("fire");
			// Огонь и капли видны только после поджига.
			if ((fire || part.equals("drop")) && !state.lit) {
				continue;
			}
			int light = fire ? FULL_BRIGHT : state.lightCoords;
			poseStack.pushPose();
			if (state.lit) {
				animate(part, state.ageInTicks, poseStack);
			}
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, OverlayTexture.NO_OVERLAY));
			poseStack.popPose();
		}
		poseStack.popPose();

		super.submit(state, poseStack, collector, camera);
	}
}
