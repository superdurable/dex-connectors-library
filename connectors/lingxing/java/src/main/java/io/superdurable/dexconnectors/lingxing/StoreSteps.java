// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Lingxing. */
public final class StoreSteps {
  private StoreSteps() {}

  /** Concrete Dex Step input for a ListStores result. */
  public static final class ListStoresResult extends QueryResult<StoreList> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListStoresResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") StoreList value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListStores query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListStoresInput, StoreList, ListStoresResult> newListStoresStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<ListStoresInput, StoreList> operation,
          ConnectionRef connection,
          Function<I, ListStoresInput> mapInput) {
    if (!"lingxing".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Lingxing connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListStoresResult::new);
  }
}
