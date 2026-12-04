// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListProjectsOutput contains one page and the provider's total count. */
public final class ListProjectsOutput {
    /** Items contains this page's projects. */
    public final List<ProjectInfo> items;

    /** Total is the total number of accessible projects. */
    public final long total;

    /** Page is the requested one-based page. */
    public final long page;

    /** PageSize is the requested maximum number of projects. */
    public final long pageSize;

    /**
     * Restore the declared fields from Dex.
     *
     * @param items Items contains this page's projects.
     * @param total Total is the total number of accessible projects.
     * @param page Page is the requested one-based page.
     * @param pageSize PageSize is the requested maximum number of projects.
     */
    @JsonCreator
    public ListProjectsOutput(
            @JsonProperty("items") List<ProjectInfo> items,
            @JsonProperty("total") long total,
            @JsonProperty("page") long page,
            @JsonProperty("pageSize") long pageSize) {
        this.items = items;
        this.total = total;
        this.page = page;
        this.pageSize = pageSize;
    }
}
