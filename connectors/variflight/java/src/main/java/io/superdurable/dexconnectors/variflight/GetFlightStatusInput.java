// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Select one flight and local departure date. */
public final class GetFlightStatusInput {
  /** Uppercase alphanumeric flight number. */
  public final String flightNumber;

  /** Local departure date in YYYY-MM-DD format. */
  public final String departureDate;

  /** Construct the typed GetFlightStatusInput value. */
  @JsonCreator
  public GetFlightStatusInput(
      @JsonProperty("flightNumber") String flightNumber,
      @JsonProperty("departureDate") String departureDate) {
    this.flightNumber = flightNumber;
    this.departureDate = departureDate;
  }
}
