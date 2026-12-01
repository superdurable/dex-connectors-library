// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A created card reference and the requested card name and list. */
public final class CreateCardOutput {
    /** Created card ID when confirmed. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cardId;

    /** Requested card name. */
    public final String name;

    /** Requested list ID. */
    public final String listId;

    /** Destination board ID when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String boardId;

    /** Eight-character link code when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String shortLink;

    /** Full card URL when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;

    /** Short card URL when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String shortUrl;

    /** Construct a CreateCardOutput from its wire fields. */
    @JsonCreator
    public CreateCardOutput(
            @JsonProperty("cardId") String cardId,
            @JsonProperty("name") String name,
            @JsonProperty("listId") String listId,
            @JsonProperty("boardId") String boardId,
            @JsonProperty("shortLink") String shortLink,
            @JsonProperty("url") String url,
            @JsonProperty("shortUrl") String shortUrl) {
        this.cardId = cardId == null ? "" : cardId;
        this.name = name == null ? "" : name;
        this.listId = listId == null ? "" : listId;
        this.boardId = boardId == null ? "" : boardId;
        this.shortLink = shortLink == null ? "" : shortLink;
        this.url = url == null ? "" : url;
        this.shortUrl = shortUrl == null ? "" : shortUrl;
    }
}
