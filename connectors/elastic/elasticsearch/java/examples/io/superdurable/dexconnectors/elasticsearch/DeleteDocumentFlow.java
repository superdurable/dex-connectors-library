// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.DeleteDocumentResult;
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

  /** Bind the provider operation to the static elasticsearch connection. */
  public DeleteDocumentFlow(Mutation<DeleteDocumentInput, DeletedDocument> operation) {
    providerStep =
        new MutationStep<Request, DeleteDocumentInput, DeletedDocument, DeleteDocumentResult>(
            ElasticsearchSteps.newDeleteDocumentStep(
                    "DeleteDocumentInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch", "Elasticsearch", "Ensure one document is absent."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new DeleteDocumentInput(request.index, request.documentId))
                .branch("absent", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchDeleteDocument";
  }

  @Override
  public StepList<Request> getSteps() {
    return StepList.startStep(providerStep).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:elasticsearch group-label:"Elasticsearch"
  // dex:explanation text:"Complete with the Elasticsearch operation result."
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
