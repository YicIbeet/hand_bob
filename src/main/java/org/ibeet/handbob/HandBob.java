package org.ibeet.handbob;

import com.mojang.logging.LogUtils;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import org.slf4j.Logger;

/**
 * Hand Bob (手部摇晃).
 *
 * <p>Client-side only. Vanilla's View Bobbing option still controls the world
 * camera; this mod takes over the first-person hand bob completely and drives it
 * from {@link HandBobConfig}, independent of {@code options.viewBobbing}.</p>
 */
@Mod(value = HandBob.MOD_ID, dist = Dist.CLIENT)
public final class HandBob {

    public static final String MOD_ID = "hand_bob";

    private static final Logger LOGGER = LogUtils.getLogger();

    public HandBob(ModContainer modContainer) {
        modContainer.registerConfig(ModConfig.Type.CLIENT, HandBobConfig.SPEC);
        modContainer.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
        LOGGER.info("[hand_bob] v{} loaded - first-person hand bob is config-driven;"
                        + " vanilla View Bobbing still controls the world camera",
                HandBobMetadata.MOD_VERSION);
    }
}
