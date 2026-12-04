// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for XiaoeTech. */
public final class CategorySteps {
  private CategorySteps() {}

  /** Concrete Dex Step input for a ListRootGoodsCategories result. */
  public static final class ListRootGoodsCategoriesResult
      extends QueryResult<ListRootGoodsCategoriesOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListRootGoodsCategoriesResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListRootGoodsCategoriesOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /**
   * Bind the ListRootGoodsCategories query to a named connection and configure its branch targets.
   */
  public static <I>
      QueryStep.ConfigBuilder<
              I,
              ListRootGoodsCategoriesInput,
              ListRootGoodsCategoriesOutput,
              ListRootGoodsCategoriesResult>
          newListRootGoodsCategoriesStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOutput> operation,
              ConnectionRef connection,
              Function<I, ListRootGoodsCategoriesInput> mapInput) {
    if (!"xiaoetech".equals(connection.getProvider())) {
      throw new IllegalArgumentException("XiaoeTech connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListRootGoodsCategoriesResult::new);
  }
}
