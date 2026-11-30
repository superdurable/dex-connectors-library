// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.weimob.GetStoreBasicFlow.GetStoreBasicRequest;
import io.superdurable.dexconnectors.weimob.StoreSteps.*;

/** Read the authorized WOS store profile. */
public final class GetStoreBasicFlow implements Flow<GetStoreBasicRequest> {
  /** Form input for this Weimob Flow. */
  @JsonPropertyOrder
  public static final class GetStoreBasicRequest {}

  private final QueryStep<GetStoreBasicRequest, GetStoreBasicInput, StoreBasic, GetStoreBasicResult>
      query;
  private final ReturnStoreBasic complete = new ReturnStoreBasic();

  /** Bind the Weimob query when the Worker registers this Flow. */
  public GetStoreBasicFlow(Query<GetStoreBasicInput, StoreBasic> operation) {
    query =
        new QueryStep<GetStoreBasicRequest, GetStoreBasicInput, StoreBasic, GetStoreBasicResult>(
            StoreSteps.newGetStoreBasicStep(
                    "GetStoreBasic",
                    GetStoreBasicRequest.class,
                    new StepAnnotations(
                        "store", "Weimob store", "Read the authorized WOS store profile."),
                    operation,
                    new ConnectionRef("weimob", "weimob"),
                    input -> new GetStoreBasicInput())
                .branch("found", ReturnStoreBasic.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaWeimobGetStoreBasic";
  }

  @Override
  public StepList<GetStoreBasicRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:store group-label:"Weimob store"
  // dex:explanation text:"Return the authorized store profile."
  public static final class ReturnStoreBasic implements Step<GetStoreBasicResult> {
    @Override
    public Class<GetStoreBasicResult> getInputType() {
      return GetStoreBasicResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetStoreBasicResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
