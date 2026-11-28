// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.annotation.*;

/** Shop metadata returned by Jushuitan. */
public final class Shop {
    /** ERP shop identifier. */
    public final long shopId;

    /** Shop display name. */
    public final String name;

    /** Platform name reported by Jushuitan. */
    public final String site;

    /** Restore this shop metadata from Dex. */
    @JsonCreator
    public Shop(
            @JsonProperty("shopId") long shopId,
            @JsonProperty("name") String name,
            @JsonProperty("site") String site) {
        this.shopId = shopId;
        this.name = name;
        this.site = site;
    }
}
