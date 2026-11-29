// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.annotation.*;

/** Official classifications for the requested date. */
public final class GetHolidayStatusOutput {
    /** Calendar date in YYYY-MM-DD format. */
    public final String date;

    /** Zero for a workday, one for a holiday, two for a weekend, three for a makeup workday. */
    public final int dayCode;

    /** One for a rest day and zero for a working day. */
    public final int isNotWork;

    /** Restore a holiday lookup result from Dex. */
    @JsonCreator
    public GetHolidayStatusOutput(
            @JsonProperty("date") String date,
            @JsonProperty("dayCode") int dayCode,
            @JsonProperty("isNotWork") int isNotWork) {
        this.date = date;
        this.dayCode = dayCode;
        this.isNotWork = isNotWork;
    }
}
