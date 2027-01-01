package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.syniuka.svinotademon.entity.KabanchikEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.util.Mth;

public class KabanchikRenderer extends NpcRenderer<KabanchikEntity> {
	private final TriangleModel model = model("kabanchik");

	public KabanchikRenderer(EntityRendererProvider.Context context) {
		super(context, 1.4F);
	}

	@Override
	protected TriangleModel modelFor(NpcRenderState state) {
		return model;
	}

	/** Гопак: встаёт на задние ноги, приседает и кружится. */
	@Override
	protected void animateBody(NpcRenderState state, PoseStack poseStack) {
		if (state.action != KabanchikEntity.DANCING) {
			return;
		}
		float beat = state.ageInTicks * 0.4F;
		// Раз в несколько тактов делает полный оборот.
		float cycle = state.ageInTicks % 120.0F;
		if (cycle > 90.0F) {
			poseStack.mulPose(Axis.YP.rotationDegrees((cycle - 90.0F) * 12.0F));
		}
		poseStack.translate(0.0F, Math.abs(Mth.sin(beat)) * 0.18F, 0.0F);
		rotate(poseStack, 0.0F, 0.30F, -0.22F, -62.0F, 0.0F, Mth.sin(beat) * 6.0F);
	}

	@Override
	protected void animatePart(String part, NpcRenderState state, PoseStack poseStack) {
		if (!part.startsWith("leg_")) {
			return;
		}
		boolean front = part.charAt(4) == 'f';
		boolean left = part.charAt(5) == 'l';
		float x = left ? 0.17F : -0.17F;
		float z = front ? 0.17F : -0.24F;
		float angle;
		if (state.action == KabanchikEntity.DANCING) {
			float kick = Mth.sin(state.ageInTicks * 0.4F) * (left ? 1.0F : -1.0F);
			// Передние ноги разводит в стороны, задними выбрасывает коленца.
			angle = front ? -20.0F + kick * 20.0F : 62.0F - Math.max(0.0F, kick) * 75.0F;
			float spread = front ? (left ? 45.0F : -45.0F) : 0.0F;
			rotate(poseStack, x, 0.30F, z, angle, 0.0F, spread);
			return;
		}
		float swing = Mth.cos(state.walkAnimationPos * 1.2F) * Math.min(state.walkAnimationSpeed, 1.0F) * 45.0F;
		angle = front == left ? swing : -swing;
		rotate(poseStack, x, 0.30F, z, angle, 0.0F, 0.0F);
	}
}
