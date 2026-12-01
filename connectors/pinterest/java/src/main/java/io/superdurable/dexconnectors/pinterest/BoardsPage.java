// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed BoardsPage for Pinterest board and Pin queries. */
public final class BoardsPage {
    /** Boards in provider order. */
    public final List<Board> boards;

    /** Cursor for the following page, or blank on the last page. */
    public final String nextBookmark;

    /** Construct the BoardsPage value. */
    @JsonCreator
    public BoardsPage(
            @JsonProperty("boards") List<Board> boards,
            @JsonProperty("nextBookmark") String nextBookmark) {
        this.boards =
                boards == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(boards));
        this.nextBookmark = nextBookmark == null ? "" : nextBookmark;
    }
}
