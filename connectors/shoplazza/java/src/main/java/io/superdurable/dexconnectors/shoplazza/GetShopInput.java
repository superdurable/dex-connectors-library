// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.annotation.JsonCreator;

/** Request metadata for the connected store. */
public final class GetShopInput {
    /** Construct a shop query without additional parameters. */
    @JsonCreator
    public GetShopInput() {}

    /** Serialize the parameterless query as an empty JSON object. */
    @com.fasterxml.jackson.annotation.JsonValue
    public java.util.Map<String, Object> asObject() {
        return java.util.Collections.emptyMap();
    }
}
