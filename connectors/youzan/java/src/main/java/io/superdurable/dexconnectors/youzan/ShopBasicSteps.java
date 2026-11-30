// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Youzan. */
public final class ShopBasicSteps {
  private ShopBasicSteps() {}

  /** Concrete Dex Step input for a GetShopBasic result. */
  public static final class GetShopBasicResult extends QueryResult<ShopBasic> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetShopBasicResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ShopBasic value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetShopBasic query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetShopBasicInput, ShopBasic, GetShopBasicResult>
          newGetShopBasicStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetShopBasicInput, ShopBasic> operation,
              ConnectionRef connection,
              Function<I, GetShopBasicInput> mapInput) {
    if (!"youzan".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Youzan connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetShopBasicResult::new);
  }
}
