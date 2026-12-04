// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The ticket Freshdesk created. */
public final class CreateTicketOutput {
    /** Created ticket. */
    public final Ticket ticket;

    /** Construct the CreateTicketOutput value. */
    @JsonCreator
    public CreateTicketOutput(@JsonProperty("ticket") Ticket ticket) {
        this.ticket = ticket;
    }
}
