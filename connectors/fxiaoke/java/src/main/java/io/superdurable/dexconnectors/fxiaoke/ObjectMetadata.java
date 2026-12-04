// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fxiaoke;

import com.fasterxml.jackson.annotation.*;

/** Names and availability of a single CRM object. */
public final class ObjectMetadata {
    /** Stable CRM object API name. */
    public final String apiName;

    /** Localized display name of the object. */
    public final String displayName;

    /** Whether the object is available. */
    public final boolean active;

    /** Construct the public metadata for one object. */
    @JsonCreator
    public ObjectMetadata(
            @JsonProperty("apiName") String apiName,
            @JsonProperty("displayName") String displayName,
            @JsonProperty("active") boolean active) {
        this.apiName = apiName;
        this.displayName = displayName;
        this.active = active;
    }
}
