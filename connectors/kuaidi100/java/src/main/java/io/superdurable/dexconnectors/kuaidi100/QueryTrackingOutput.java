// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Tracking events in provider order for one waybill. */
public final class QueryTrackingOutput {
    /** CarrierCode is the provider-confirmed carrier code. */
    public final String carrierCode;

    /** TrackingNumber is the provider-confirmed waybill number. */
    public final String trackingNumber;

    /** State is the provider's open state code; unknown future codes are preserved. */
    public final String state;

    /** Events contains the carrier events in provider order, newest first. */
    public final List<TrackingEvent> events;

    /** Construct the QueryTrackingOutput wire value. */
    @JsonCreator
    public QueryTrackingOutput(
            @JsonProperty("carrierCode") String carrierCode,
            @JsonProperty("trackingNumber") String trackingNumber,
            @JsonProperty("state") String state,
            @JsonProperty("events") List<TrackingEvent> events) {
        this.carrierCode = carrierCode == null ? "" : carrierCode;
        this.trackingNumber = trackingNumber == null ? "" : trackingNumber;
        this.state = state == null ? "" : state;
        this.events = events == null ? Collections.emptyList() : events;
    }
}
