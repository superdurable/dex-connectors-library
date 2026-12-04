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

/** One observed card action from the watched board. */
public final class CardChangedEvent {
    /** Board ID as recorded by Trello. */
    public final String boardId;

    /** Board name when recorded. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String boardName;

    /** Trello action ID. */
    public final String actionId;

    /** The Trello action type, such as updateCard or commentCard. */
    public final String actionType;

    /** UTC time of the action. */
    public final Rfc3339NanoTimestamp occurredAt;

    /** Member who performed the action when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String memberCreatorId;

    /** Public member profile when returned. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final MemberReference memberCreator;

    /** Card as recorded in the action. */
    public final ActionCard card;

    /** List as recorded in the action. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final ActionList list;

    /** Source list if the action recorded a move. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final ActionList listBefore;

    /** Destination list if the action recorded a move. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final ActionList listAfter;

    /** Sorted fields changed by an update. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> changedFields;

    /** Comment text on a comment action. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String commentText;

    /** Construct a CardChangedEvent from its wire fields. */
    @JsonCreator
    public CardChangedEvent(
            @JsonProperty("boardId") String boardId,
            @JsonProperty("boardName") String boardName,
            @JsonProperty("actionId") String actionId,
            @JsonProperty("actionType") String actionType,
            @JsonProperty("occurredAt") Rfc3339NanoTimestamp occurredAt,
            @JsonProperty("memberCreatorId") String memberCreatorId,
            @JsonProperty("memberCreator") MemberReference memberCreator,
            @JsonProperty("card") ActionCard card,
            @JsonProperty("list") ActionList list,
            @JsonProperty("listBefore") ActionList listBefore,
            @JsonProperty("listAfter") ActionList listAfter,
            @JsonProperty("changedFields") List<String> changedFields,
            @JsonProperty("commentText") String commentText) {
        this.boardId = boardId == null ? "" : boardId;
        this.boardName = boardName == null ? "" : boardName;
        this.actionId = actionId == null ? "" : actionId;
        this.actionType = actionType == null ? "" : actionType;
        this.occurredAt = occurredAt;
        this.memberCreatorId = memberCreatorId == null ? "" : memberCreatorId;
        this.memberCreator = memberCreator;
        this.card = card;
        this.list = list;
        this.listBefore = listBefore;
        this.listAfter = listAfter;
        this.changedFields =
                changedFields == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(changedFields));
        this.commentText = commentText == null ? "" : commentText;
    }
}
