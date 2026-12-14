package org.ibeet.handbob.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Vector3f;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.ItemInHandRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.util.Mth;
import org.ibeet.handbob.HandBobConfig;
import org.ibeet.handbob.HandBobGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Applies the first-person hand bob from {@link HandBobConfig}, independent of
 * the vanilla View Bobbing option except for
 * {@link HandBobConfig#APPLY_WHEN_VIEW_BOBBING_OFF}.
 *
 * <p>Vanilla's hand-only {@code bobView} is cancelled by {@link GameRendererMixin};
 * the world camera bob in {@code renderLevel} is not touched. We hook the hand
 * renderer itself, after {@code bobHurt} and before the internal look-lag
 * transforms, so the transform order matches vanilla.</p>
 *
 * <p>1.18.2 适配点：{@code options.bobView} 是 public boolean 字段（不是
 * {@code OptionInstance}）；没有 {@code com.mojang.math.Axis}，旋转走
 * {@code Vector3f.ZP/XP.rotationDegrees(...)}（返回 {@code Quaternion}）。
 * 方法选择器同时写官方名与 SRG 名（{@code renderHandsWithItems} = {@code m_109314_}），
 * 与 {@link GameRendererMixin} 同因：生产运行时是 SRG。</p>
 */
@Mixin(ItemInHandRenderer.class)
public abstract class ItemInHandRendererMixin {

    @Inject(method = {"renderHandsWithItems", "m_109314_"},
            at = @At("HEAD"), remap = false, require = 1)
    private void handbob$applyHandBob(float partialTicks, PoseStack poseStack,
                                      MultiBufferSource.BufferSource buffer, LocalPlayer player,
                                      int combinedLight, CallbackInfo ci) {
        double strength = HandBobConfig.STRENGTH.get();
        if (!HandBobGate.shouldApply(
                HandBobConfig.ENABLED.get(),
                Minecraft.getInstance().options.bobView,
                HandBobConfig.APPLY_WHEN_VIEW_BOBBING_OFF.get(),
                strength)) {
            return;
        }
        float strengthF = (float) strength;

        // Same math as GameRenderer#bobView, scaled by the config strength.
        float f = player.walkDist - player.walkDistO;
        float f1 = -(player.walkDist + f * partialTicks);
        float f2 = Mth.lerp(partialTicks, player.oBob, player.bob) * strengthF;
        poseStack.translate(
                Mth.sin(f1 * (float) Math.PI) * f2 * 0.5F,
                -Math.abs(Mth.cos(f1 * (float) Math.PI) * f2),
                0.0F
        );
        if (HandBobConfig.ROTATIONS.get()) {
            poseStack.mulPose(Vector3f.ZP.rotationDegrees(Mth.sin(f1 * (float) Math.PI) * f2 * 3.0F));
            poseStack.mulPose(Vector3f.XP.rotationDegrees(
                    Math.abs(Mth.cos(f1 * (float) Math.PI - 0.2F) * f2) * 5.0F));
        }
    }
}
