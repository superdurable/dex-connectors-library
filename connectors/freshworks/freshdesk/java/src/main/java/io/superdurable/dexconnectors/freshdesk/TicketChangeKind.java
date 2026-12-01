// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonProperty;

/** Kind derived from the ticket's creation time and the committed cursor. */
public enum TicketChangeKind {
    /** Ticket created in the polling window. */
    @JsonProperty("created")
    CREATED,
    /** A new version of a previously created ticket. */
    @JsonProperty("updated")
    UPDATED
}
