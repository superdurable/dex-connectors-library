// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** A projected tracking event. */
public final class WaybillEvent {
    /** State is the provider's tracking status code. */
    public final String state;

    /** CategoryName is the tracking stage description. */
    public final String categoryName;

    /** OperationTime is the scan time in yyyy-MM-dd HH:mm:ss format. */
    public final String operationTime;

    /** Construct the WaybillEvent wire value. */
    @JsonCreator
    public WaybillEvent(
            @JsonProperty("state") String state,
            @JsonProperty("categoryName") String categoryName,
            @JsonProperty("operationTime") String operationTime) {
        this.state = state == null ? "" : state;
        this.categoryName = categoryName == null ? "" : categoryName;
        this.operationTime = operationTime == null ? "" : operationTime;
    }
}
