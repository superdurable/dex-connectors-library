// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Gemini. */
public final class GeminiSteps {
  private GeminiSteps() {}

  /** Concrete Dex Step input for a ListFileSearchStores result. */
  public static final class ListFileSearchStoresResult extends QueryResult<FileSearchStoresPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListFileSearchStoresResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") FileSearchStoresPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListFileSearchStores query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<
              I, ListFileSearchStoresInput, FileSearchStoresPage, ListFileSearchStoresResult>
          newListFileSearchStoresStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListFileSearchStoresInput, FileSearchStoresPage> operation,
              ConnectionRef connection,
              Function<I, ListFileSearchStoresInput> mapInput) {
    if (!"google".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Gemini connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListFileSearchStoresResult::new);
  }

  /** Concrete Dex Step input for a GetFileSearchStore result. */
  public static final class GetFileSearchStoreResult extends QueryResult<FileSearchStore> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetFileSearchStoreResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") FileSearchStore value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetFileSearchStore query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, GetFileSearchStoreInput, FileSearchStore, GetFileSearchStoreResult>
          newGetFileSearchStoreStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<GetFileSearchStoreInput, FileSearchStore> operation,
              ConnectionRef connection,
              Function<I, GetFileSearchStoreInput> mapInput) {
    if (!"google".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Gemini connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        GetFileSearchStoreResult::new);
  }
}
