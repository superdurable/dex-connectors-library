// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lingxing.StoreSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List up to 200 authorized stores. */
public final class ListStoresFlow implements Flow<ListStoresInput> {
  private final QueryStep<ListStoresInput, ListStoresInput, StoreList, ListStoresResult> query;
  private final ReturnStoreList complete = new ReturnStoreList();

  /** Bind the Lingxing query when the Worker registers this Flow. */
  public ListStoresFlow(Query<ListStoresInput, StoreList> operation) {
    query =
        new QueryStep<ListStoresInput, ListStoresInput, StoreList, ListStoresResult>(
            StoreSteps.newListStoresStep(
                    "ListStores",
                    ListStoresInput.class,
                    new StepAnnotations(
                        "stores", "Lingxing stores", "List up to 200 authorized stores."),
                    operation,
                    new ConnectionRef("lingxing", "lingxing"),
                    input -> input)
                .branch("listed", ReturnStoreList.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaLingxingListStores";
  }

  @Override
  public StepList<ListStoresInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:stores group-label:"Lingxing stores"
  // dex:explanation text:"Return the authorized store metadata."
  public static final class ReturnStoreList implements Step<ListStoresResult> {
    @Override
    public Class<ListStoresResult> getInputType() {
      return ListStoresResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListStoresResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
