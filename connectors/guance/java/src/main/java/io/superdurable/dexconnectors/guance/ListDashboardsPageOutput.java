// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.guance;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of authorized dashboards. */
public final class ListDashboardsPageOutput {
    /** Identifiers and names in provider order. */
    public final List<DashboardMetadata> dashboards;

    /** Total number of matching dashboards. */
    public final long totalCount;

    /** One-based page index returned by Guance. */
    public final long pageIndex;

    /** Page size returned by Guance. */
    public final long pageSize;

    /** Restore the ListDashboardsPageOutput fields from the Dex payload. */
    @JsonCreator
    public ListDashboardsPageOutput(
            @JsonProperty("dashboards") List<DashboardMetadata> dashboards,
            @JsonProperty("totalCount") long totalCount,
            @JsonProperty("pageIndex") long pageIndex,
            @JsonProperty("pageSize") long pageSize) {
        this.dashboards = dashboards;
        this.totalCount = totalCount;
        this.pageIndex = pageIndex;
        this.pageSize = pageSize;
    }

    /** Public metadata for one dashboard. */
    public static final class DashboardMetadata {
        /** Stable provider identifier. */
        public final String uuid;

        /** Display name. */
        public final String name;

        /** Restore the DashboardMetadata fields from the Dex payload. */
        @JsonCreator
        public DashboardMetadata(
                @JsonProperty("uuid") String uuid, @JsonProperty("name") String name) {
            this.uuid = uuid;
            this.name = name;
        }
    }
}
