// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for VariFlight. */
public final class FlightStatusSteps {
  private FlightStatusSteps() {}

  /** Concrete Dex Step input for a GetFlightStatus result. */
  public static final class GetFlightStatusResult extends QueryResult<GetFlightStatusOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetFlightStatusResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") GetFlightStatusOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetFlightStatus query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetFlightStatusInput, GetFlightStatusOutput, GetFlightStatusResult>
          newGetFlightStatusStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetFlightStatusInput, GetFlightStatusOutput> operation,
              ConnectionRef connection,
              Function<I, GetFlightStatusInput> mapInput) {
    if (!"variflight".equals(connection.getProvider())) {
      throw new IllegalArgumentException("VariFlight connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetFlightStatusResult::new);
  }
}
