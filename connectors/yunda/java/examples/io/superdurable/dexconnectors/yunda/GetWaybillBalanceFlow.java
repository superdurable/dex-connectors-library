// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.yunda.BalanceSteps.*;
import io.superdurable.dexconnectors.yunda.GetWaybillBalanceFlow.GetWaybillBalanceRequest;

/** Read the authorized Baima waybill balance. */
public final class GetWaybillBalanceFlow implements Flow<GetWaybillBalanceRequest> {
  /** Form input for this Yunda Flow. */
  @JsonPropertyOrder
  public static final class GetWaybillBalanceRequest {}

  private final QueryStep<
          GetWaybillBalanceRequest,
          GetWaybillBalanceInput,
          GetWaybillBalanceOutput,
          GetWaybillBalanceResult>
      query;
  private final ReturnGetWaybillBalanceOutput complete = new ReturnGetWaybillBalanceOutput();

  /** Bind the Yunda query when the Worker registers this Flow. */
  public GetWaybillBalanceFlow(Query<GetWaybillBalanceInput, GetWaybillBalanceOutput> operation) {
    query =
        new QueryStep<
            GetWaybillBalanceRequest,
            GetWaybillBalanceInput,
            GetWaybillBalanceOutput,
            GetWaybillBalanceResult>(
            BalanceSteps.newGetWaybillBalanceStep(
                    "GetWaybillBalance",
                    GetWaybillBalanceRequest.class,
                    new StepAnnotations(
                        "balance",
                        "Yunda Baima account",
                        "Read the authorized Baima waybill balance."),
                    operation,
                    new ConnectionRef("yunda", "yunda"),
                    input -> new GetWaybillBalanceInput())
                .branch("found", ReturnGetWaybillBalanceOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaYundaGetWaybillBalance";
  }

  @Override
  public StepList<GetWaybillBalanceRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:balance group-label:"Yunda Baima account"
  // dex:explanation text:"Return the authorized waybill balance."
  public static final class ReturnGetWaybillBalanceOutput implements Step<GetWaybillBalanceResult> {
    @Override
    public Class<GetWaybillBalanceResult> getInputType() {
      return GetWaybillBalanceResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetWaybillBalanceResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
