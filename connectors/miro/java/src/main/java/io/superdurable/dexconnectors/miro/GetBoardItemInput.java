// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Selects an item on one board. */
public final class GetBoardItemInput {
    /** Miro board ID. */
    public final String boardId;
    /** Stable Miro item ID. */
    public final String itemId;

    /**
     * Construct this value from its Miro fields.
     *
     * @param boardId Miro board ID.
     * @param itemId Stable Miro item ID.
     */
    @JsonCreator
    public GetBoardItemInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("itemId") String itemId) {
        this.boardId = boardId == null ? "" : boardId;
        this.itemId = itemId == null ? "" : itemId;
    }
}
