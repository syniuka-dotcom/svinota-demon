package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.syniuka.svinotademon.entity.DriverEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.util.Mth;

public class DriverRenderer extends NpcRenderer<DriverEntity> {
	private final TriangleModel model = model("driver");

	public DriverRenderer(EntityRendererProvider.Context context) {
		super(context, 1.3F);
	}

	@Override
	protected TriangleModel modelFor(NpcRenderState state) {
		return model;
	}

	@Override
	protected void animateBody(NpcRenderState state, PoseStack poseStack) {
		if (state.action == DriverEntity.LAUGHING) {
			poseStack.translate(0.0F, Math.abs(Mth.sin(state.ageInTicks * 0.9F)) * 0.04F, 0.0F);
		} else if (state.action == DriverEntity.FALLEN) {
			// Падает на спину и трясётся от смеха.
			poseStack.translate(Mth.sin(state.ageInTicks * 1.6F) * 0.03F, 0.2F, 0.0F);
			rotate(poseStack, 0.0F, 0.0F, 0.0F, -88.0F, 0.0F, 0.0F);
		}
	}

	@Override
	protected void animatePart(String part, NpcRenderState state, PoseStack poseStack) {
		float time = state.ageInTicks;
		float breath = Mth.sin(time * 0.08F);
		float laugh = Mth.sin(time * 0.9F);
		boolean left = part.endsWith("left");
		float side = left ? 1.0F : -1.0F;

		if (part.equals("head")) {
			float pitch = state.action == DriverEntity.LAUGHING ? -15.0F + laugh * 8.0F
					: state.talking ? Mth.sin(time * 0.7F) * 5.0F : 0.0F;
			rotate(poseStack, 0.0F, 1.52F, 0.0F, pitch, -state.yRot, 0.0F);
		} else if (part.startsWith("arm")) {
			float x = side * 0.22F;
			switch (state.action) {
				case DriverEntity.RIDING -> rotate(poseStack, x, 1.38F, 0.0F, -60.0F, 0.0F, 0.0F);
				// Правой показывает пальцем, левой держится за живот.
				case DriverEntity.LAUGHING -> rotate(poseStack, x, 1.38F, 0.0F,
						left ? -35.0F + laugh * 5.0F : -90.0F + laugh * 4.0F, 0.0F, left ? -20.0F : 0.0F);
				case DriverEntity.FALLEN -> rotate(poseStack, x, 1.38F, 0.0F, -50.0F + laugh * 35.0F * side, 0.0F, 0.0F);
				default -> rotate(poseStack, x, 1.38F, 0.0F,
						state.talking && !left ? -50.0F + Mth.sin(time * 0.35F) * 15.0F : 0.0F, 0.0F, side * breath * 2.0F);
			}
		} else if (part.startsWith("leg")) {
			if (state.action == DriverEntity.RIDING) {
				rotate(poseStack, side * 0.12F, 0.86F, 0.0F, -85.0F, 0.0F, 0.0F);
			} else if (state.action == DriverEntity.FALLEN) {
				rotate(poseStack, side * 0.12F, 0.86F, 0.0F, -30.0F + laugh * 30.0F * side, 0.0F, 0.0F);
			}
		}
	}
}
