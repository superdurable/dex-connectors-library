// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Calendar selection for an eventChanged binding. */
@JsonIgnoreProperties(ignoreUnknown = true)
public final class EventChangedTriggerConfiguration {
  /** Calendar ID saved by the picker. Blank watches the primary calendar. */
  public final String calendarId;

  /** Display name of the selected calendar. */
  public final String calendarName;

  /** Construct the binding with the provider calendar ID and display name. */
  @JsonCreator
  public EventChangedTriggerConfiguration(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("calendarName") String calendarName) {
    this.calendarId = CalendarValues.text(calendarId);
    this.calendarName = CalendarValues.text(calendarName);
    if (!this.calendarId.isEmpty() && !CalendarValues.isIdentifier(this.calendarId))
      throw new IllegalArgumentException("Google Calendar eventChanged calendarId must not have surrounding whitespace");
  }

  /** Return the calendar ID to watch, defaulting to the authorized account's primary calendar. */
  public String watchedCalendarId() {
    return CalendarValues.firstNonempty(calendarId, "primary");
  }
}
