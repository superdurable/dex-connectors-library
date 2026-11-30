// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Useasy. */
public final class AgentSteps {
  private AgentSteps() {}

  /** Concrete Dex Step input for a ListAgents result. */
  public static final class ListAgentsResult extends QueryResult<ListAgentsOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListAgentsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListAgentsOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListAgents query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListAgentsInput, ListAgentsOutput, ListAgentsResult>
          newListAgentsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListAgentsInput, ListAgentsOutput> operation,
              ConnectionRef connection,
              Function<I, ListAgentsInput> mapInput) {
    if (!"useasy".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Useasy connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListAgentsResult::new);
  }
}
