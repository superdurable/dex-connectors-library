// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for ThreatBook. */
public final class ReputationSteps {
  private ReputationSteps() {}

  /** Concrete Dex Step input for a CheckIPReputation result. */
  public static final class CheckIPReputationResult extends QueryResult<CheckIPReputationOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CheckIPReputationResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") CheckIPReputationOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CheckIPReputation query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<
              I, CheckIPReputationInput, CheckIPReputationOutput, CheckIPReputationResult>
          newCheckIPReputationStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<CheckIPReputationInput, CheckIPReputationOutput> operation,
              ConnectionRef connection,
              Function<I, CheckIPReputationInput> mapInput) {
    if (!"threatbook".equals(connection.getProvider())) {
      throw new IllegalArgumentException("ThreatBook connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        CheckIPReputationResult::new);
  }
}
