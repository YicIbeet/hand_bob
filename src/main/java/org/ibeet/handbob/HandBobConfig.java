package org.ibeet.handbob;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Client config for Hand Bob.
 *
 * <p>The first-person hand bob is controlled only by these values. The vanilla
 * {@code options.bobView} option still controls the world camera; it only
 * gates the hand through {@link #APPLY_WHEN_VIEW_BOBBING_OFF}.</p>
 *
 * <p>1.18.2 用的是 {@code ForgeConfigSpec}（NeoForge 的 {@code ModConfigSpec} 是它的分支），
 * 键名 / 默认值 / 语义与 1.21.1 的 1.0.0 完全一致；配置文件仍是
 * {@code config/hand_bob-client.toml}。</p>
 */
public final class HandBobConfig {

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue ENABLED;
    public static final ForgeConfigSpec.BooleanValue APPLY_WHEN_VIEW_BOBBING_OFF;
    public static final ForgeConfigSpec.DoubleValue STRENGTH;
    public static final ForgeConfigSpec.BooleanValue ROTATIONS;

    static {
        ForgeConfigSpec.Builder builder = new ForgeConfigSpec.Builder();
        ENABLED = builder
                .comment("Controls first-person hand bobbing independently of View Bobbing. false = no hand bob.")
                .define("enabled", true);
        APPLY_WHEN_VIEW_BOBBING_OFF = builder
                .comment("Apply Hand Bob when the game's View Bobbing is disabled."
                        + " false = no hand bob while View Bobbing is off; it still works when View Bobbing is on.")
                .define("apply_when_view_bobbing_off", true);
        STRENGTH = builder
                .comment("Hand bob amplitude multiplier. 0 = no motion, 1 = vanilla amplitude.")
                .defineInRange("strength", 1.0D, 0.0D, 1.0D);
        ROTATIONS = builder
                .comment("Also apply the vanilla Z/X rotations. false = translation only.")
                .define("rotations", true);
        SPEC = builder.build();
    }

    private HandBobConfig() {
    }
}
