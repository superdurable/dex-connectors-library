// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identifiers for one authorized waybill. */
public final class QueryWaybillTraceInput {
    /** CarrierCode is the carrier cp_code, such as YTO. */
    public final String carrierCode;

    /** WaybillCode is the Cainiao electronic waybill number. */
    public final String waybillCode;

    /** Construct the QueryWaybillTraceInput wire value. */
    @JsonCreator
    public QueryWaybillTraceInput(
            @JsonProperty("carrierCode") String carrierCode,
            @JsonProperty("waybillCode") String waybillCode) {
        this.carrierCode = carrierCode == null ? "" : carrierCode;
        this.waybillCode = waybillCode == null ? "" : waybillCode;
    }
}
