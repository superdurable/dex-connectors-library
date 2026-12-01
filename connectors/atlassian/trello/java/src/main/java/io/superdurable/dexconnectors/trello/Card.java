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

/** A Trello card. The card's list represents its workflow state. */
public final class Card {
    /** 24-character card ID. */
    public final String id;

    /** Eight-character code in the card URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String shortLink;

    /** Card name. */
    public final String name;

    /** Card description on detail reads. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** Whether the description exceeded 16,384 Unicode characters. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isDescriptionTruncated;

    /** Board containing the card. */
    public final String boardId;

    /** List containing the card. */
    public final String listId;

    /** List name on a detail read. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String listName;

    /** Whether the card is archived. */
    public final boolean isClosed;

    /** Due time in UTC, if present. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp due;

    /** Whether the due date is marked complete. */
    public final boolean isDueComplete;

    /** Start date in UTC, if present. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp start;

    /** First fifty distinct label IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labelIds;

    /** First fifty label views. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<Label> labels;

    /** Whether the card has additional labels beyond the result limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean hasMoreLabels;

    /** First fifty member IDs. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> memberIds;

    /** First fifty member profiles on detail reads. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<MemberReference> members;

    /** Ordering position in the list. Smaller values appear first. */
    public final double position;

    /** Full card URL when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;

    /** Short card URL when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String shortUrl;

    /** Last activity time in UTC, if returned. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp lastActivityAt;

    /** Construct a Card from its wire fields. */
    @JsonCreator
    public Card(
            @JsonProperty("id") String id,
            @JsonProperty("shortLink") String shortLink,
            @JsonProperty("name") String name,
            @JsonProperty("description") String description,
            @JsonProperty("isDescriptionTruncated") boolean isDescriptionTruncated,
            @JsonProperty("boardId") String boardId,
            @JsonProperty("listId") String listId,
            @JsonProperty("listName") String listName,
            @JsonProperty("isClosed") boolean isClosed,
            @JsonProperty("due") Rfc3339NanoTimestamp due,
            @JsonProperty("isDueComplete") boolean isDueComplete,
            @JsonProperty("start") Rfc3339NanoTimestamp start,
            @JsonProperty("labelIds") List<String> labelIds,
            @JsonProperty("labels") List<Label> labels,
            @JsonProperty("hasMoreLabels") boolean hasMoreLabels,
            @JsonProperty("memberIds") List<String> memberIds,
            @JsonProperty("members") List<MemberReference> members,
            @JsonProperty("position") double position,
            @JsonProperty("url") String url,
            @JsonProperty("shortUrl") String shortUrl,
            @JsonProperty("lastActivityAt") Rfc3339NanoTimestamp lastActivityAt) {
        this.id = id == null ? "" : id;
        this.shortLink = shortLink == null ? "" : shortLink;
        this.name = name == null ? "" : name;
        this.description = description == null ? "" : description;
        this.isDescriptionTruncated = isDescriptionTruncated;
        this.boardId = boardId == null ? "" : boardId;
        this.listId = listId == null ? "" : listId;
        this.listName = listName == null ? "" : listName;
        this.isClosed = isClosed;
        this.due = due;
        this.isDueComplete = isDueComplete;
        this.start = start;
        this.labelIds =
                labelIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(labelIds));
        this.labels =
                labels == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(labels));
        this.hasMoreLabels = hasMoreLabels;
        this.memberIds =
                memberIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(memberIds));
        this.members =
                members == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(members));
        this.position = position;
        this.url = url == null ? "" : url;
        this.shortUrl = shortUrl == null ? "" : shortUrl;
        this.lastActivityAt = lastActivityAt;
    }
}
