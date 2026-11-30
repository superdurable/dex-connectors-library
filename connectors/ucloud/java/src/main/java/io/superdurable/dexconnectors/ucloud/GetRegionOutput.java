// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.ucloud;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Regions and zones visible to the connected account. */
public final class GetRegionOutput {
    /** Regions in the order returned by UCloud. */
    public final List<RegionInfo> regions;

    /** Bind the regions returned by the query. */
    @JsonCreator
    public GetRegionOutput(@JsonProperty("regions") List<RegionInfo> regions) {
        this.regions = Objects.requireNonNull(regions);
    }
}
