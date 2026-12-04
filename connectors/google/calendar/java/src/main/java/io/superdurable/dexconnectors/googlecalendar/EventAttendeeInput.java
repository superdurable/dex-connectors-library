// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One bare guest email with its attendance requirement. */
public final class EventAttendeeInput {
  /** Bare email address, without a display name. */
  public final String email;
  /** Whether attendance is optional. */
  public final boolean isOptional;

  /** Construct the EventAttendeeInput value. */
  @JsonCreator
  public EventAttendeeInput(
      @JsonProperty("email") String email,
      @JsonProperty("isOptional") boolean isOptional) {
    this.email = CalendarValues.text(email);
    this.isOptional = isOptional;
  }
}
