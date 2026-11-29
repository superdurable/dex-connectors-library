// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** An advertised Alibaba Cloud ECS region. */
public final class ECSRegion {
    /** Canonical ECS region ID. */
    public final String regionId;

    /** Provider-localized region name. */
    public final String localName;

    /** Public API host for the region. */
    public final String endpoint;

    /** Either available or soldOut. */
    public final String status;

    /** Construct the region result. */
    @JsonCreator
    public ECSRegion(
            @JsonProperty("regionId") String regionId,
            @JsonProperty("localName") String localName,
            @JsonProperty("endpoint") String endpoint,
            @JsonProperty("status") String status) {
        this.regionId = regionId == null ? "" : regionId;
        this.localName = localName == null ? "" : localName;
        this.endpoint = endpoint == null ? "" : endpoint;
        this.status = status == null ? "" : status;
    }
}
