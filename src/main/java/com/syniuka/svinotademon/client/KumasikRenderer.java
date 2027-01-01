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
	private static final float SCALE = 1.3F;

	private final TriangleModel model = TriangleModel.load("/assets/svinotademon/models/kumasik.tris");

	public KumasikRenderer(EntityRendererProvider.Context context) {
		super(context);
		shadowRadius = 0.65F;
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
		state.walkAnimationPos = entity.walkAnimation.position(partialTick);
		state.walkAnimationSpeed = entity.walkAnimation.speed(partialTick);
		state.talking = entity.getTalkTicks() > 0;
		state.hasRedOverlay = entity.hurtTime > 0 || entity.deathTime > 0;
	}

	/** Поворачивает часть тела вокруг её сустава. Углы в градусах. */
	private static void animate(String part, KumasikRenderState state, PoseStack poseStack) {
		float time = state.ageInTicks;
		float breath = Mth.sin(time * 0.08F);
		float walk = Mth.cos(state.walkAnimationPos * 0.6662F) * Math.min(state.walkAnimationSpeed, 1.0F) * 40.0F;
		float talk = state.talking ? 1.0F : 0.0F;

		switch (part) {
			case "head" -> {
				float nod = talk * Mth.sin(time * 0.7F) * 5.0F;
				rotate(poseStack, 0.0F, NECK_HEIGHT + breath * 0.006F, 0.0F, state.xRot + nod, -state.yRot, 0.0F);
			}
			case "arm_left" -> rotate(poseStack, 0.22F, 1.38F, 0.0F,
					-walk - talk * (8.0F + Mth.sin(time * 0.23F) * 6.0F), 0.0F, breath * 2.0F);
			// Правой рукой жестикулирует, когда говорит.
			case "arm_right" -> rotate(poseStack, -0.22F, 1.38F, 0.0F,
					walk - talk * (45.0F + Mth.sin(time * 0.35F) * 18.0F), 0.0F, -breath * 2.0F);
			case "leg_left" -> rotate(poseStack, 0.12F, 0.86F, 0.0F, walk, 0.0F, 0.0F);
			case "leg_right" -> rotate(poseStack, -0.12F, 0.86F, 0.0F, -walk, 0.0F, 0.0F);
			default -> poseStack.translate(0.0F, breath * 0.004F, 0.0F);
		}
	}

	private static void rotate(PoseStack poseStack, float x, float y, float z, float xDeg, float yDeg, float zDeg) {
		poseStack.translate(x, y, z);
		poseStack.mulPose(Axis.ZP.rotationDegrees(zDeg));
		poseStack.mulPose(Axis.YP.rotationDegrees(yDeg));
		poseStack.mulPose(Axis.XP.rotationDegrees(xDeg));
		poseStack.translate(-x, -y, -z);
	}

	@Override
	public void submit(KumasikRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		int light = state.lightCoords;
		int overlay = OverlayTexture.pack(0.0F, state.hasRedOverlay);

		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.bodyRot));
		poseStack.scale(SCALE, SCALE, SCALE);
		for (String part : model.partNames()) {
			poseStack.pushPose();
			animate(part, state, poseStack);
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, overlay));
			poseStack.popPose();
		}
		poseStack.popPose();

		super.submit(state, poseStack, collector, camera);
	}
}
