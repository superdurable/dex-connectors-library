// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import com.fasterxml.jackson.annotation.*;

/** Provider result for the owned app ID. */
public final class LookupAppIDOutput {
    /** Android package identifier. */
    public final String packageName;

    /** Positive ID of the owned app, or zero for an unmatched package. */
    public final long appID;

    /** Construct the result used by Dex. */
    @JsonCreator
    public LookupAppIDOutput(
            @JsonProperty("packageName") String packageName, @JsonProperty("appID") long appID) {
        this.packageName = packageName;
        this.appID = appID;
    }
}
