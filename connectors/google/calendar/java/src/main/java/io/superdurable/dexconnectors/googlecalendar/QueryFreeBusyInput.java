// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Query availability on one to fifty distinct calendars. */
public final class QueryFreeBusyInput {
  /** Requested calendar IDs in result order. */
  public final List<String> calendarIds;
  /** Start of the query window with an RFC 3339 offset. */
  public final String timeMin;
  /** End of the query window, at most 366 days later. */
  public final String timeMax;
  /** Optional IANA time zone. Blank uses UTC. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String timeZone;

  /** Construct the QueryFreeBusyInput value. */
  @JsonCreator
  public QueryFreeBusyInput(
      @JsonProperty("calendarIds") List<String> calendarIds,
      @JsonProperty("timeMin") String timeMin,
      @JsonProperty("timeMax") String timeMax,
      @JsonProperty("timeZone") String timeZone) {
    this.calendarIds = CalendarValues.list(calendarIds);
    this.timeMin = CalendarValues.text(timeMin);
    this.timeMax = CalendarValues.text(timeMax);
    this.timeZone = CalendarValues.text(timeZone);
  }
}
