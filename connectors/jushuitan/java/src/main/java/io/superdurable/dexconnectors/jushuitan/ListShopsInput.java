// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.annotation.*;

/** Page selection for the shop query. */
public final class ListShopsInput {
    /** One-based page index. */
    public final long pageIndex;

    /** Requested shop count, 1–100. */
    public final long pageSize;

    /** Restore this page selection from Dex. */
    @JsonCreator
    public ListShopsInput(
            @JsonProperty("pageIndex") long pageIndex, @JsonProperty("pageSize") long pageSize) {
        this.pageIndex = pageIndex;
        this.pageSize = pageSize;
    }
}
