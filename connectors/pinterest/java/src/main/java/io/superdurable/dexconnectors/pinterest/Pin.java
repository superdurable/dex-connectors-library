// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed Pin for Pinterest board and Pin queries. */
public final class Pin {
    /** Numeric Pinterest identity. */
    public final String id;

    /** Numeric identity of the containing board. */
    public final String boardId;

    /** Pin title, blank when absent. */
    public final String title;

    /** Construct the Pin value. */
    @JsonCreator
    public Pin(
            @JsonProperty("id") String id,
            @JsonProperty("boardId") String boardId,
            @JsonProperty("title") String title) {
        this.id = id == null ? "" : id;
        this.boardId = boardId == null ? "" : boardId;
        this.title = title == null ? "" : title;
    }
}
