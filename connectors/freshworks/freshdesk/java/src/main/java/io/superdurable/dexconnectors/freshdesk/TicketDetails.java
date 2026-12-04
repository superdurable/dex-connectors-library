// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The ticket, its requester, and its first conversations. */
public final class TicketDetails {
    /** Full ticket. */
    public final Ticket ticket;

    /** Embedded contact when supplied. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final TicketRequester requester;

    /** Conversations in chronological order. */
    public final List<TicketConversation> conversations;

    /** Whether another conversation page exists. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean hasMoreConversations;

    /** Construct the TicketDetails value. */
    @JsonCreator
    public TicketDetails(
            @JsonProperty("ticket") Ticket ticket,
            @JsonProperty("requester") TicketRequester requester,
            @JsonProperty("conversations") List<TicketConversation> conversations,
            @JsonProperty("hasMoreConversations") boolean hasMoreConversations) {
        this.ticket = ticket;
        this.requester = requester;
        this.conversations =
                conversations == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(conversations));
        this.hasMoreConversations = hasMoreConversations;
    }
}
