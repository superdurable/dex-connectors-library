// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed ListBoardSectionsInput for Pinterest board and Pin queries. */
public final class ListBoardSectionsInput {
    /** Numeric identity of the containing board. */
    public final String boardId;

    /** Maximum entries from 1 to 250. Zero selects 25. */
    public final long pageSize;

    /** Opaque cursor from the previous page. Blank starts the first page. */
    public final String bookmark;

    /** Construct the ListBoardSectionsInput value. */
    @JsonCreator
    public ListBoardSectionsInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("bookmark") String bookmark) {
        this.boardId = boardId == null ? "" : boardId;
        this.pageSize = pageSize;
        this.bookmark = bookmark == null ? "" : bookmark;
    }
}
