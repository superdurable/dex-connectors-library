// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.annotation.*;

import java.util.Map;

/** Overwrite selected properties for one Heap account. */
public final class SetAccountPropertiesInput {
    /** Permanent account identity in this Heap environment. */
    public final String accountId;

    /** Non-secret string properties to send to Heap. */
    public final Map<String, String> properties;

    /** Construct the typed Heap request. */
    @JsonCreator
    public SetAccountPropertiesInput(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("properties") Map<String, String> properties) {
        this.accountId = accountId == null ? "" : accountId;
        this.properties = properties;
    }
}
