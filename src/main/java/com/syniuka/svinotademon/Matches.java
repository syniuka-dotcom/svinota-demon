package com.syniuka.svinotademon;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.network.chat.Component;

/**
 * Спички: достаются в левую руку, а прежний предмет временно уходит в инвентарь.
 * Номер ячейки, куда он ушёл, записан в самих спичках.
 */
public final class Matches {
	private static final String SLOT = "svinota_return_slot";

	public static boolean is(ItemStack stack) {
		return stack.is(ModContent.MATCHES);
	}

	/** Нажатие H: достать спички или убрать обратно. */
	public static void toggle(ServerPlayer player) {
		Inventory inventory = player.getInventory();
		if (is(player.getOffhandItem())) {
			use(player);
			return;
		}
		// Если спички лежат где-то в инвентаре, убираем их, чтобы не плодить копии.
		for (int i = 0; i < inventory.getContainerSize(); i++) {
			if (is(inventory.getItem(i))) {
				inventory.setItem(i, ItemStack.EMPTY);
			}
		}
		ItemStack previous = player.getOffhandItem();
		int slot = -1;
		if (!previous.isEmpty()) {
			slot = inventory.getFreeSlot();
			if (slot < 0) {
				player.sendOverlayMessage(Component.translatable("message.svinotademon.inventory_full"));
				return;
			}
			inventory.setItem(slot, previous.copy());
		}
		ItemStack matches = new ItemStack(ModContent.MATCHES);
		CompoundTag tag = new CompoundTag();
		tag.putInt(SLOT, slot);
		matches.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
		player.setItemInHand(InteractionHand.OFF_HAND, matches);
	}

	/** Спички потрачены (или убраны): прежний предмет возвращается в левую руку. */
	public static void use(ServerPlayer player) {
		InteractionHand hand = is(player.getOffhandItem()) ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
		ItemStack matches = player.getItemInHand(hand);
		if (!is(matches)) {
			return;
		}
		int slot = matches.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY)
				.copyTag().getIntOr(SLOT, -1);
		player.setItemInHand(hand, ItemStack.EMPTY);

		Inventory inventory = player.getInventory();
		if (hand == InteractionHand.OFF_HAND && slot >= 0 && !inventory.getItem(slot).isEmpty()) {
			player.setItemInHand(hand, inventory.getItem(slot));
			inventory.setItem(slot, ItemStack.EMPTY);
		}
	}
}
