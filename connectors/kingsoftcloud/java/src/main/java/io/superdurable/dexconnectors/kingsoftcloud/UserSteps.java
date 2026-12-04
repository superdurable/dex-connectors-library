// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for KingsoftCloud. */
public final class UserSteps {
  private UserSteps() {}

  /** Concrete Dex Step input for a ListUsers result. */
  public static final class ListUsersResult extends QueryResult<ListUsersOutput> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListUsersResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ListUsersOutput value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListUsers query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListUsersInput, ListUsersOutput, ListUsersResult> newListUsersStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<ListUsersInput, ListUsersOutput> operation,
          ConnectionRef connection,
          Function<I, ListUsersInput> mapInput) {
    if (!"kingsoftcloud".equals(connection.getProvider())) {
      throw new IllegalArgumentException("KingsoftCloud connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListUsersResult::new);
  }
}
