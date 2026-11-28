// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import com.fasterxml.jackson.annotation.*;

/** Page selection for the shop query. */
public final class ListShopsInput {
    /** Zero-based page number, at most one million. */
    public final long page;

    /** Requested shop count, 1–100. Zero selects 30. */
    public final long pageSize;

    /** Restore this page selection from Dex. */
    @JsonCreator
    public ListShopsInput(
            @JsonProperty("page") long page, @JsonProperty("pageSize") long pageSize) {
        this.page = page;
        this.pageSize = pageSize;
    }
}
