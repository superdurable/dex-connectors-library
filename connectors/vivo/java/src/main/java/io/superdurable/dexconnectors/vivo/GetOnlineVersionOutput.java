// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import com.fasterxml.jackson.annotation.*;

/** Provider result for the published app version. */
public final class GetOnlineVersionOutput {
    /** Android package identifier. */
    public final String packageName;

    /** Published version name. */
    public final String versionName;

    /** Published Android version code. */
    public final long versionCode;

    /** Construct the result used by Dex. */
    @JsonCreator
    public GetOnlineVersionOutput(
            @JsonProperty("packageName") String packageName,
            @JsonProperty("versionName") String versionName,
            @JsonProperty("versionCode") long versionCode) {
        this.packageName = packageName;
        this.versionName = versionName;
        this.versionCode = versionCode;
    }
}
