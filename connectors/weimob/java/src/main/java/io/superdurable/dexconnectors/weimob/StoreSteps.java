// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Weimob. */
public final class StoreSteps {
  private StoreSteps() {}

  /** Concrete Dex Step input for a GetStoreBasic result. */
  public static final class GetStoreBasicResult extends QueryResult<StoreBasic> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetStoreBasicResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") StoreBasic value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetStoreBasic query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetStoreBasicInput, StoreBasic, GetStoreBasicResult>
          newGetStoreBasicStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetStoreBasicInput, StoreBasic> operation,
              ConnectionRef connection,
              Function<I, GetStoreBasicInput> mapInput) {
    if (!"weimob".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Weimob connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetStoreBasicResult::new);
  }
}
