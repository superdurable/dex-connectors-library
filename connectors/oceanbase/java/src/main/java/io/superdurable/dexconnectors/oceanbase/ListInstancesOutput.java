// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListInstancesOutput contains one page and the provider's total count. */
public final class ListInstancesOutput {
    /** Items contains this page's instances. */
    public final List<InstanceInfo> items;

    /** Total is the total number of accessible instances in the project. */
    public final long total;

    /** PageNumber is the requested one-based page. */
    public final long pageNumber;

    /** PageSize is the requested maximum number of instances. */
    public final long pageSize;

    /**
     * Restore the declared fields from Dex.
     *
     * @param items Items contains this page's instances.
     * @param total Total is the total number of accessible instances in the project.
     * @param pageNumber PageNumber is the requested one-based page.
     * @param pageSize PageSize is the requested maximum number of instances.
     */
    @JsonCreator
    public ListInstancesOutput(
            @JsonProperty("items") List<InstanceInfo> items,
            @JsonProperty("total") long total,
            @JsonProperty("pageNumber") long pageNumber,
            @JsonProperty("pageSize") long pageSize) {
        this.items = items;
        this.total = total;
        this.pageNumber = pageNumber;
        this.pageSize = pageSize;
    }
}
