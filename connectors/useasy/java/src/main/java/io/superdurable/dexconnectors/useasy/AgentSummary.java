// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.annotation.*;

/** Agent metadata safe to persist in a Flow. */
public final class AgentSummary {
  /** Provider agent identifier. */
  public final String id;

  /** Agent work number. */
  public final String number;

  /** Whether this agent is active. */
  public final boolean enabled;

  /** Construct agent metadata safe to persist in a Flow. */
  @JsonCreator
  public AgentSummary(
      @JsonProperty("id") String id,
      @JsonProperty("number") String number,
      @JsonProperty("enabled") boolean enabled) {
    this.id = id;
    this.number = number;
    this.enabled = enabled;
  }
}
