// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.honor;

import com.fasterxml.jackson.annotation.*;

/** Selection for the owned app ID. */
public final class LookupAppIDInput {
    /** Android package identifier. */
    public final String packageName;

    /** Construct the selection used by Dex. */
    @JsonCreator
    public LookupAppIDInput(@JsonProperty("packageName") String packageName) {
        this.packageName = packageName;
    }
}
