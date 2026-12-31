package fr.ateliers1896.meubles;

import fr.ateliers1896.Ateliers1896;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Une fleche du clavier, la pincette en main. 0 a 3 : avant, arriere, gauche, droite. 4, 5 : monter, descendre. 6, 7 : tourner. */
public record Geste(int sens) implements CustomPacketPayload {
	public static final Type<Geste> TYPE = new Type<>(Ateliers1896.id("geste"));
	public static final StreamCodec<RegistryFriendlyByteBuf, Geste> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Geste::sens, Geste::new);

	@Override
	public Type<? extends CustomPacketPayload> type() {
		return TYPE;
	}
}
