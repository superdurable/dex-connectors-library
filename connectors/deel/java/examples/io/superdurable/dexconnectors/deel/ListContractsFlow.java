// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.deel.ContractSteps.*;
import io.superdurable.dexconnectors.deel.ListContractsFlow.ListContractsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of contract summaries. */
public final class ListContractsFlow implements Flow<ListContractsRequest> {
  /** Form input for this Deel Flow. */
  public static final class ListContractsRequest {
    /** Continuation cursor. */
    public String afterCursor;

    /** Maximum page size. */
    public long limit;
  }

  private final QueryStep<
          ListContractsRequest, ListContractsInput, ContractPage, ListContractsResult>
      query;
  private final ReturnContractPage complete = new ReturnContractPage();

  /** Bind the Deel query when the Worker registers this Flow. */
  public ListContractsFlow(Query<ListContractsInput, ContractPage> operation) {
    query =
        new QueryStep<ListContractsRequest, ListContractsInput, ContractPage, ListContractsResult>(
            ContractSteps.newListContractsStep(
                    "ListContracts",
                    ListContractsRequest.class,
                    new StepAnnotations(
                        "contracts",
                        "Deel contract metadata",
                        "List one page of contract summaries."),
                    operation,
                    new ConnectionRef("deel", "deel"),
                    input -> new ListContractsInput(input.afterCursor, input.limit))
                .branch("listed", ReturnContractPage.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaDeelListContracts";
  }

  @Override
  public StepList<ListContractsRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:contracts group-label:"Deel contract metadata"
  // dex:explanation text:"Return the Deel result."
  public static final class ReturnContractPage implements Step<ListContractsResult> {
    @Override
    public Class<ListContractsResult> getInputType() {
      return ListContractsResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListContractsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
