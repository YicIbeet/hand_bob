package org.ibeet.handbob;

/**
 * Single source of truth for the version string.
 *
 * <p>Must match {@code gradle.properties} {@code mod_version} and
 * {@code release.json} {@code version}.</p>
 */
public final class HandBobMetadata {

    public static final String MOD_VERSION = "1.0.0";

    private HandBobMetadata() {
    }
}
