// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Qiyuesuo. */
public final class ContractSteps {
  private ContractSteps() {}

  /** Concrete Dex Step input for a ListContracts result. */
  public static final class ListContractsResult extends QueryResult<ListContractsOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListContractsResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListContractsOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListContracts query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListContractsInput, ListContractsOutput, ListContractsResult>
          newListContractsStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListContractsInput, ListContractsOutput> operation,
              ConnectionRef connection,
              Function<I, ListContractsInput> mapInput) {
    if (!"qiyuesuo".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Qiyuesuo connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListContractsResult::new);
  }
}
