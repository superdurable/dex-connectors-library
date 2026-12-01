// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googledocs;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.googledocs.DocsSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the first tab of a policy document. */
public final class GetDocumentTextFlow implements Flow<GetDocumentTextInput> {
  private final QueryStep<
          GetDocumentTextInput, GetDocumentTextInput, GetDocumentTextOutput, DocumentTextResult>
      query;
  private final ReturnText complete = new ReturnText();

  /** Bind the GoogleDocs query when the Worker registers this Flow. */
  public GetDocumentTextFlow(Query<GetDocumentTextInput, GetDocumentTextOutput> operation) {
    query =
        new QueryStep<
            GetDocumentTextInput, GetDocumentTextInput, GetDocumentTextOutput, DocumentTextResult>(
            DocsSteps.newGetDocumentTextStep(
                    "GetDocumentText",
                    GetDocumentTextInput.class,
                    new StepAnnotations(
                        "google-docs",
                        "Google Docs text",
                        "Read the first tab of a policy document."),
                    operation,
                    new ConnectionRef("google", "google-docs-policies"),
                    input -> input)
                .branch("read", ReturnText.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaGoogleDocsGetDocumentText";
  }

  @Override
  public StepList<GetDocumentTextInput> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:google-docs group-label:"Google Docs text"
  // dex:explanation text:"Return the selected resource to the caller."
  public static final class ReturnText implements Step<DocumentTextResult> {
    @Override
    public Class<DocumentTextResult> getInputType() {
      return DocumentTextResult.class;
    }

    @Override
    public StepDecision execute(Context context, DocumentTextResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
