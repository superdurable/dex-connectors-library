// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** One page of cards from a board or a list. Supply exactly one source ID. */
public final class ListCardsInput {
    /** 24-character board ID when listing a board. */
    public final String boardId;

    /** 24-character list ID when listing a list. */
    public final String listId;

    /** Archive filter. Empty selects open. Other values are closed and all. */
    public final String status;

    /** Page size from 1 to 100. Zero selects 50. */
    public final int pageSize;

    /** The nextBefore cursor returned by the previous page. */
    public final String before;

    /** Exclusive upper due time, if supplied. */
    public final Rfc3339NanoTimestamp dueBefore;

    /** Inclusive lower due time, if supplied. */
    public final Rfc3339NanoTimestamp dueAfter;

    /** Filter by due date presence, if supplied. */
    public final Boolean hasDueDate;

    /** Filter by completion state, if supplied. */
    public final Boolean isDueComplete;

    /** Construct a ListCardsInput from its wire fields. */
    @JsonCreator
    public ListCardsInput(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("listId") String listId,
            @JsonProperty("status") String status,
            @JsonProperty("pageSize") int pageSize,
            @JsonProperty("before") String before,
            @JsonProperty("dueBefore") Rfc3339NanoTimestamp dueBefore,
            @JsonProperty("dueAfter") Rfc3339NanoTimestamp dueAfter,
            @JsonProperty("hasDueDate") Boolean hasDueDate,
            @JsonProperty("isDueComplete") Boolean isDueComplete) {
        this.boardId = boardId == null ? "" : boardId;
        this.listId = listId == null ? "" : listId;
        this.status = status == null ? "" : status;
        this.pageSize = pageSize;
        this.before = before == null ? "" : before;
        this.dueBefore = dueBefore;
        this.dueAfter = dueAfter;
        this.hasDueDate = hasDueDate;
        this.isDueComplete = isDueComplete;
    }
}
