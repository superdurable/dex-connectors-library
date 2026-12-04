// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sensorsdata;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of channel campaign metadata in provider order. */
public final class ListCampaignsOutput {
    /** Campaigns on this page. */
    public final List<Campaign> campaigns;

    /** Total campaign count across pages. */
    public final long totalRows;

    /** Total number of pages. */
    public final long totalPages;

    /** Page number reported by Sensors Data. */
    public final long pageNum;

    /** Page size reported by Sensors Data. */
    public final long pageSize;

    /** Restore the campaign page from a Dex result. */
    @JsonCreator
    public ListCampaignsOutput(
            @JsonProperty("campaigns") List<Campaign> campaigns,
            @JsonProperty("totalRows") long totalRows,
            @JsonProperty("totalPages") long totalPages,
            @JsonProperty("pageNum") long pageNum,
            @JsonProperty("pageSize") long pageSize) {
        this.campaigns =
                java.util.Collections.unmodifiableList(new java.util.ArrayList<>(campaigns));
        this.totalRows = totalRows;
        this.totalPages = totalPages;
        this.pageNum = pageNum;
        this.pageSize = pageSize;
    }

    /** Summary of one channel campaign. */
    public static final class Campaign {
        /** Provider campaign name. */
        public final String name;

        /** Number of links in the campaign. */
        public final long linkCount;

        /** Latest use time in provider format, empty when absent. */
        public final String latestUseTime;

        /** Restore one campaign from a Dex result. */
        @JsonCreator
        public Campaign(
                @JsonProperty("name") String name,
                @JsonProperty("linkCount") long linkCount,
                @JsonProperty("latestUseTime") String latestUseTime) {
            this.name = name;
            this.linkCount = linkCount;
            this.latestUseTime = latestUseTime;
        }
    }
}
