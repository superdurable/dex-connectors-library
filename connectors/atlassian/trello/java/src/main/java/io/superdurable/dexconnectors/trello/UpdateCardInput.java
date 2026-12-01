// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Absolute changes to a Trello card. Supply at least one change. */
public final class UpdateCardInput {
    /** Target card ID. */
    public final String cardId;

    /** Destination list. Blank leaves the list unchanged. */
    public final String listId;

    /** Destination board. Supply its list ID as well. */
    public final String boardId;

    /** Top, bottom, or a positive number. Blank leaves it to Trello. */
    public final String position;

    /** Archive with true, reopen with false, or leave unchanged with null. */
    public final Boolean isClosed;

    /** New due date. Omit when clearing the date. */
    public final Rfc3339NanoTimestamp due;

    /** Whether to clear the current due date. */
    public final boolean shouldClearDue;

    /** New completion state. Null leaves it unchanged. */
    public final Boolean isDueComplete;

    /** Replacement labels. Empty clears the labels. Null leaves them unchanged. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final List<String> labelIds;

    /** Labels to append to the current set. */
    public final List<String> addLabelIds;

    /** Labels to remove from the current set. */
    public final List<String> removeLabelIds;

    /** Replacement members. Empty clears the members. Null leaves them unchanged. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final List<String> memberIds;

    /** Construct a UpdateCardInput from its wire fields. */
    @JsonCreator
    public UpdateCardInput(
            @JsonProperty("cardId") String cardId,
            @JsonProperty("listId") String listId,
            @JsonProperty("boardId") String boardId,
            @JsonProperty("position") String position,
            @JsonProperty("isClosed") Boolean isClosed,
            @JsonProperty("due") Rfc3339NanoTimestamp due,
            @JsonProperty("shouldClearDue") boolean shouldClearDue,
            @JsonProperty("isDueComplete") Boolean isDueComplete,
            @JsonProperty("labelIds") List<String> labelIds,
            @JsonProperty("addLabelIds") List<String> addLabelIds,
            @JsonProperty("removeLabelIds") List<String> removeLabelIds,
            @JsonProperty("memberIds") List<String> memberIds) {
        this.cardId = cardId == null ? "" : cardId;
        this.listId = listId == null ? "" : listId;
        this.boardId = boardId == null ? "" : boardId;
        this.position = position == null ? "" : position;
        this.isClosed = isClosed;
        this.due = due;
        this.shouldClearDue = shouldClearDue;
        this.isDueComplete = isDueComplete;
        this.labelIds =
                labelIds == null ? null : Collections.unmodifiableList(new ArrayList<>(labelIds));
        this.addLabelIds =
                addLabelIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(addLabelIds));
        this.removeLabelIds =
                removeLabelIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(removeLabelIds));
        this.memberIds =
                memberIds == null ? null : Collections.unmodifiableList(new ArrayList<>(memberIds));
    }
}
