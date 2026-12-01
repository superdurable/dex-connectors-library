// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** A provider interval with inclusive start and exclusive end. */
public final class BusyInterval {
  /** Inclusive start as RFC 3339 with an explicit offset. */
  public final String start;
  /** Exclusive end as RFC 3339 with an explicit offset. */
  public final String end;

  /** Construct the BusyInterval value. */
  @JsonCreator
  public BusyInterval(
      @JsonProperty("start") String start,
      @JsonProperty("end") String end) {
    this.start = CalendarValues.text(start);
    this.end = CalendarValues.text(end);
  }
}
