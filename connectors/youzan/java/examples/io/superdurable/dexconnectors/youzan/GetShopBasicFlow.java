// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.youzan.GetShopBasicFlow.ShopBasicRequest;
import io.superdurable.dexconnectors.youzan.ShopBasicSteps.*;

/** Read the authorized shop identity. */
public final class GetShopBasicFlow implements Flow<ShopBasicRequest> {
  /** Form input for this Youzan Flow. */
  @com.fasterxml.jackson.databind.annotation.JsonSerialize
  public static final class ShopBasicRequest {}

  private final QueryStep<ShopBasicRequest, GetShopBasicInput, ShopBasic, GetShopBasicResult> query;
  private final ReturnShopBasic complete = new ReturnShopBasic();

  /** Bind the Youzan query when the Worker registers this Flow. */
  public GetShopBasicFlow(Query<GetShopBasicInput, ShopBasic> operation) {
    query =
        new QueryStep<ShopBasicRequest, GetShopBasicInput, ShopBasic, GetShopBasicResult>(
            ShopBasicSteps.newGetShopBasicStep(
                    "GetShopBasic",
                    ShopBasicRequest.class,
                    new StepAnnotations(
                        "shops", "Youzan shop details", "Read the authorized shop identity."),
                    operation,
                    new ConnectionRef("youzan", "youzan"),
                    input -> new GetShopBasicInput())
                .branch("found", ReturnShopBasic.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaYouzanGetShopBasic";
  }

  @Override
  public StepList<ShopBasicRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:shops group-label:"Youzan shop details"
  // dex:explanation text:"Return the Youzan result."
  public static final class ReturnShopBasic implements Step<GetShopBasicResult> {
    @Override
    public Class<GetShopBasicResult> getInputType() {
      return GetShopBasicResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetShopBasicResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
