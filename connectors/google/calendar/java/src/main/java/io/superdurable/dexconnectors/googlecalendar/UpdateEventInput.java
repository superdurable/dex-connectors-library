// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Patch selected fields of one Google Calendar event. */
public final class UpdateEventInput {
  /** Calendar ID or primary. */
  public final String calendarId;
  /** Provider event or expanded instance ID. */
  public final String eventId;
  /** Optional replacement title. A supplied title must be nonblank. */
  public final String summary;
  /** Optional replacement description. Empty clears it. */
  public final String description;
  /** Optional replacement for inclusive start. Set with end. */
  public final EventDateTime start;
  /** Optional replacement for exclusive end. Set with start. */
  public final EventDateTime end;
  /** Optional complete guest list. An empty list removes all guests. */
  public final List<EventAttendeeInput> attendees;
  /** Guest notification mode. Blank sends no updates. */
  public final String sendUpdates;

  /** Construct the UpdateEventInput value. */
  @JsonCreator
  public UpdateEventInput(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("eventId") String eventId,
      @JsonProperty("summary") String summary,
      @JsonProperty("description") String description,
      @JsonProperty("start") EventDateTime start,
      @JsonProperty("end") EventDateTime end,
      @JsonProperty("attendees") List<EventAttendeeInput> attendees,
      @JsonProperty("sendUpdates") String sendUpdates) {
    this.calendarId = CalendarValues.text(calendarId);
    this.eventId = CalendarValues.text(eventId);
    this.summary = summary;
    this.description = description;
    this.start = start;
    this.end = end;
    this.attendees = attendees == null ? null : CalendarValues.list(attendees);
    this.sendUpdates = CalendarValues.text(sendUpdates);
  }
}
