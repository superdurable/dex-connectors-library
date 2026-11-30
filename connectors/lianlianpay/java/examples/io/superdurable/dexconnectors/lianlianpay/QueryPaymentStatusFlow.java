// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lianlianpay.PaymentSteps.*;
import io.superdurable.dexconnectors.lianlianpay.QueryPaymentStatusFlow.QueryPaymentStatusRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read the authorized merchant payment status. */
public final class QueryPaymentStatusFlow implements Flow<QueryPaymentStatusRequest> {
  /** Form input for this LianLianPay Flow. */
  @JsonPropertyOrder
  public static final class QueryPaymentStatusRequest {
    /** Merchant order number to inspect. */
    public String merchantOrderId;
  }

  private final QueryStep<
          QueryPaymentStatusRequest,
          QueryPaymentStatusInput,
          PaymentStatusResult,
          QueryPaymentStatusResult>
      query;
  private final ReturnPaymentStatusResult complete = new ReturnPaymentStatusResult();

  /** Bind the LianLianPay query when the Worker registers this Flow. */
  public QueryPaymentStatusFlow(Query<QueryPaymentStatusInput, PaymentStatusResult> operation) {
    query =
        new QueryStep<
            QueryPaymentStatusRequest,
            QueryPaymentStatusInput,
            PaymentStatusResult,
            QueryPaymentStatusResult>(
            PaymentSteps.newQueryPaymentStatusStep(
                    "QueryPaymentStatus",
                    QueryPaymentStatusRequest.class,
                    new StepAnnotations(
                        "payment",
                        "LianLianPay merchant account",
                        "Read the authorized merchant payment status."),
                    operation,
                    new ConnectionRef("lianlianpay", "lianlianpay"),
                    input -> new QueryPaymentStatusInput(input.merchantOrderId))
                .branch("found", ReturnPaymentStatusResult.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaLianLianPayQueryPaymentStatus";
  }

  @Override
  public StepList<QueryPaymentStatusRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:payment group-label:"LianLianPay merchant account"
  // dex:explanation text:"Return the authorized payment status."
  public static final class ReturnPaymentStatusResult implements Step<QueryPaymentStatusResult> {
    @Override
    public Class<QueryPaymentStatusResult> getInputType() {
      return QueryPaymentStatusResult.class;
    }

    @Override
    public StepDecision execute(Context context, QueryPaymentStatusResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
