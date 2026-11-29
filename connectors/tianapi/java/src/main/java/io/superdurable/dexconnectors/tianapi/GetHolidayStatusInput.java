// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.annotation.*;

/** Input to the getHolidayStatus query. */
public final class GetHolidayStatusInput {
    /** Gregorian calendar date in YYYY-MM-DD format. */
    public final String date;

    /** Construct the GetHolidayStatusInput wire value. */
    @JsonCreator
    public GetHolidayStatusInput(@JsonProperty("date") String date) {
        this.date = date == null ? "" : date;
    }
}
