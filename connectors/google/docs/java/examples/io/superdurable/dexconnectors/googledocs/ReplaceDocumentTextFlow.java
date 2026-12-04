// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googledocs.DocsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Replace document text at the required revision. */
public final class ReplaceDocumentTextFlow implements Flow<ReplaceDocumentTextInput> {
  private final MutationStep<
          ReplaceDocumentTextInput,
          ReplaceDocumentTextInput,
          DocumentEditOutput,
          DocumentEditResult>
      edit;
  private final ReturnEdit complete = new ReturnEdit();

  /** Bind the GoogleDocs edit when the Worker registers this Flow. */
  public ReplaceDocumentTextFlow(Mutation<ReplaceDocumentTextInput, DocumentEditOutput> operation) {
    edit =
        new MutationStep<
            ReplaceDocumentTextInput,
            ReplaceDocumentTextInput,
            DocumentEditOutput,
            DocumentEditResult>(
            DocsSteps.newReplaceDocumentTextStep(
                    "ReplaceDocumentText",
                    ReplaceDocumentTextInput.class,
                    new StepAnnotations(
                        "google-docs",
                        "Google Docs text",
                        "Replace document text at the required revision."),
                    operation,
                    new ConnectionRef("google", "google-docs-policies"),
                    input -> input)
                .branch("replaced", ReturnEdit.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGoogleDocsReplaceDocumentText";
  }

  @Override
  public StepList<ReplaceDocumentTextInput> getSteps() {
    return StepList.startStep(edit).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:google-docs group-label:"Google Docs text"
  // dex:explanation text:"Return the selected resource to the caller."
  public static final class ReturnEdit implements Step<DocumentEditResult> {
    @Override
    public Class<DocumentEditResult> getInputType() {
      return DocumentEditResult.class;
    }

    @Override
    public StepDecision execute(Context context, DocumentEditResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
