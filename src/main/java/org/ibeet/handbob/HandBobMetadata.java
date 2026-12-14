package org.ibeet.handbob;

/**
 * Single source of truth for the version string.
 *
 * <p>Must match {@code gradle.properties} {@code mod_version}; 1.18.2 线版本号与
 * 1.21.1 的 1.0.0 对等。</p>
 */
public final class HandBobMetadata {

    public static final String MOD_VERSION = "1.0.0";

    private HandBobMetadata() {
    }
}
