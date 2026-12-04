// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Identify one Google Calendar event or recurring instance. */
public final class GetEventInput {
  /** Calendar ID or primary. */
  public final String calendarId;
  /** Event or recurring instance ID. */
  public final String eventId;
  /** Optional IANA time zone. Blank uses the calendar zone. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String timeZone;

  /** Construct the GetEventInput value. */
  @JsonCreator
  public GetEventInput(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("eventId") String eventId,
      @JsonProperty("timeZone") String timeZone) {
    this.calendarId = CalendarValues.text(calendarId);
    this.eventId = CalendarValues.text(eventId);
    this.timeZone = CalendarValues.text(timeZone);
  }
}
