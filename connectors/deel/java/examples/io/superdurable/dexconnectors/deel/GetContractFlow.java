// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.deel.ContractSteps.*;
import io.superdurable.dexconnectors.deel.GetContractFlow.GetContractRequest;
import io.superdurable.dexconnectors.sdk.*;

/** Read one contract identity and workflow state. */
public final class GetContractFlow implements Flow<GetContractRequest> {
  /** Form input for this Deel Flow. */
  public static final class GetContractRequest {
    /** Selected Deel contract ID. */
    public String contractId;
  }

  private final QueryStep<GetContractRequest, GetContractInput, ContractStatus, GetContractResult>
      query;
  private final ReturnContractStatus complete = new ReturnContractStatus();

  /** Bind the Deel query when the Worker registers this Flow. */
  public GetContractFlow(Query<GetContractInput, ContractStatus> operation) {
    query =
        new QueryStep<GetContractRequest, GetContractInput, ContractStatus, GetContractResult>(
            ContractSteps.newGetContractStep(
                    "GetContract",
                    GetContractRequest.class,
                    new StepAnnotations(
                        "contracts",
                        "Deel contract metadata",
                        "Read one contract identity and workflow state."),
                    operation,
                    new ConnectionRef("deel", "deel"),
                    input -> new GetContractInput(input.contractId))
                .branch("found", ReturnContractStatus.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaDeelGetContract";
  }

  @Override
  public StepList<GetContractRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:contracts group-label:"Deel contract metadata"
  // dex:explanation text:"Return the Deel result."
  public static final class ReturnContractStatus implements Step<GetContractResult> {
    @Override
    public Class<GetContractResult> getInputType() {
      return GetContractResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetContractResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
