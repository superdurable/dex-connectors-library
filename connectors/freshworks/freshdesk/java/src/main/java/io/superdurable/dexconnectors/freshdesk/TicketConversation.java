// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Reply or note on a Freshdesk ticket. */
public final class TicketConversation {
    /** Freshdesk conversation ID. */
    public final long id;

    /** Containing ticket ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long ticketId;

    /** Agent or contact ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long userId;

    /** Freshdesk conversation type. */
    public final long source;

    /** Whether only agents can see the conversation. */
    public final boolean isPrivate;

    /** Whether the conversation came from outside the portal. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isIncoming;

    /** Plain-text body. */
    public final String body;

    /** Whether the body was truncated. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isBodyTruncated;

    /** Creation time in UTC. */
    public final String createdAt;

    /** Construct the TicketConversation value. */
    @JsonCreator
    public TicketConversation(
            @JsonProperty("id") long id,
            @JsonProperty("ticketId") long ticketId,
            @JsonProperty("userId") long userId,
            @JsonProperty("source") long source,
            @JsonProperty("isPrivate") boolean isPrivate,
            @JsonProperty("isIncoming") boolean isIncoming,
            @JsonProperty("body") String body,
            @JsonProperty("isBodyTruncated") boolean isBodyTruncated,
            @JsonProperty("createdAt") String createdAt) {
        this.id = id;
        this.ticketId = ticketId;
        this.userId = userId;
        this.source = source;
        this.isPrivate = isPrivate;
        this.isIncoming = isIncoming;
        this.body = body;
        this.isBodyTruncated = isBodyTruncated;
        this.createdAt = createdAt;
    }
}
