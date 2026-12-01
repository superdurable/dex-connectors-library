// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.annotation.*;

/** Typed GetBoardInput for Pinterest board and Pin queries. */
public final class GetBoardInput {
    /** Numeric identity of the containing board. */
    public final String boardId;

    /** Construct the GetBoardInput value. */
    @JsonCreator
    public GetBoardInput(@JsonProperty("boardId") String boardId) {
        this.boardId = boardId == null ? "" : boardId;
    }
}
