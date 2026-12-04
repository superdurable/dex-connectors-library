// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for SFExpress. */
public final class RouteSteps {
  private RouteSteps() {}

  /** Concrete Dex Step input for a QueryRoutes result. */
  public static final class QueryRoutesResult extends QueryResult<RouteQueryResult> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public QueryRoutesResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") RouteQueryResult value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the QueryRoutes query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, QueryRoutesInput, RouteQueryResult, QueryRoutesResult>
          newQueryRoutesStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Query<QueryRoutesInput, RouteQueryResult> operation,
              ConnectionRef connection,
              Function<I, QueryRoutesInput> mapInput) {
    if (!"sfexpress".equals(connection.getProvider())) {
      throw new IllegalArgumentException("SFExpress connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, QueryRoutesResult::new);
  }
}
