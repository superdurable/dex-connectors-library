// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A date, date-time, or range supplied by Notion. */
public final class DateRange {
    /** Date or date-time at the start of the range. */
    public final String start;
    /** Optional closing date or date-time. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String end;
    /** Optional IANA time zone. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String timeZone;

    /** Construct or restore the date range. */
    @JsonCreator
    public DateRange(@JsonProperty("start") String start, @JsonProperty("end") String end,
            @JsonProperty("timeZone") String timeZone) {
        this.start = NotionRecords.empty(start);
        this.end = NotionRecords.empty(end);
        this.timeZone = NotionRecords.empty(timeZone);
    }
}
