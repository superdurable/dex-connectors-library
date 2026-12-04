// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** One event boundary represented by a local date or offset timestamp. */
public final class EventDateTime {
  /** All-day YYYY-MM-DD date. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String date;
  /** Timed RFC 3339 timestamp with an explicit offset. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String dateTime;
  /** IANA time zone supplied by Google or by a timed write. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String timeZone;

  /** Construct the EventDateTime value. */
  @JsonCreator
  public EventDateTime(
      @JsonProperty("date") String date,
      @JsonProperty("dateTime") String dateTime,
      @JsonProperty("timeZone") String timeZone) {
    this.date = CalendarValues.text(date);
    this.dateTime = CalendarValues.text(dateTime);
    this.timeZone = CalendarValues.text(timeZone);
  }
}
