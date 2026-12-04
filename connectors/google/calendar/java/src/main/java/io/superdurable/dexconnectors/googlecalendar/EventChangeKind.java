// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonProperty;

/** Calendar change inferred from the provider status and timestamps. */
public enum EventChangeKind {
  /** The provider updated the event within one second of its creation. */
  @JsonProperty("created")
  CREATED,

  /** A non-cancelled change outside the creation window. */
  @JsonProperty("updated")
  UPDATED,

  /** The event or recurring instance was cancelled. */
  @JsonProperty("cancelled")
  CANCELLED
}
