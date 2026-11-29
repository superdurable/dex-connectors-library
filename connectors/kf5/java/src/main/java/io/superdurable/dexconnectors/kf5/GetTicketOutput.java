// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.annotation.*;

/** KF5 ticket metadata returned by the provider. */
public final class GetTicketOutput {
    /** Positive provider identifier. */
    public final long ticketID;

    /** Provider status. */
    public final String status;

    /** Provider priority. */
    public final String priority;

    /** Provider type. */
    public final String type;

    /** Provider created at. */
    public final String createdAt;

    /** Provider updated at. */
    public final String updatedAt;

    /** Restore the ticket fields from Dex. */
    @JsonCreator
    public GetTicketOutput(
            @JsonProperty("ticketID") long ticketID,
            @JsonProperty("status") String status,
            @JsonProperty("priority") String priority,
            @JsonProperty("type") String type,
            @JsonProperty("createdAt") String createdAt,
            @JsonProperty("updatedAt") String updatedAt) {
        this.ticketID = ticketID;
        this.status = status;
        this.priority = priority;
        this.type = type;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
    }
}
