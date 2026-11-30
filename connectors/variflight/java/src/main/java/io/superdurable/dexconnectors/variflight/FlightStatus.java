// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** One projected VariFlight status. */
public final class FlightStatus {
  /** Provider flight number. */
  public final String flightNumber;

  /** Provider status in English. */
  public final String state;

  /** Numeric status code. */
  public final long stateCode;

  /** Scheduled local departure timestamp. */
  public final String scheduledDeparture;

  /** Actual local departure timestamp, when available. */
  public final String actualDeparture;

  /** Construct the typed FlightStatus value. */
  @JsonCreator
  public FlightStatus(
      @JsonProperty("flightNumber") String flightNumber,
      @JsonProperty("state") String state,
      @JsonProperty("stateCode") long stateCode,
      @JsonProperty("scheduledDeparture") String scheduledDeparture,
      @JsonProperty("actualDeparture") String actualDeparture) {
    this.flightNumber = flightNumber;
    this.state = state;
    this.stateCode = stateCode;
    this.scheduledDeparture = scheduledDeparture;
    this.actualDeparture = actualDeparture;
  }
}
