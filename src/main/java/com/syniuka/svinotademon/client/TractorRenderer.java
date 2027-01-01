package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.entity.TractorEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;

public class TractorRenderer extends EntityRenderer<TractorEntity, TractorRenderState> {
	private static final Identifier TEXTURE =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "textures/entity/white.png");

	private final TriangleModel model = TriangleModel.load("/assets/svinotademon/models/tractor.tris");

	public TractorRenderer(EntityRendererProvider.Context context) {
		super(context);
		shadowRadius = 1.3F;
	}

	@Override
	public TractorRenderState createRenderState() {
		return new TractorRenderState();
	}

	@Override
	public void extractRenderState(TractorEntity entity, TractorRenderState state, float partialTick) {
		super.extractRenderState(entity, state, partialTick);
		state.yRot = entity.getYRot(partialTick);
	}

	@Override
	public void submit(TractorRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		int light = state.lightCoords;
		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.yRot));
		poseStack.scale(1.3F, 1.3F, 1.3F);
		for (String part : model.partNames()) {
			poseStack.pushPose();
			if (part.equals("wheel_rear")) {
				NpcRenderer.rotate(poseStack, 0.0F, 0.62F, -0.55F, state.ageInTicks * 18.0F, 0.0F, 0.0F);
			} else if (part.equals("wheel_front")) {
				NpcRenderer.rotate(poseStack, 0.0F, 0.34F, 0.85F, state.ageInTicks * 34.0F, 0.0F, 0.0F);
			}
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, OverlayTexture.NO_OVERLAY));
			poseStack.popPose();
		}
		poseStack.popPose();
		super.submit(state, poseStack, collector, camera);
	}
}
