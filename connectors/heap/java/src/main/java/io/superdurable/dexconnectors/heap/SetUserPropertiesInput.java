// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import java.util.Map;

/** Overwrite selected properties for one Heap user. */
public final class SetUserPropertiesInput {
    /** Permanent user identity in this Heap environment. */
    public final String identity;

    /** Non-secret string properties to send to Heap. */
    public final Map<String, String> properties;

    /** Construct the typed Heap request. */
    @JsonCreator
    public SetUserPropertiesInput(
            @JsonProperty("identity") String identity,
            @JsonProperty("properties") Map<String, String> properties) {
        this.identity = identity == null ? "" : identity;
        this.properties = properties;
    }
}
