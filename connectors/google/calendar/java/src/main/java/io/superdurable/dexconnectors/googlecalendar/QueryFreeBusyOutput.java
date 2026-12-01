// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Calendar availability in the order requested. */
public final class QueryFreeBusyOutput {
  /** Start of the checked window. */
  public final String timeMin;
  /** End of the checked window. */
  public final String timeMax;
  /** Zone for returned offsets. */
  public final String timeZone;
  /** Availability for each requested calendar. */
  public final List<CalendarFreeBusy> calendars;

  /** Construct the QueryFreeBusyOutput value. */
  @JsonCreator
  public QueryFreeBusyOutput(
      @JsonProperty("timeMin") String timeMin,
      @JsonProperty("timeMax") String timeMax,
      @JsonProperty("timeZone") String timeZone,
      @JsonProperty("calendars") List<CalendarFreeBusy> calendars) {
    this.timeMin = CalendarValues.text(timeMin);
    this.timeMax = CalendarValues.text(timeMax);
    this.timeZone = CalendarValues.text(timeZone);
    this.calendars = CalendarValues.list(calendars);
  }
}
