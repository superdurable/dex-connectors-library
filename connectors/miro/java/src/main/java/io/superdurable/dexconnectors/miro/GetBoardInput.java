// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Selects a board by its ID. */
public final class GetBoardInput {
    /** Miro board ID from its URL. */
    public final String boardId;

    /**
     * Construct this value from its Miro fields.
     *
     * @param boardId Miro board ID from its URL.
     */
    @JsonCreator
    public GetBoardInput(
            @JsonProperty("boardId") String boardId) {
        this.boardId = boardId == null ? "" : boardId;
    }
}
