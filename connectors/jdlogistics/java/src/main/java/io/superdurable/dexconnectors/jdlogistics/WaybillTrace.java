// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Tracking events in provider order for one waybill. */
public final class WaybillTrace {
    /** WaybillNo is the queried waybill number. */
    public final String waybillNo;

    /** Events follow the order returned by JD Logistics. */
    public final List<WaybillEvent> events;

    /** Construct the WaybillTrace wire value. */
    @JsonCreator
    public WaybillTrace(
            @JsonProperty("waybillNo") String waybillNo,
            @JsonProperty("events") List<WaybillEvent> events) {
        this.waybillNo = waybillNo == null ? "" : waybillNo;
        this.events = events == null ? Collections.emptyList() : events;
    }
}
