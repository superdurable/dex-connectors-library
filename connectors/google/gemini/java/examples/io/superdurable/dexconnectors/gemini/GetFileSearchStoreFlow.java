// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gemini.GeminiSteps.GetFileSearchStoreResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected File Search store by resource name. */
public final class GetFileSearchStoreFlow implements Flow<GetFileSearchStoreInput> {
  private final QueryStep<
          GetFileSearchStoreInput,
          GetFileSearchStoreInput,
          FileSearchStore,
          GetFileSearchStoreResult>
      query;
  private final ReturnResult complete = new ReturnResult();

  /** Bind the Gemini getFileSearchStore Query when the example Worker starts. */
  public GetFileSearchStoreFlow(GeminiClient client) {
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"Read the selected File Search store by resource name."
    query =
        new QueryStep<
            GetFileSearchStoreInput,
            GetFileSearchStoreInput,
            FileSearchStore,
            GetFileSearchStoreResult>(
            GeminiSteps.newGetFileSearchStoreStep(
                    "GetFileSearchStore",
                    GetFileSearchStoreInput.class,
                    new StepAnnotations(
                        "stores",
                        "Gemini File Search",
                        "Read the selected File Search store by resource name."),
                    client.getFileSearchStore(),
                    new ConnectionRef("google", "gemini-api"),
                    input -> input)
                .branch("found", ReturnResult.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGeminiGetFileSearchStore";
  }

  @Override
  public StepList<GetFileSearchStoreInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:stores group-label:"Gemini File Search"
  // dex:explanation text:"Return the store metadata received from Gemini."
  public static final class ReturnResult implements Step<GetFileSearchStoreResult> {
    @Override
    public Class<GetFileSearchStoreResult> getInputType() {
      return GetFileSearchStoreResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetFileSearchStoreResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
