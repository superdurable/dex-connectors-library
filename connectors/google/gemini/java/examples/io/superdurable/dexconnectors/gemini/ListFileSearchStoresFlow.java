// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gemini.GeminiSteps.ListFileSearchStoresResult;
import io.superdurable.dexconnectors.sdk.*;

/** List the requested page of File Search stores. */
public final class ListFileSearchStoresFlow implements Flow<ListFileSearchStoresInput> {
  private final QueryStep<
          ListFileSearchStoresInput,
          ListFileSearchStoresInput,
          FileSearchStoresPage,
          ListFileSearchStoresResult>
      query;
  private final ReturnResult complete = new ReturnResult();

  /** Bind the Gemini listFileSearchStores Query when the example Worker starts. */
  public ListFileSearchStoresFlow(GeminiClient client) {
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"List the requested page of File Search stores."
    query =
        new QueryStep<
            ListFileSearchStoresInput,
            ListFileSearchStoresInput,
            FileSearchStoresPage,
            ListFileSearchStoresResult>(
            GeminiSteps.newListFileSearchStoresStep(
                    "ListFileSearchStores",
                    ListFileSearchStoresInput.class,
                    new StepAnnotations(
                        "stores",
                        "Gemini File Search",
                        "List the requested page of File Search stores."),
                    client.listFileSearchStores(),
                    new ConnectionRef("google", "gemini-api"),
                    input -> input)
                .branch("listed", ReturnResult.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGeminiListFileSearchStores";
  }

  @Override
  public StepList<ListFileSearchStoresInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:stores group-label:"Gemini File Search"
  // dex:explanation text:"Return the store metadata received from Gemini."
  public static final class ReturnResult implements Step<ListFileSearchStoresResult> {
    @Override
    public Class<ListFileSearchStoresResult> getInputType() {
      return ListFileSearchStoresResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListFileSearchStoresResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
