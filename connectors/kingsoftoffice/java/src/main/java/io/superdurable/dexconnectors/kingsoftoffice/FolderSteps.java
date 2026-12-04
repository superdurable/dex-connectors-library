// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Wps. */
public final class FolderSteps {
  private FolderSteps() {}

  /** Concrete Dex Step input for a ListFolderFiles result. */
  public static final class ListFolderFilesResult extends QueryResult<ListFolderFilesOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListFolderFilesResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListFolderFilesOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListFolderFiles query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListFolderFilesInput, ListFolderFilesOutput, ListFolderFilesResult>
          newListFolderFilesStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<ListFolderFilesInput, ListFolderFilesOutput> operation,
              ConnectionRef connection,
              Function<I, ListFolderFilesInput> mapInput) {
    if (!"kingsoftoffice".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Wps connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        ListFolderFilesResult::new);
  }
}
