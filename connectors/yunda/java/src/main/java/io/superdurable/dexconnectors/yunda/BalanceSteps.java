// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Yunda. */
public final class BalanceSteps {
  private BalanceSteps() {}

  /** Concrete Dex Step input for a GetWaybillBalance result. */
  public static final class GetWaybillBalanceResult extends QueryResult<GetWaybillBalanceOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetWaybillBalanceResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") GetWaybillBalanceOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetWaybillBalance query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<
              I, GetWaybillBalanceInput, GetWaybillBalanceOutput, GetWaybillBalanceResult>
          newGetWaybillBalanceStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetWaybillBalanceInput, GetWaybillBalanceOutput> operation,
              ConnectionRef connection,
              Function<I, GetWaybillBalanceInput> mapInput) {
    if (!"yunda".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Yunda connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetWaybillBalanceResult::new);
  }
}
