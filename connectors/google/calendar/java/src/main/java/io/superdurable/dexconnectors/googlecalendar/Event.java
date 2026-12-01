// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** One Google Calendar event or expanded recurring instance. */
public final class Event {
  /** Provider event ID. */
  public final String id;
  /** Calendar from which the event was read. */
  public final String calendarId;
  /** Provider event status. */
  public final String status;
  /** Event title. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String summary;
  /** Event description, which may contain HTML. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String description;
  /** Event location. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String location;
  /** Inclusive start boundary. */
  public final EventDateTime start;
  /** Exclusive end boundary. */
  public final EventDateTime end;
  /** Whether the event uses dates. */
  public final boolean isAllDay;
  /** Whether the event blocks time. */
  public final String transparency;
  /** Provider visibility. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String visibility;
  /** Guests in provider order. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<EventAttendee> attendees;
  /** Email address of the organizer. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String organizerEmail;
  /** Parent recurring series ID. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String recurringEventId;
  /** Original boundary of a recurring instance. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final EventDateTime originalStartTime;
  /** Conferencing attached to this event. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final EventConference conference;
  /** Link to the event in Google Calendar. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String htmlLink;
  /** RFC 5545 event identifier. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String iCalUID;
  /** Provider version tag. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String etag;
  /** Provider creation timestamp. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String created;
  /** Provider modification timestamp. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String updated;

  /** Construct the Event value. */
  @JsonCreator
  public Event(
      @JsonProperty("id") String id,
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("status") String status,
      @JsonProperty("summary") String summary,
      @JsonProperty("description") String description,
      @JsonProperty("location") String location,
      @JsonProperty("start") EventDateTime start,
      @JsonProperty("end") EventDateTime end,
      @JsonProperty("isAllDay") boolean isAllDay,
      @JsonProperty("transparency") String transparency,
      @JsonProperty("visibility") String visibility,
      @JsonProperty("attendees") List<EventAttendee> attendees,
      @JsonProperty("organizerEmail") String organizerEmail,
      @JsonProperty("recurringEventId") String recurringEventId,
      @JsonProperty("originalStartTime") EventDateTime originalStartTime,
      @JsonProperty("conference") EventConference conference,
      @JsonProperty("htmlLink") String htmlLink,
      @JsonProperty("iCalUID") String iCalUID,
      @JsonProperty("etag") String etag,
      @JsonProperty("created") String created,
      @JsonProperty("updated") String updated) {
    this.id = CalendarValues.text(id);
    this.calendarId = CalendarValues.text(calendarId);
    this.status = CalendarValues.text(status);
    this.summary = CalendarValues.text(summary);
    this.description = CalendarValues.text(description);
    this.location = CalendarValues.text(location);
    this.start = start;
    this.end = end;
    this.isAllDay = isAllDay;
    this.transparency = CalendarValues.text(transparency);
    this.visibility = CalendarValues.text(visibility);
    this.attendees = CalendarValues.list(attendees);
    this.organizerEmail = CalendarValues.text(organizerEmail);
    this.recurringEventId = CalendarValues.text(recurringEventId);
    this.originalStartTime = originalStartTime;
    this.conference = conference;
    this.htmlLink = CalendarValues.text(htmlLink);
    this.iCalUID = CalendarValues.text(iCalUID);
    this.etag = CalendarValues.text(etag);
    this.created = CalendarValues.text(created);
    this.updated = CalendarValues.text(updated);
  }
}
