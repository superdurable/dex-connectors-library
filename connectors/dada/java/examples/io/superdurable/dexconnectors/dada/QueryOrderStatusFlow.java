// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.dada.OrderStatusSteps.*;
import io.superdurable.dexconnectors.dada.QueryOrderStatusFlow.QueryOrderStatusRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the current status of a Dada delivery order. */
public final class QueryOrderStatusFlow implements Flow<QueryOrderStatusRequest> {
  /** Form input for this Dada Flow. */
  public static final class QueryOrderStatusRequest {
    /** Merchant order identifier. */
    public String orderID;

    /** Construct an empty form for Dex Web. */
    public QueryOrderStatusRequest() {}

    /** Select the order to inspect. */
    public QueryOrderStatusRequest(String orderID) {
      this.orderID = orderID;
    }
  }

  private final QueryStep<
          QueryOrderStatusRequest, QueryOrderStatusInput, OrderStatus, QueryOrderStatusResult>
      query;
  private final ReturnOrderStatus complete = new ReturnOrderStatus();

  /** Bind the Dada query when the Worker registers this Flow. */
  public QueryOrderStatusFlow(Query<QueryOrderStatusInput, OrderStatus> operation) {
    query =
        new QueryStep<
            QueryOrderStatusRequest, QueryOrderStatusInput, OrderStatus, QueryOrderStatusResult>(
            OrderStatusSteps.newQueryOrderStatusStep(
                    "QueryOrderStatus",
                    QueryOrderStatusRequest.class,
                    new StepAnnotations("dada", "Dada", "Read the selected order status."),
                    operation,
                    new ConnectionRef("dada", "dada"),
                    input -> new QueryOrderStatusInput(input.orderID))
                .branch("found", ReturnOrderStatus.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaDadaQueryOrderStatus";
  }

  @Override
  public StepList<QueryOrderStatusRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:dada group-label:"Dada"
  // dex:explanation text:"Return the Dada result."
  public static final class ReturnOrderStatus implements Step<QueryOrderStatusResult> {
    @Override
    public Class<QueryOrderStatusResult> getInputType() {
      return QueryOrderStatusResult.class;
    }

    @Override
    public StepDecision execute(Context context, QueryOrderStatusResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
