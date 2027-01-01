package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.SvinotaDemon;
import com.syniuka.svinotademon.entity.NpcEntity;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/** Рисует персонажа из треугольников; позы задают наследники. */
public abstract class NpcRenderer<T extends NpcEntity> extends EntityRenderer<T, NpcRenderState> {
	private static final Identifier TEXTURE =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "textures/entity/white.png");

	private final float scale;

	protected NpcRenderer(EntityRendererProvider.Context context, float scale) {
		super(context);
		this.scale = scale;
		shadowRadius = scale * 0.4F;
	}

	protected static TriangleModel model(String name) {
		return TriangleModel.load("/assets/svinotademon/models/" + name + ".tris");
	}

	protected abstract TriangleModel modelFor(NpcRenderState state);

	/** Поза всего тела. */
	protected void animateBody(NpcRenderState state, PoseStack poseStack) {
	}

	/** Поза отдельной части. */
	protected void animatePart(String part, NpcRenderState state, PoseStack poseStack) {
	}

	protected static void rotate(PoseStack poseStack, float x, float y, float z, float xDeg, float yDeg, float zDeg) {
		poseStack.translate(x, y, z);
		poseStack.mulPose(Axis.ZP.rotationDegrees(zDeg));
		poseStack.mulPose(Axis.YP.rotationDegrees(yDeg));
		poseStack.mulPose(Axis.XP.rotationDegrees(xDeg));
		poseStack.translate(-x, -y, -z);
	}

	@Override
	public NpcRenderState createRenderState() {
		return new NpcRenderState();
	}

	@Override
	public void extractRenderState(T entity, NpcRenderState state, float partialTick) {
		super.extractRenderState(entity, state, partialTick);
		state.bodyRot = Mth.rotLerp(partialTick, entity.yBodyRotO, entity.yBodyRot);
		state.yRot = Mth.wrapDegrees(Mth.rotLerp(partialTick, entity.yHeadRotO, entity.yHeadRot) - state.bodyRot);
		state.walkAnimationPos = entity.walkAnimation.position(partialTick);
		state.walkAnimationSpeed = entity.walkAnimation.speed(partialTick);
		state.action = entity.getAction();
		state.talking = entity.isTalking();
		state.hasRedOverlay = entity.hurtTime > 0;
	}

	@Override
	public void submit(NpcRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		int light = state.lightCoords;
		int overlay = OverlayTexture.pack(0.0F, state.hasRedOverlay);
		TriangleModel model = modelFor(state);

		poseStack.pushPose();
		poseStack.mulPose(Axis.YP.rotationDegrees(-state.bodyRot));
		poseStack.scale(scale, scale, scale);
		animateBody(state, poseStack);
		for (String part : model.partNames()) {
			poseStack.pushPose();
			animatePart(part, state, poseStack);
			collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
					(pose, consumer) -> model.render(part, pose, consumer, light, overlay));
			poseStack.popPose();
		}
		poseStack.popPose();

		super.submit(state, poseStack, collector, camera);
	}
}
