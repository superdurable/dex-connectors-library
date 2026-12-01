// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.gemini.GeminiSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create an empty store, then delete the resource named by the successful creation response. */
public final class TemporaryStoreFlow implements Flow<CreateFileSearchStoreInput> {
  private final MutationStep<
          CreateFileSearchStoreInput,
          CreateFileSearchStoreInput,
          FileSearchStore,
          CreateFileSearchStoreResult>
      create;
  private final DeleteTemporaryStore remove;
  private final ReturnDeletedStore complete = new ReturnDeletedStore();

  /** Bind creation and deletion to the Worker's gemini-api connection. */
  public TemporaryStoreFlow(GeminiClient client) {
    ConnectionRef reference = new ConnectionRef("google", "gemini-api");
    remove = new DeleteTemporaryStore(client, reference);
    // dex:group group-id:stores group-label:"Gemini File Search"
    // dex:explanation text:"Create the requested empty store."
    create =
        new MutationStep<
            CreateFileSearchStoreInput,
            CreateFileSearchStoreInput,
            FileSearchStore,
            CreateFileSearchStoreResult>(
            GeminiSteps.newCreateFileSearchStoreStep(
                    "CreateTemporaryGeminiStore",
                    CreateFileSearchStoreInput.class,
                    new StepAnnotations(
                        "stores", "Gemini File Search", "Create the requested empty store."),
                    client.createFileSearchStore(),
                    reference,
                    input -> input)
                .branch("created", DeleteTemporaryStore.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTemporaryGeminiFileSearchStore";
  }

  @Override
  public StepList<CreateFileSearchStoreInput> getSteps() {
    return StepList.startStep(create).otherSteps(remove, complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:stores group-label:"Gemini File Search"
  // dex:explanation text:"Delete the store identified by Gemini, leaving forced document deletion
  // disabled."
  public static final class DeleteTemporaryStore
      extends MutationStep<
          CreateFileSearchStoreResult,
          DeleteFileSearchStoreInput,
          DeleteFileSearchStoreOutput,
          DeleteFileSearchStoreResult> {
    DeleteTemporaryStore(GeminiClient client, ConnectionRef reference) {
      super(
          GeminiSteps.newDeleteFileSearchStoreStep(
                  "DeleteTemporaryGeminiStore",
                  CreateFileSearchStoreResult.class,
                  new StepAnnotations(
                      "stores", "Gemini File Search", "Delete the newly created empty store."),
                  client.deleteFileSearchStore(),
                  reference,
                  result -> new DeleteFileSearchStoreInput(result.getValue().name, false))
              .branch("deleted", ReturnDeletedStore.class)
              .build());
    }
  }

  // dex:group group-id:stores group-label:"Gemini File Search"
  // dex:explanation text:"Return the resource name confirmed deleted."
  public static final class ReturnDeletedStore implements Step<DeleteFileSearchStoreResult> {
    @Override
    public Class<DeleteFileSearchStoreResult> getInputType() {
      return DeleteFileSearchStoreResult.class;
    }

    @Override
    public StepDecision execute(Context context, DeleteFileSearchStoreResult input) {
      return StepDecision.gracefulComplete(input.getValue());
    }
  }
}
