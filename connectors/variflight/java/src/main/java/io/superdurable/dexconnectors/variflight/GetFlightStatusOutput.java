// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Bounded flight status records. */
public final class GetFlightStatusOutput {
  /** Total number of validated provider records. */
  public final int total;

  /** First twenty records in provider order. */
  public final List<FlightStatus> flights;

  /** Construct the typed GetFlightStatusOutput value. */
  @JsonCreator
  public GetFlightStatusOutput(
      @JsonProperty("total") int total, @JsonProperty("flights") List<FlightStatus> flights) {
    this.total = total;
    this.flights = flights;
  }
}
