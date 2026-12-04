// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.opensearch.OpenSearchSteps.DeleteDocumentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Ensure one document is absent. */
public final class DeleteDocumentFlow implements Flow<DeleteDocumentFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Stable document ID. */
    public String documentId;
  }

  private final MutationStep<Request, DeleteDocumentInput, DeletedDocument, DeleteDocumentResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static opensearch connection. */
  public DeleteDocumentFlow(Mutation<DeleteDocumentInput, DeletedDocument> operation) {
    providerStep =
        new MutationStep<Request, DeleteDocumentInput, DeletedDocument, DeleteDocumentResult>(
            OpenSearchSteps.newDeleteDocumentStep(
                    "DeleteDocumentInOpenSearch",
                    Request.class,
                    new StepAnnotations(
                        "opensearch", "OpenSearch", "Ensure one document is absent."),
                    operation,
                    new ConnectionRef("opensearch", "opensearch"),
                    request -> new DeleteDocumentInput(request.index, request.documentId))
                .branch("absent", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaOpenSearchDeleteDocument";
  }

  @Override
  public StepList<Request> getSteps() {
    return StepList.startStep(providerStep).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:opensearch group-label:"OpenSearch"
  // dex:explanation text:"Complete with the OpenSearch operation result."
  public static final class Complete implements Step<DeleteDocumentResult> {
    @Override
    public Class<DeleteDocumentResult> getInputType() {
      return DeleteDocumentResult.class;
    }

    @Override
    public StepDecision execute(Context context, DeleteDocumentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
