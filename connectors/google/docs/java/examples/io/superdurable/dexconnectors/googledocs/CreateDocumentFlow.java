// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googledocs.DocsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Create a Google document in the selected Drive folder. */
public final class CreateDocumentFlow implements Flow<CreateDocumentInput> {
  private final MutationStep<
          CreateDocumentInput, CreateDocumentInput, CreateDocumentOutput, CreateDocumentResult>
      edit;
  private final ReturnDocument complete = new ReturnDocument();

  /** Bind document creation when the Worker registers this Flow. */
  public CreateDocumentFlow(Mutation<CreateDocumentInput, CreateDocumentOutput> operation) {
    edit =
        new MutationStep<
            CreateDocumentInput, CreateDocumentInput, CreateDocumentOutput, CreateDocumentResult>(
            DocsSteps.newCreateDocumentStep(
                    "CreateDocument",
                    CreateDocumentInput.class,
                    new StepAnnotations(
                        "google-docs",
                        "Google Docs text",
                        "Create a Google document in the selected Drive folder."),
                    operation,
                    new ConnectionRef("google", "google-docs-policies"),
                    input -> input)
                .branch("created", ReturnDocument.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGoogleDocsCreateDocument";
  }

  @Override
  public StepList<CreateDocumentInput> getSteps() {
    return StepList.startStep(edit).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:google-docs group-label:"Google Docs text"
  // dex:explanation text:"Return the created document and its Drive metadata."
  public static final class ReturnDocument implements Step<CreateDocumentResult> {
    @Override
    public Class<CreateDocumentResult> getInputType() {
      return CreateDocumentResult.class;
    }

    @Override
    public StepDecision execute(Context context, CreateDocumentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
