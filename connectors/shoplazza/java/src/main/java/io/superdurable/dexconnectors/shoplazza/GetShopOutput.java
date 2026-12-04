// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.annotation.*;

/** Identity and currency metadata for one store. */
public final class GetShopOutput {
    /** Positive signed 64-bit store ID. */
    public final long id;

    /** Store display name. */
    public final String name;

    /** Public store domain. */
    public final String domain;

    /** Three-byte billing currency code. */
    public final String currency;

    /** Construct the store metadata returned to Dex. */
    @JsonCreator
    public GetShopOutput(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("domain") String domain,
            @JsonProperty("currency") String currency) {
        this.id = id;
        this.name = name;
        this.domain = domain;
        this.currency = currency;
    }
}
