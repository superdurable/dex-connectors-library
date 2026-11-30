// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import com.fasterxml.jackson.annotation.*;

/** Historical day to inspect. */
public final class GetDailyPushReportInput {
    /** Date before today in UTC+8, formatted YYYY-MM-DD. */
    public final String date;

    /** Select a historical Getui report date. */
    @JsonCreator
    public GetDailyPushReportInput(@JsonProperty("date") String date) {
        this.date = date;
    }
}
