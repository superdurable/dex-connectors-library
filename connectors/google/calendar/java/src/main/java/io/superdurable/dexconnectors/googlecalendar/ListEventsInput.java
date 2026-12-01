// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Select one page of events overlapping a bounded interval. */
public final class ListEventsInput {
  /** Calendar ID or primary. */
  public final String calendarId;
  /** Inclusive query window bound with an RFC 3339 offset. */
  public final String timeMin;
  /** Exclusive query window bound, at most 366 days after timeMin. */
  public final String timeMax;
  /** Optional provider text search. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String query;
  /** Maximum events per page between 1 and 250. Zero uses 50. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long pageSize;
  /** Next page token from the previous call with the same inputs. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String pageToken;
  /** Optional IANA time zone. Blank uses the calendar zone. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String timeZone;

  /** Construct the ListEventsInput value. */
  @JsonCreator
  public ListEventsInput(
      @JsonProperty("calendarId") String calendarId,
      @JsonProperty("timeMin") String timeMin,
      @JsonProperty("timeMax") String timeMax,
      @JsonProperty("query") String query,
      @JsonProperty("pageSize") long pageSize,
      @JsonProperty("pageToken") String pageToken,
      @JsonProperty("timeZone") String timeZone) {
    this.calendarId = CalendarValues.text(calendarId);
    this.timeMin = CalendarValues.text(timeMin);
    this.timeMax = CalendarValues.text(timeMax);
    this.query = CalendarValues.text(query);
    this.pageSize = pageSize;
    this.pageToken = CalendarValues.text(pageToken);
    this.timeZone = CalendarValues.text(timeZone);
  }
}
