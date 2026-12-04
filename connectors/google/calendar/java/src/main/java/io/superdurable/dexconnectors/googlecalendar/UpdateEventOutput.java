// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The event read back or returned after applying requested changes. */
public final class UpdateEventOutput {
  /** Event holding the requested fields. */
  public final Event event;
  /** Whether the first read confirmed all requested fields and skipped the patch. */
  public final boolean wasAlreadyApplied;

  /** Construct the UpdateEventOutput value. */
  @JsonCreator
  public UpdateEventOutput(
      @JsonProperty("event") Event event,
      @JsonProperty("wasAlreadyApplied") boolean wasAlreadyApplied) {
    this.event = event;
    this.wasAlreadyApplied = wasAlreadyApplied;
  }
}
