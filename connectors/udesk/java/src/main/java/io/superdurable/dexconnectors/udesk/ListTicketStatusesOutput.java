// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Ticket statuses in provider order, including an empty list when none match. */
public final class ListTicketStatusesOutput {
    /** Statuses in the order returned by Udesk. */
    public final List<TicketStatus> statuses;

    /** Bind the ticket statuses returned by the query. */
    @JsonCreator
    public ListTicketStatusesOutput(@JsonProperty("statuses") List<TicketStatus> statuses) {
        this.statuses = Objects.requireNonNull(statuses);
    }
}
