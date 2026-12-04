// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Identifies a ticket and bounds the first conversation page. */
public final class GetTicketInput {
    /** Positive Freshdesk ticket ID. */
    public final long ticketId;

    /** Maximum conversations from 1 through 20. Zero selects 10. */
    public final int conversationLimit;

    /** Construct the GetTicketInput value. */
    @JsonCreator
    public GetTicketInput(
            @JsonProperty("ticketId") long ticketId,
            @JsonProperty("conversationLimit") int conversationLimit) {
        this.ticketId = ticketId;
        this.conversationLimit = conversationLimit;
    }
}
