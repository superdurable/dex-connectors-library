// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fiftyonetracking;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Aggregate counters returned by FiftyOneTracking. */
public final class ShipmentStatusCounts {
    /** Parcels awaiting their first lookup. */
    public final long pending;

    /** Parcels without a carrier result. */
    public final long notFound;

    /** Parcels in transit. */
    public final long inTransit;

    /** Parcels ready for pickup. */
    public final long pickup;

    /** Delivered parcels. */
    public final long delivered;

    /** Parcels beyond the tracking window. */
    public final long expired;

    /** Parcels whose delivery attempt failed. */
    public final long undelivered;

    /** Parcels with an exceptional delivery status. */
    public final long exception;

    /** Restore the aggregate result from Dex. */
    @JsonCreator
    public ShipmentStatusCounts(
            @JsonProperty("pending") long pending,
            @JsonProperty("notFound") long notFound,
            @JsonProperty("inTransit") long inTransit,
            @JsonProperty("pickup") long pickup,
            @JsonProperty("delivered") long delivered,
            @JsonProperty("expired") long expired,
            @JsonProperty("undelivered") long undelivered,
            @JsonProperty("exception") long exception) {
        this.pending = pending;
        this.notFound = notFound;
        this.inTransit = inTransit;
        this.pickup = pickup;
        this.delivered = delivered;
        this.expired = expired;
        this.undelivered = undelivered;
        this.exception = exception;
    }
}
