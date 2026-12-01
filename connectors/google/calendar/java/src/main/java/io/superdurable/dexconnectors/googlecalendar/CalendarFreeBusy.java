// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Availability or reported failures for one calendar. */
public final class CalendarFreeBusy {
  /** Requested calendar ID. */
  public final String calendarId;
  /** Busy intervals in provider order. */
  public final List<BusyInterval> busy;
  /** Provider errors that make the query incomplete. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<FreeBusyError> errors;

  /** Construct the CalendarFreeBusy value. */
  @JsonCreator
  public CalendarFreeBusy(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("busy") List<BusyInterval> busy,
      @JsonProperty("errors") List<FreeBusyError> errors) {
    this.calendarId = CalendarValues.text(calendarId);
    this.busy = CalendarValues.list(busy);
    this.errors = CalendarValues.list(errors);
  }
}
