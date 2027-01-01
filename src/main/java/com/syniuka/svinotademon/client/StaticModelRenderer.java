package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.SvinotaDemon;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Entity;

/** Неподвижная модель; без модели (лавочка) ничего не рисует. */
public class StaticModelRenderer<T extends Entity> extends EntityRenderer<T, TractorRenderState> {
	private static final Identifier TEXTURE =
			Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "textures/entity/white.png");

	private final TriangleModel model;

	/** Насколько модель поднимается при дыхании; 0 для неживых вещей. */
	private final float breath;

	public StaticModelRenderer(EntityRendererProvider.Context context, String name) {
		this(context, name, 0.0F);
	}

	public StaticModelRenderer(EntityRendererProvider.Context context, String name, float breath) {
		super(context);
		this.breath = breath;
		model = name == null ? null : TriangleModel.load("/assets/svinotademon/models/" + name + ".tris");
	}

	@Override
	public TractorRenderState createRenderState() {
		return new TractorRenderState();
	}

	@Override
	public void extractRenderState(T entity, TractorRenderState state, float partialTick) {
		super.extractRenderState(entity, state, partialTick);
		state.yRot = entity.getYRot();
	}

	@Override
	public void submit(TractorRenderState state, PoseStack poseStack, SubmitNodeCollector collector,
			CameraRenderState camera) {
		if (model != null) {
			int light = state.lightCoords;
			poseStack.pushPose();
			poseStack.mulPose(Axis.YP.rotationDegrees(-state.yRot));
			if (breath > 0.0F) {
				poseStack.scale(1.0F, 1.0F + breath * (float) Math.sin(state.ageInTicks * 0.08F), 1.0F);
			}
			for (String part : model.partNames()) {
				collector.submitCustomGeometry(poseStack, RenderTypes.entityCutout(TEXTURE),
						(pose, consumer) -> model.render(part, pose, consumer, light, OverlayTexture.NO_OVERLAY));
			}
			poseStack.popPose();
		}
		super.submit(state, poseStack, collector, camera);
	}
}
