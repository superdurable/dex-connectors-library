// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Shop page returned by Wangdian. */
public final class ListShopsOutput {
    /** Total number of enabled shops. */
    public final long total;

    /** Next zero-based page, or zero at the end. */
    public final long nextPage;

    /** Shops in provider order. */
    public final List<ShopSummary> shops;

    /** Restore this shop metadata from Dex. */
    @JsonCreator
    public ListShopsOutput(
            @JsonProperty("total") long total,
            @JsonProperty("nextPage") long nextPage,
            @JsonProperty("shops") List<ShopSummary> shops) {
        this.total = total;
        this.nextPage = nextPage;
        this.shops = Collections.unmodifiableList(new ArrayList<>(shops));
    }
}
