// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import com.fasterxml.jackson.annotation.*;

/** Shop metadata returned by Wangdian. */
public final class ShopSummary {
    /** Exact decimal provider shop ID, including leading zeros. */
    public final String id;

    /** Shop code assigned by the ERP. */
    public final String number;

    /** Shop display name. */
    public final String name;

    /** Platform identifier. */
    public final long platformID;

    /** Provider authorization state from zero through three. */
    public final long authorizationState;

    /** Restore this shop metadata from Dex. */
    @JsonCreator
    public ShopSummary(
            @JsonProperty("id") String id,
            @JsonProperty("number") String number,
            @JsonProperty("name") String name,
            @JsonProperty("platformID") long platformID,
            @JsonProperty("authorizationState") long authorizationState) {
        this.id = id;
        this.number = number;
        this.name = name;
        this.platformID = platformID;
        this.authorizationState = authorizationState;
    }
}
