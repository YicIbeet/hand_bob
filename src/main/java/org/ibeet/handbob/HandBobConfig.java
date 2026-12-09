package org.ibeet.handbob;

import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Client config for Hand Bob.
 *
 * <p>The first-person hand bob is controlled only by these values. The vanilla
 * {@code options.viewBobbing} option still controls the world camera; it only
 * gates the hand through {@link #APPLY_WHEN_VIEW_BOBBING_OFF}.</p>
 */
public final class HandBobConfig {

    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.BooleanValue APPLY_WHEN_VIEW_BOBBING_OFF;
    public static final ModConfigSpec.DoubleValue STRENGTH;
    public static final ModConfigSpec.BooleanValue ROTATIONS;

    static {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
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
