// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zto;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class WaybillEvent {
    /** ScanType is the ZTO scan type, such as 收件 or 签收. */
    public final String scanType;

    /** ScanDate is the Unix timestamp in milliseconds. */
    public final long scanDate;

    /** ScanSiteName is the scanning site's name, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String scanSiteName;

    /** Construct the WaybillEvent wire value. */
    @JsonCreator
    public WaybillEvent(
            @JsonProperty("scanType") String scanType,
            @JsonProperty("scanDate") long scanDate,
            @JsonProperty("scanSiteName") String scanSiteName) {
        this.scanType = scanType == null ? "" : scanType;
        this.scanDate = scanDate;
        this.scanSiteName = scanSiteName == null ? "" : scanSiteName;
    }
}
