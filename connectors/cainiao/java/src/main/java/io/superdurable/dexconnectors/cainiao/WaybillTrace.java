// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Tracking events in provider order for one waybill. */
public final class WaybillTrace {
    /** CarrierCode is the queried cp_code. */
    public final String carrierCode;

    /** WaybillCode is the queried electronic waybill number. */
    public final String waybillCode;

    /** Events are logistics events in the order returned by TOP. */
    public final List<WaybillEvent> events;

    /** Construct the WaybillTrace wire value. */
    @JsonCreator
    public WaybillTrace(
            @JsonProperty("carrierCode") String carrierCode,
            @JsonProperty("waybillCode") String waybillCode,
            @JsonProperty("events") List<WaybillEvent> events) {
        this.carrierCode = carrierCode == null ? "" : carrierCode;
        this.waybillCode = waybillCode == null ? "" : waybillCode;
        this.events = events == null ? Collections.emptyList() : events;
    }
}
