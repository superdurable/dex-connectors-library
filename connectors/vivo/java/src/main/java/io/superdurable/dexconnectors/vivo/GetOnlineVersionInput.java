// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import com.fasterxml.jackson.annotation.*;

/** Selection for the published app version. */
public final class GetOnlineVersionInput {
    /** Android package identifier. */
    public final String packageName;

    /** Construct the selection used by Dex. */
    @JsonCreator
    public GetOnlineVersionInput(@JsonProperty("packageName") String packageName) {
        this.packageName = packageName;
    }
}
