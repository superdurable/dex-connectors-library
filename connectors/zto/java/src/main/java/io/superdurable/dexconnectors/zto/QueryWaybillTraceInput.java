// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identifiers for one authorized waybill. */
public final class QueryWaybillTraceInput {
    /** BillCode is the ZTO waybill number. */
    public final String billCode;

    /** Construct the QueryWaybillTraceInput wire value. */
    @JsonCreator
    public QueryWaybillTraceInput(@JsonProperty("billCode") String billCode) {
        this.billCode = billCode == null ? "" : billCode;
    }
}
