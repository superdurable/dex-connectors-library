// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.annotation.*;

/** Time and operation code of one standard route event. */
public final class RouteEvent {
  /** Provider-local event timestamp. */
  public final String occurredAt;

  /** Provider operation code. */
  public final String opcode;

  /** Construct a projected route event. */
  @JsonCreator
  public RouteEvent(
      @JsonProperty("occurredAt") String occurredAt, @JsonProperty("opcode") String opcode) {
    this.occurredAt = occurredAt;
    this.opcode = opcode;
  }
}
