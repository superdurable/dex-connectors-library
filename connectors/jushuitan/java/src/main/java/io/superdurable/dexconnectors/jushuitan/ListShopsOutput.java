// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Shop page returned by Jushuitan. */
public final class ListShopsOutput {
    /** One-based page index. */
    public final long pageIndex;

    /** Requested shop count, 1–100. */
    public final long pageSize;

    /** Whether another page is available. */
    public final boolean hasNext;

    /** Shops in provider order. */
    public final List<Shop> shops;

    /** Restore this shop metadata from Dex. */
    @JsonCreator
    public ListShopsOutput(
            @JsonProperty("pageIndex") long pageIndex,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("hasNext") boolean hasNext,
            @JsonProperty("shops") List<Shop> shops) {
        this.pageIndex = pageIndex;
        this.pageSize = pageSize;
        this.hasNext = hasNext;
        this.shops = Collections.unmodifiableList(new ArrayList<>(shops));
    }
}
