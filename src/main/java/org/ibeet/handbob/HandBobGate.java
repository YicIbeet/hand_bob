package org.ibeet.handbob;

/**
 * Single decision point for whether the hand bob transform is applied.
 *
 * <p>Pure logic (no Minecraft types) so {@code tools/selftest/HandBobGateSelfTest}
 * can compile it alone and assert the full truth table offline. The gate is:</p>
 *
 * <pre>
 * enabled &amp;&amp; (viewBobbingOn || applyWhenViewBobbingOff) &amp;&amp; strength &gt; 0
 * </pre>
 *
 * <p>{@code viewBobbingOn} is the game's View Bobbing option: when it is on the
 * {@code applyWhenViewBobbingOff} value is irrelevant; when it is off the hand bob
 * only runs if {@code applyWhenViewBobbingOff} is true.</p>
 */
public final class HandBobGate {

    private HandBobGate() {
    }

    public static boolean shouldApply(boolean enabled, boolean viewBobbingOn,
                                      boolean applyWhenViewBobbingOff, double strength) {
        if (!enabled || strength <= 0.0D) {
            return false;
        }
        return viewBobbingOn || applyWhenViewBobbingOff;
    }
}
