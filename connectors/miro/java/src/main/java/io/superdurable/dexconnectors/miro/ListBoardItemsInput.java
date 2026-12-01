// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonInclude;

/** Selects a cursor page of board items. */
public final class ListBoardItemsInput {
    /** Miro board ID. */
    public final String boardId;
    /** Previous page cursor, or blank to start. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;
    /** Item count from 10 to 50. */
    public final long limit;

    /**
     * Construct this value from its Miro fields.
     *
     * @param boardId Miro board ID.
     * @param cursor Previous page cursor, or blank to start.
     * @param limit Item count from 10 to 50.
     */
    @JsonCreator
    public ListBoardItemsInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("cursor") String cursor,
            @JsonProperty("limit") long limit) {
        this.boardId = boardId == null ? "" : boardId;
        this.cursor = cursor == null ? "" : cursor;
        this.limit = limit;
    }
}
