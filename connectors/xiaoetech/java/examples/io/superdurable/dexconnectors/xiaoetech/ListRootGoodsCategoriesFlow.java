// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.xiaoetech.CategorySteps.*;
import io.superdurable.dexconnectors.xiaoetech.ListRootGoodsCategoriesFlow.ListRootGoodsCategoriesRequest;

/** List the store’s root goods categories. */
public final class ListRootGoodsCategoriesFlow implements Flow<ListRootGoodsCategoriesRequest> {
  /** Form input for this XiaoeTech Flow. */
  @JsonPropertyOrder
  public static final class ListRootGoodsCategoriesRequest {}

  private final QueryStep<
          ListRootGoodsCategoriesRequest,
          ListRootGoodsCategoriesInput,
          ListRootGoodsCategoriesOutput,
          ListRootGoodsCategoriesResult>
      query;
  private final ReturnListRootGoodsCategoriesOutput complete =
      new ReturnListRootGoodsCategoriesOutput();

  /** Bind the XiaoeTech query when the Worker registers this Flow. */
  public ListRootGoodsCategoriesFlow(
      Query<ListRootGoodsCategoriesInput, ListRootGoodsCategoriesOutput> operation) {
    query =
        new QueryStep<
            ListRootGoodsCategoriesRequest,
            ListRootGoodsCategoriesInput,
            ListRootGoodsCategoriesOutput,
            ListRootGoodsCategoriesResult>(
            CategorySteps.newListRootGoodsCategoriesStep(
                    "ListRootGoodsCategories",
                    ListRootGoodsCategoriesRequest.class,
                    new StepAnnotations(
                        "store", "XiaoeTech store", "List the store’s root goods categories."),
                    operation,
                    new ConnectionRef("xiaoetech", "xiaoetech"),
                    input -> new ListRootGoodsCategoriesInput())
                .branch("listed", ReturnListRootGoodsCategoriesOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaXiaoeTechListRootGoodsCategories";
  }

  @Override
  public StepList<ListRootGoodsCategoriesRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:store group-label:"XiaoeTech store"
  // dex:explanation text:"Return the authorized root goods categories."
  public static final class ReturnListRootGoodsCategoriesOutput
      implements Step<ListRootGoodsCategoriesResult> {
    @Override
    public Class<ListRootGoodsCategoriesResult> getInputType() {
      return ListRootGoodsCategoriesResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListRootGoodsCategoriesResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
