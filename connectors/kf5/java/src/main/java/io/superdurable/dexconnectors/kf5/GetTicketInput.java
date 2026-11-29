// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.annotation.*;

/** KF5 ticket lookup input. */
public final class GetTicketInput {
    /** Positive provider identifier. */
    public final long ticketID;

    /** Restore the ticket fields from Dex. */
    @JsonCreator
    public GetTicketInput(@JsonProperty("ticketID") long ticketID) {
        this.ticketID = ticketID;
    }
}
