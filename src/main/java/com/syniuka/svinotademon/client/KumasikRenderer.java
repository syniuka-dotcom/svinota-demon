package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.entity.KumasikEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

public class KumasikRenderer extends EntityRenderer<KumasikEntity, KumasikRenderState> {
	private static final Identifier TEXTURE =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "textures/entity/white.png");
	private static final float NECK_HEIGHT = 1.52F;

	private final TriangleModel model = TriangleModel.load("/assets/svinotademon/models/kumasik.tris");

	public KumasikRenderer(EntityRendererProvider.Context context) {
		super(context);
		shadowRadius = 0.5F;
	}

	@Override
	public KumasikRenderState createRenderState() {
		return new KumasikRenderState();
	}

	@Override
	public void extractRenderState(KumasikEntity entity, KumasikRenderState state, float partialTick) {
		super.extractRenderState(entity, state, partialTick);
		state.bodyRot = Mth.rotLerp(partialTick, entity.yBodyRotO, entity.yBodyRot);
		state.yRot = Mth.wrapDegrees(Mth.rotLerp(partialTick, entity.yHeadRotO, entity.yHeadRot) - state.bodyRot);
		state.xRot = entity.getXRot(partialTick);
		state.hasRedOverlay = entity.hurtTime > 0 || entity.deathTime > 0;
	}

	@Override
	public void submit(KumasikRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		int light = state.lightCoords;
		int overlay = OverlayTexture.pack(0.0F, state.hasRedOverlay);

		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.bodyRot));
		for (String part : model.partNames()) {
			poseStack.pushPose();
			if (part.equals("head")) {
				poseStack.translate(0.0F, NECK_HEIGHT, 0.0F);
				poseStack.mulPose(Axis.YP.rotationDegrees(-state.yRot));
				poseStack.mulPose(Axis.XP.rotationDegrees(state.xRot));
				poseStack.translate(0.0F, -NECK_HEIGHT, 0.0F);
			}
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, overlay));
			poseStack.popPose();
		}
		poseStack.popPose();

		super.submit(state, poseStack, collector, camera);
	}
}
