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

	public LightableRenderer(EntityRendererProvider.Context context, String name) {
		super(context);
		model = TriangleModel.load("/assets/svinotademon/models/" + name + ".tris");
		shadowRadius = 0.5F;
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

	@Override
	public void submit(LightableRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.yRot));
		for (String part : model.partNames()) {
			boolean fire = part.equals("fire");
			if (fire && !state.lit) {
				continue;
			}
			int light = fire ? FULL_BRIGHT : state.lightCoords;
			poseStack.pushPose();
			if (fire) {
				// Пламя слегка дрожит.
				float flicker = 1.0F + Mth.sin(state.ageInTicks * 0.9F) * 0.04F;
				poseStack.translate(0.0F, 0.2F * (1.0F - flicker), 0.0F);
				poseStack.scale(1.0F, flicker, 1.0F);
			}
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, OverlayTexture.NO_OVERLAY));
			poseStack.popPose();
		}
		poseStack.popPose();

		super.submit(state, poseStack, collector, camera);
	}
}
