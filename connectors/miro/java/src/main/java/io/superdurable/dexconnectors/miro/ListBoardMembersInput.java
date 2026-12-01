// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Selects one offset page of board members. */
public final class ListBoardMembersInput {
    /** Miro board ID. */
    public final String boardId;
    /** Zero-based page start. */
    public final long offset;
    /** Member count from 1 to 50. */
    public final long limit;

    /**
     * Construct this value from its Miro fields.
     *
     * @param boardId Miro board ID.
     * @param offset Zero-based page start.
     * @param limit Member count from 1 to 50.
     */
    @JsonCreator
    public ListBoardMembersInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("offset") long offset,
            @JsonProperty("limit") long limit) {
        this.boardId = boardId == null ? "" : boardId;
        this.offset = offset;
        this.limit = limit;
    }
}
