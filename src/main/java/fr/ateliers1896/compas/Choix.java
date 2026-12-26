package fr.ateliers1896.compas;

import fr.ateliers1896.Ateliers1896;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Le choix fait dans le menu, envoye au serveur. */
public record Choix(String forme, int hauteur) implements CustomPacketPayload {
	public static final Type<Choix> TYPE = new Type<>(Ateliers1896.id("choix"));
	public static final StreamCodec<RegistryFriendlyByteBuf, Choix> CODEC = StreamCodec.composite(ByteBufCodecs.stringUtf8(32), Choix::forme, ByteBufCodecs.VAR_INT, Choix::hauteur, Choix::new);

	@Override
	public Type<? extends CustomPacketPayload> type() {
		return TYPE;
	}
}
