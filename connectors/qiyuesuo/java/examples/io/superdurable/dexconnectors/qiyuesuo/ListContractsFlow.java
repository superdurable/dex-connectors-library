// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.qiyuesuo.ContractSteps.*;
import io.superdurable.dexconnectors.qiyuesuo.ListContractsFlow.ListContractsRequest;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of contract statuses. */
public final class ListContractsFlow implements Flow<ListContractsRequest> {
  /** Form input for this Qiyuesuo Flow. */
  public static final class ListContractsRequest {
    /** Zero-based contract offset. */
    public long offset;

    /** Requested page size. */
    public long limit;
  }

  private final QueryStep<
          ListContractsRequest, ListContractsInput, ListContractsOutput, ListContractsResult>
      query;
  private final ReturnListContractsOutput complete = new ReturnListContractsOutput();

  /** Bind the Qiyuesuo query when the Worker registers this Flow. */
  public ListContractsFlow(Query<ListContractsInput, ListContractsOutput> operation) {
    query =
        new QueryStep<
            ListContractsRequest, ListContractsInput, ListContractsOutput, ListContractsResult>(
            ContractSteps.newListContractsStep(
                    "ListContracts",
                    ListContractsRequest.class,
                    new StepAnnotations(
                        "contracts", "Qiyuesuo contracts", "List one page of contract statuses."),
                    operation,
                    new ConnectionRef("qiyuesuo", "qiyuesuo"),
                    input -> new ListContractsInput(input.offset, input.limit))
                .branch("listed", ReturnListContractsOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaQiyuesuoListContracts";
  }

  @Override
  public StepList<ListContractsRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:contracts group-label:"Qiyuesuo contracts"
  // dex:explanation text:"Return the selected page of contract statuses."
  public static final class ReturnListContractsOutput implements Step<ListContractsResult> {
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
