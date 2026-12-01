// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One observed version from Freshdesk's ticket list. */
public final class TicketChangedEvent {
    /** Whether the ticket was created or updated. */
    public final TicketChangeKind changeKind;

    /** The ticket as listed. Use getTicket to read its description and conversations. */
    public final Ticket ticket;

    /** Restore or construct the event payload. */
    @JsonCreator
    public TicketChangedEvent(
            @JsonProperty("changeKind") TicketChangeKind changeKind,
            @JsonProperty("ticket") Ticket ticket) {
        this.changeKind = changeKind;
        this.ticket = ticket;
    }
}
