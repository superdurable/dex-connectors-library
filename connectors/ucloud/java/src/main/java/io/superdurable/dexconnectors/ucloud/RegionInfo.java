// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.annotation.*;

/** A region and availability zone visible to the connected account. */
public final class RegionInfo {
    /** Signed provider region identifier. */
    public final long regionId;

    /** Provider display name. */
    public final String regionName;

    /** Whether the provider marks this region as the default. */
    public final boolean isDefault;

    /** Provider bitmap, which may be empty. */
    public final String bitMaps;

    /** Provider region code. */
    public final String region;

    /** Availability zone code. */
    public final String zone;

    /** Construct a region using its provider fields. */
    @JsonCreator
    public RegionInfo(
            @JsonProperty("regionId") long regionId,
            @JsonProperty("regionName") String regionName,
            @JsonProperty("isDefault") boolean isDefault,
            @JsonProperty("bitMaps") String bitMaps,
            @JsonProperty("region") String region,
            @JsonProperty("zone") String zone) {
        this.regionId = regionId;
        this.regionName = regionName;
        this.isDefault = isDefault;
        this.bitMaps = bitMaps;
        this.region = region;
        this.zone = zone;
    }
}
