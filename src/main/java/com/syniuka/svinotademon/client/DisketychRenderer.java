package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.syniuka.svinotademon.entity.DisketychEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.util.Mth;

public class DisketychRenderer extends NpcRenderer<DisketychEntity> {
	private final TriangleModel normal = model("disketych");
	private final TriangleModel crying = model("disketych_cry");

	public DisketychRenderer(EntityRendererProvider.Context context) {
		super(context, 1.5F);
	}

	@Override
	protected TriangleModel modelFor(NpcRenderState state) {
		return state.action == DisketychEntity.CRYING ? crying : normal;
	}

	@Override
	protected void animateBody(NpcRenderState state, PoseStack poseStack) {
		float time = state.ageInTicks;
		if (state.action == DisketychEntity.CRYING) {
			// Всхлипывает.
			poseStack.translate(Mth.sin(time * 1.8F) * 0.02F, 0.0F, 0.0F);
			rotate(poseStack, 0.0F, 0.0F, 0.0F, 8.0F, 0.0F, 0.0F);
		} else {
			// Подпрыгивает и покачивается.
			float speed = state.talking ? 0.5F : 0.15F;
			poseStack.translate(0.0F, Math.abs(Mth.sin(time * speed)) * 0.12F, 0.0F);
			rotate(poseStack, 0.0F, 0.0F, 0.0F, 0.0F, 0.0F, Mth.sin(time * speed) * 7.0F);
		}
	}
}
