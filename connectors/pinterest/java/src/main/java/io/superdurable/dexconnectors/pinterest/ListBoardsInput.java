// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed ListBoardsInput for Pinterest board and Pin queries. */
public final class ListBoardsInput {
    /** Maximum entries from 1 to 250. Zero selects 25. */
    public final long pageSize;

    /** Opaque cursor from the previous page. Blank starts the first page. */
    public final String bookmark;

    /** Construct the ListBoardsInput value. */
    @JsonCreator
    public ListBoardsInput(
            @JsonProperty("pageSize") long pageSize, @JsonProperty("bookmark") String bookmark) {
        this.pageSize = pageSize;
        this.bookmark = bookmark == null ? "" : bookmark;
    }
}
