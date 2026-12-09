package org.ibeet.handbob.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Cancels the vanilla hand-only bob inside {@code GameRenderer#renderItemInHand}.
 *
 * <p>Hand Bob now owns the first-person hand bob completely; the world camera
 * {@code bobView} call in {@code renderLevel} is deliberately left untouched, so
 * the vanilla View Bobbing option still controls the world.</p>
 */
@Mixin(GameRenderer.class)
public abstract class GameRendererMixin {

    @Redirect(method = "renderItemInHand",
            at = @At(value = "INVOKE",
                    target = "Lnet/minecraft/client/renderer/GameRenderer;bobView(Lcom/mojang/blaze3d/vertex/PoseStack;F)V"))
    private void handbob$skipVanillaHandBob(GameRenderer instance, PoseStack poseStack, float partialTick) {
        // No-op: ItemInHandRendererMixin applies the hand bob from HandBobConfig.
    }
}
