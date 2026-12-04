// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The event that exists under the stable event ID. */
public final class CreateEventOutput {
  /** Created or previously created event. */
  public final Event event;
  /** Whether the read found the event before creation completed. */
  public final boolean wasAlreadyCreated;

  /** Construct the CreateEventOutput value. */
  @JsonCreator
  public CreateEventOutput(
      @JsonProperty("event") Event event,
      @JsonProperty("wasAlreadyCreated") boolean wasAlreadyCreated) {
    this.event = event;
    this.wasAlreadyCreated = wasAlreadyCreated;
  }
}
