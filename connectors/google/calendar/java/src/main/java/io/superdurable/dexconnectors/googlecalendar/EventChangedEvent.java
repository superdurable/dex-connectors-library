// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Objects;

/** One version of an event delivered through Google Calendar incremental sync. */
public final class EventChangedEvent {
  /** Calendar watched by the binding. */
  public final String calendarId;

  /** Change kind derived from provider status and timestamps. */
  public final EventChangeKind changeKind;

  /** The provider event snapshot. A cancelled event may only have an ID and status. */
  public final Event event;

  /** Construct a change observed on the watched calendar. */
  @JsonCreator
  public EventChangedEvent(@JsonProperty("calendarId") String calendarId,
      @JsonProperty("changeKind") EventChangeKind changeKind,
      @JsonProperty("event") Event event) {
    this.calendarId = Objects.requireNonNull(calendarId);
    this.changeKind = Objects.requireNonNull(changeKind);
    this.event = Objects.requireNonNull(event);
  }
}
