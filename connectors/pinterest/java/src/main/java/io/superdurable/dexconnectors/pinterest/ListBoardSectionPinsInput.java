// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed ListBoardSectionPinsInput for Pinterest board and Pin queries. */
public final class ListBoardSectionPinsInput {
    /** Numeric identity of the containing board. */
    public final String boardId;

    /** Numeric board section identity. */
    public final String sectionId;

    /** Maximum entries from 1 to 250. Zero selects 25. */
    public final long pageSize;

    /** Opaque cursor from the previous page. Blank starts the first page. */
    public final String bookmark;

    /** Construct the ListBoardSectionPinsInput value. */
    @JsonCreator
    public ListBoardSectionPinsInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("sectionId") String sectionId,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("bookmark") String bookmark) {
        this.boardId = boardId == null ? "" : boardId;
        this.sectionId = sectionId == null ? "" : sectionId;
        this.pageSize = pageSize;
        this.bookmark = bookmark == null ? "" : bookmark;
    }
}
