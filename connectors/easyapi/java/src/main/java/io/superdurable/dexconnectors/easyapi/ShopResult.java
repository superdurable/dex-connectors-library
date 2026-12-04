// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.annotation.*;

/** Invoicing service metadata returned by EasyAPI. */
public final class ShopResult {
    /** Positive EasyAPI company identifier. */
    public final long shopId;

    /** Registered company name. */
    public final String name;

    /** Service state. One is active, zero expired, and minus one inactive. */
    public final long apiState;

    /** Local service expiry time, or an empty string when absent. */
    public final String endTime;

    /** Construct ShopResult from its wire fields. */
    @JsonCreator
    public ShopResult(
            @JsonProperty("shopId") long shopId,
            @JsonProperty("name") String name,
            @JsonProperty("apiState") long apiState,
            @JsonProperty("endTime") String endTime) {
        this.shopId = shopId;
        this.name = name;
        this.apiState = apiState;
        this.endTime = endTime;
    }
}
