package org.ibeet.handbob.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Cancels the vanilla hand-only bob inside {@code GameRenderer#renderItemInHand}.
 *
 * <p>Hand Bob owns the first-person hand bob completely; the world camera
 * {@code bobView} call in {@code renderLevel} is deliberately left untouched, so
 * the vanilla View Bobbing option still controls the world.</p>
 *
 * <p><b>为什么有两个 @Redirect：</b>1.18.2 / Forge 的生产运行时把方法名重映射成 SRG
 * （成品 jar 里就是 {@code m_109120_} / {@code m_109138_}，可从
 * {@code joined-1.18.2-…-srg.jar} 核对），而 ForgeGradle 6 不重映射 mixin 注解里的
 * 字符串。所以同一个注入点写两份：官方名供开发环境（{@code runClient}），SRG 名供实机；
 * 两份都 {@code require = 0}，未命中的那份只跳过、不报错。实机是否真的生效，靠
 * 「视角摇晃开 + strength=0 手部纹丝不动」这条用例判定。</p>
 */
@Mixin(GameRenderer.class)
public abstract class GameRendererMixin {

    /** 开发环境（official mappings）：1.18.2 源码里这两个名字都存在。 */
    @Redirect(method = "renderItemInHand",
            remap = false, require = 0,
            at = @At(value = "INVOKE",
                    target = "Lnet/minecraft/client/renderer/GameRenderer;bobView(Lcom/mojang/blaze3d/vertex/PoseStack;F)V"))
    private void handbob$skipVanillaHandBobDev(GameRenderer instance, PoseStack poseStack, float partialTick) {
        // No-op: ItemInHandRendererMixin applies the hand bob from HandBobConfig.
    }

    /** 生产环境（SRG）：{@code renderItemInHand} = m_109120_，{@code bobView} = m_109138_。 */
    @Redirect(method = "m_109120_",
            remap = false, require = 0,
            at = @At(value = "INVOKE",
                    target = "Lnet/minecraft/client/renderer/GameRenderer;m_109138_(Lcom/mojang/blaze3d/vertex/PoseStack;F)V"))
    private void handbob$skipVanillaHandBob(GameRenderer instance, PoseStack poseStack, float partialTick) {
        // No-op: 同 Dev 版本，运行时方法名为 SRG。
    }
}
