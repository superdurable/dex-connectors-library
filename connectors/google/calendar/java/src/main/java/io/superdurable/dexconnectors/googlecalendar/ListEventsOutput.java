// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** A page of events and the window Google checked. */
public final class ListEventsOutput {
  /** Calendar listed. */
  public final String calendarId;
  /** Start of the checked window. */
  public final String timeMin;
  /** End of the checked window. */
  public final String timeMax;
  /** Calendar IANA time zone. */
  public final String timeZone;
  /** Events in provider order with cancelled events omitted. */
  public final List<Event> events;
  /** Token requesting the next page. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String nextPageToken;

  /** Construct the ListEventsOutput value. */
  @JsonCreator
  public ListEventsOutput(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("timeMin") String timeMin,
      @JsonProperty("timeMax") String timeMax,
      @JsonProperty("timeZone") String timeZone,
      @JsonProperty("events") List<Event> events,
      @JsonProperty("nextPageToken") String nextPageToken) {
    this.calendarId = CalendarValues.text(calendarId);
    this.timeMin = CalendarValues.text(timeMin);
    this.timeMax = CalendarValues.text(timeMax);
    this.timeZone = CalendarValues.text(timeZone);
    this.events = CalendarValues.list(events);
    this.nextPageToken = CalendarValues.text(nextPageToken);
  }
}
