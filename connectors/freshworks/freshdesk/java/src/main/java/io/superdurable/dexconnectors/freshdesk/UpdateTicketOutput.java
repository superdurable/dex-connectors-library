// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The ticket after the requested change. */
public final class UpdateTicketOutput {
    /** Current ticket. */
    public final Ticket ticket;

    /** Whether every change was present before writing. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean wasAlreadyApplied;

    /** Construct the UpdateTicketOutput value. */
    @JsonCreator
    public UpdateTicketOutput(
            @JsonProperty("ticket") Ticket ticket,
            @JsonProperty("wasAlreadyApplied") boolean wasAlreadyApplied) {
        this.ticket = ticket;
        this.wasAlreadyApplied = wasAlreadyApplied;
    }
}
