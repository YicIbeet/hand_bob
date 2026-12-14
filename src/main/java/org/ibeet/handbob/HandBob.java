package org.ibeet.handbob;

import com.mojang.logging.LogUtils;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import org.slf4j.Logger;

/**
 * Hand Bob (手部摇晃) —— 1.18.2 / Forge 40.3.11，纯客户端。
 *
 * <p>原版「视角摇晃」仍然控制世界相机；第一人称手部 bob 由本模组配置接管，
 * 只在 {@link HandBobConfig#APPLY_WHEN_VIEW_BOBBING_OFF} 处受原版开关影响。</p>
 *
 * <p>1.18.2 的 {@code @Mod} 没有 {@code dist} 元素，所以入口只做「注册客户端配置」这件
 * 与客户端/服务端都无关的事；客户端专属逻辑不在这里出现，专用服务器加载本模组也不会
 * 去解析客户端类。手部 bob 本身由 {@code mixin} 包下两个 client mixin 完成。</p>
 */
@Mod(HandBob.MOD_ID)
public final class HandBob {

    public static final String MOD_ID = "hand_bob";

    private static final Logger LOGGER = LogUtils.getLogger();

    public HandBob() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, HandBobConfig.SPEC);
        LOGGER.info("[hand_bob] v{} loaded - first-person hand bob is config-driven;"
                        + " vanilla View Bobbing still controls the world camera",
                HandBobMetadata.MOD_VERSION);
    }
}
