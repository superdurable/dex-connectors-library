// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class WaybillEvent {
    /** ScanType is the provider's scan type, such as 收件 or 签收. */
    public final String scanType;

    /** OpTime is the scan time in yyyy-MM-dd HH:mm:ss format. */
    public final String opTime;

    /** OpOrgName is the scanning branch name, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String opOrgName;

    /** Construct the WaybillEvent wire value. */
    @JsonCreator
    public WaybillEvent(
            @JsonProperty("scanType") String scanType,
            @JsonProperty("opTime") String opTime,
            @JsonProperty("opOrgName") String opOrgName) {
        this.scanType = scanType == null ? "" : scanType;
        this.opTime = opTime == null ? "" : opTime;
        this.opOrgName = opOrgName == null ? "" : opOrgName;
    }
}
