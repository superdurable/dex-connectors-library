// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Tracking events in provider order for one waybill. */
public final class WaybillTrace {
    /** BillCode is the queried waybill number. */
    public final String billCode;

    /** Events follow the order returned by ZTO. */
    public final List<WaybillEvent> events;

    /** Construct the WaybillTrace wire value. */
    @JsonCreator
    public WaybillTrace(
            @JsonProperty("billCode") String billCode,
            @JsonProperty("events") List<WaybillEvent> events) {
        this.billCode = billCode == null ? "" : billCode;
        this.events = events == null ? Collections.emptyList() : events;
    }
}
