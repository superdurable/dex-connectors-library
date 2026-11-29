// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.seventeentrack;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One page of registered shipments in provider order. */
public final class TrackedShipmentPage {
    /** One-based page number returned by 17TRACK. */
    public final long pageNumber;

    /** Total number of matching registered shipments. */
    public final long total;

    /** At most 40 registered shipment records. */
    public final java.util.List<TrackedShipment> shipments;

    /** Restore the projected shipment data from Dex. */
    @JsonCreator
    public TrackedShipmentPage(
            @JsonProperty("pageNumber") long pageNumber,
            @JsonProperty("total") long total,
            @JsonProperty("shipments") java.util.List<TrackedShipment> shipments) {
        this.pageNumber = pageNumber;
        this.total = total;
        this.shipments =
                java.util.Collections.unmodifiableList(new java.util.ArrayList<>(shipments));
    }
}
