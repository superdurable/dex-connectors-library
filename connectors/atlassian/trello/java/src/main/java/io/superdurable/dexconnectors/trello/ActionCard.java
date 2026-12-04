// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Card snapshot recorded with the action. */
public final class ActionCard {
    /** Trello card ID. */
    public final String id;

    /** Name when recorded. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Link code when recorded. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String shortLink;

    /** Card number on its board when recorded. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long shortId;

    /** List ID when recorded. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String listId;

    /** Archive state when recorded. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isClosed;

    /** Construct a ActionCard from its wire fields. */
    @JsonCreator
    public ActionCard(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("shortLink") String shortLink,
            @JsonProperty("shortId") long shortId,
            @JsonProperty("listId") String listId,
            @JsonProperty("isClosed") Boolean isClosed) {
        this.id = id == null ? "" : id;
        this.name = name == null ? "" : name;
        this.shortLink = shortLink == null ? "" : shortLink;
        this.shortId = shortId;
        this.listId = listId == null ? "" : listId;
        this.isClosed = isClosed;
    }
}
