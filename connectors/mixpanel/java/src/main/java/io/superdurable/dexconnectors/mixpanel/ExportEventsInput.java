// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ExportEventsInput selects a bounded raw event export. */
public final class ExportEventsInput {
    /** FromDate is the inclusive YYYY-MM-DD start date. */
    public final String fromDate;

    /** ToDate is the inclusive YYYY-MM-DD end date. */
    public final String toDate;

    /** Limit is the maximum number of raw events, from 1 through 100. */
    public final int limit;

    /** Construct the ExportEventsInput wire value. */
    @JsonCreator
    public ExportEventsInput(
            @JsonProperty("fromDate") String fromDate,
            @JsonProperty("toDate") String toDate,
            @JsonProperty("limit") int limit) {
        this.fromDate = fromDate == null ? "" : fromDate;
        this.toDate = toDate == null ? "" : toDate;
        this.limit = limit;
    }
}
