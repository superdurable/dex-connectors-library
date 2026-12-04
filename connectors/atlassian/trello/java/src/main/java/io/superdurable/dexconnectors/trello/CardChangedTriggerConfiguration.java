// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Watched board for a cardChanged binding. */
public final class CardChangedTriggerConfiguration {
    /** 24-character Trello board ID or eight-character board short link. */
    public final String boardId;

    /** Require a board ID or short link without surrounding whitespace. */
    @JsonCreator
    public CardChangedTriggerConfiguration(@JsonProperty("boardId") String boardId) {
        if (boardId == null
                || (!CardRecords.validId(boardId)
                        && !CardRecords.SHORT_LINK.matcher(boardId).matches()))
            throw new IllegalArgumentException("cardChanged needs a Trello board ID or short link");
        this.boardId = boardId;
    }
}
