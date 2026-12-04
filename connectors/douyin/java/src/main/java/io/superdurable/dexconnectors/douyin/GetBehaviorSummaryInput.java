// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.annotation.*;

/** Select a completed China Standard Time reporting day. */
public final class GetBehaviorSummaryInput {
    /** Reporting date in YYYY-MM-DD format. */
    public final String date;

    /** Construct the report selection. */
    @JsonCreator
    public GetBehaviorSummaryInput(@JsonProperty("date") String date) {
        this.date = date;
    }
}
