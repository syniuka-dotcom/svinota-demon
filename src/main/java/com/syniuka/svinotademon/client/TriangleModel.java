package com.syniuka.svinotademon.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Модель из цветных треугольников, разбитая на части (голова, тело, руки, ноги). */
public class TriangleModel {
	private record Triangle(float[] p, float nx, float ny, float nz, int color) {}

	private final Map<String, List<Triangle>> parts = new HashMap<>();

	public static TriangleModel load(String path) {
		TriangleModel model = new TriangleModel();
		try (InputStream in = TriangleModel.class.getResourceAsStream(path);
				BufferedReader reader = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
			String line;
			while ((line = reader.readLine()) != null) {
				String[] s = line.split(" ");
				float[] p = new float[9];
				for (int i = 0; i < 9; i++) {
					p[i] = Float.parseFloat(s[i + 1]);
				}
				float ux = p[3] - p[0], uy = p[4] - p[1], uz = p[5] - p[2];
				float vx = p[6] - p[0], vy = p[7] - p[1], vz = p[8] - p[2];
				float nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
				float length = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
				if (length < 1.0E-9F) {
					continue;
				}
				int color = 0xFF000000 | Integer.parseInt(s[10], 16);
				model.parts.computeIfAbsent(s[0], key -> new ArrayList<>())
						.add(new Triangle(p, nx / length, ny / length, nz / length, color));
			}
		} catch (IOException e) {
			throw new IllegalStateException("Не удалось прочитать модель " + path, e);
		}
		return model;
	}

	public Iterable<String> partNames() {
		return parts.keySet();
	}

	public void render(String part, PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay) {
		for (Triangle t : parts.get(part)) {
			// Игра рисует четырёхугольники, поэтому последнюю вершину повторяем.
			for (int i : new int[] {0, 1, 2, 2}) {
				consumer.addVertex(pose, t.p[i * 3], t.p[i * 3 + 1], t.p[i * 3 + 2])
						.setColor(t.color)
						.setUv(0.5F, 0.5F)
						.setOverlay(overlay)
						.setLight(light)
						.setNormal(pose, t.nx, t.ny, t.nz);
			}
		}
	}
}
