// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sfexpress.RouteSteps.*;

/** Read standard routes for one waybill. */
public final class QueryRoutesFlow implements Flow<QueryRoutesInput> {
  private final QueryStep<QueryRoutesInput, QueryRoutesInput, RouteQueryResult, QueryRoutesResult>
      query;
  private final ReturnRouteQueryResult complete = new ReturnRouteQueryResult();

  /** Bind the SFExpress query when the Worker registers this Flow. */
  public QueryRoutesFlow(Query<QueryRoutesInput, RouteQueryResult> operation) {
    query =
        new QueryStep<QueryRoutesInput, QueryRoutesInput, RouteQueryResult, QueryRoutesResult>(
            RouteSteps.newQueryRoutesStep(
                    "QueryRoutes",
                    QueryRoutesInput.class,
                    new StepAnnotations(
                        "routes", "SF Express routes", "Read standard routes for one waybill."),
                    operation,
                    new ConnectionRef("sfexpress", "sfexpress"),
                    input -> input)
                .branch("found", ReturnRouteQueryResult.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaSFExpressQueryRoutes";
  }

  @Override
  public StepList<QueryRoutesInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:routes group-label:"SF Express routes"
  // dex:explanation text:"Return the route events."
  public static final class ReturnRouteQueryResult implements Step<QueryRoutesResult> {
    @Override
    public Class<QueryRoutesResult> getInputType() {
      return QueryRoutesResult.class;
    }

    @Override
    public StepDecision execute(Context context, QueryRoutesResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
