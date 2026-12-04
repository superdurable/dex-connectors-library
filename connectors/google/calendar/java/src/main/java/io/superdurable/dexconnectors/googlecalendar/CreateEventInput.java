// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Create one event under a stable provider event ID. */
public final class CreateEventInput {
  /** Writable calendar ID or primary. */
  public final String calendarId;
  /** Optional lowercase base32hex ID. Blank derives the ID from the Call ID. */
  public final String eventId;
  /** Required event title. */
  public final String summary;
  /** Optional event description. */
  public final String description;
  /** Inclusive start. */
  public final EventDateTime start;
  /** Exclusive end. */
  public final EventDateTime end;
  /** Unique bare guest addresses. */
  public final List<EventAttendeeInput> attendees;
  /** Whether to request a Google Meet conference. */
  public final boolean requestConference;
  /** Guest notification mode. Blank sends no updates. */
  public final String sendUpdates;

  /** Construct the CreateEventInput value. */
  @JsonCreator
  public CreateEventInput(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("eventId") String eventId,
      @JsonProperty("summary") String summary,
      @JsonProperty("description") String description,
      @JsonProperty("start") EventDateTime start,
      @JsonProperty("end") EventDateTime end,
      @JsonProperty("attendees") List<EventAttendeeInput> attendees,
      @JsonProperty("requestConference") boolean requestConference,
      @JsonProperty("sendUpdates") String sendUpdates) {
    this.calendarId = CalendarValues.text(calendarId);
    this.eventId = CalendarValues.text(eventId);
    this.summary = CalendarValues.text(summary);
    this.description = CalendarValues.text(description);
    this.start = start;
    this.end = end;
    this.attendees = CalendarValues.list(attendees);
    this.requestConference = requestConference;
    this.sendUpdates = CalendarValues.text(sendUpdates);
  }
}
