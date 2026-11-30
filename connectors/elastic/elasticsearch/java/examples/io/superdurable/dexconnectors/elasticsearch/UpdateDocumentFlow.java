// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.UpdateDocumentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Merge absolute field values into an existing document. */
public final class UpdateDocumentFlow implements Flow<UpdateDocumentFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Stable document ID. */
    public String documentId;

    /** Absolute field values to merge. */
    public java.util.Map<String, Object> fields;
  }

  private final MutationStep<Request, UpdateDocumentInput, IndexedDocument, UpdateDocumentResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public UpdateDocumentFlow(Mutation<UpdateDocumentInput, IndexedDocument> operation) {
    providerStep =
        new MutationStep<Request, UpdateDocumentInput, IndexedDocument, UpdateDocumentResult>(
            ElasticsearchSteps.newUpdateDocumentStep(
                    "UpdateDocumentInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch",
                        "Elasticsearch",
                        "Merge absolute field values into an existing document."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request ->
                        new UpdateDocumentInput(
                            request.index,
                            request.documentId,
                            ElasticsearchClient.JSON.valueToTree(request.fields)))
                .branch("updated", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchUpdateDocument";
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
  public static final class Complete implements Step<UpdateDocumentResult> {
    @Override
    public Class<UpdateDocumentResult> getInputType() {
      return UpdateDocumentResult.class;
    }

    @Override
    public StepDecision execute(Context context, UpdateDocumentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
