// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** The first page of accessible zones and the total number matching the query. */
public final class ZonesPage {
    /** Up to 100 zones in provider order. */
    public final List<Zone> zones;

    /** Number of matching zones across all pages. */
    public final long totalCount;

    /** Bind the returned zones and provider count. */
    @JsonCreator
    public ZonesPage(
            @JsonProperty("zones") List<Zone> zones, @JsonProperty("totalCount") long totalCount) {
        this.zones = Objects.requireNonNull(zones);
        this.totalCount = totalCount;
    }
}
