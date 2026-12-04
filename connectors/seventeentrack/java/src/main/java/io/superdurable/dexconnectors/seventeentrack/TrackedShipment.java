// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.seventeentrack;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Tracking statuses for one registered shipment. */
public final class TrackedShipment {
    /** Registered tracking number. */
    public final String number;

    /** Numeric carrier code. */
    public final long carrier;

    /** Latest package status. */
    public final String packageStatus;

    /** Provider tracking status. */
    public final String trackingStatus;

    /** Restore the projected shipment data from Dex. */
    @JsonCreator
    public TrackedShipment(
            @JsonProperty("number") String number,
            @JsonProperty("carrier") long carrier,
            @JsonProperty("packageStatus") String packageStatus,
            @JsonProperty("trackingStatus") String trackingStatus) {
        this.number = number;
        this.carrier = carrier;
        this.packageStatus = packageStatus;
        this.trackingStatus = trackingStatus;
    }
}
