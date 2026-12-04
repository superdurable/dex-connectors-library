// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identifiers for one authorized waybill. */
public final class QueryTrackingInput {
    /** CarrierCode is the uppercase code from KuaidiBird's official carrier table. */
    public final String carrierCode;

    /** TrackingNumber is the carrier waybill number, at most 30 characters. */
    public final String trackingNumber;

    /** Construct the QueryTrackingInput wire value. */
    @JsonCreator
    public QueryTrackingInput(
            @JsonProperty("carrierCode") String carrierCode,
            @JsonProperty("trackingNumber") String trackingNumber) {
        this.carrierCode = carrierCode == null ? "" : carrierCode;
        this.trackingNumber = trackingNumber == null ? "" : trackingNumber;
    }
}
