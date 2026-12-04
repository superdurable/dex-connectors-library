// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identifiers for one authorized waybill. */
public final class QueryWaybillTraceInput {
    /** WaybillNo is the STO waybill number. */
    public final String waybillNo;

    /** Construct the QueryWaybillTraceInput wire value. */
    @JsonCreator
    public QueryWaybillTraceInput(@JsonProperty("waybillNo") String waybillNo) {
        this.waybillNo = waybillNo == null ? "" : waybillNo;
    }
}
