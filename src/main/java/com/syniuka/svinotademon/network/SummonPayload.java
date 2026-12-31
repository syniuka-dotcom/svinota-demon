package com.syniuka.svinotademon.network;

import com.syniuka.svinotademon.SvinotaDemon;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Клиент сообщает серверу, какую кнопку предмета нажали. */
public record SummonPayload(int item) implements CustomPacketPayload {
	public static final int MANGAL = 0;
	public static final int MATCHES = 1;
	public static final int KAPA = 2;

	public static final Type<SummonPayload> TYPE =
			new Type<>(Identifier.fromNamespaceAndPath(SvinotaDemon.MOD_ID, "summon"));
	public static final StreamCodec<RegistryFriendlyByteBuf, SummonPayload> CODEC =
			StreamCodec.composite(ByteBufCodecs.VAR_INT, SummonPayload::item, SummonPayload::new);

	@Override
	public Type<SummonPayload> type() {
		return TYPE;
	}
}
