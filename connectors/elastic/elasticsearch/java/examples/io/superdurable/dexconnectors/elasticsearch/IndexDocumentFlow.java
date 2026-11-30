// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.IndexDocumentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Replace the source under a stable document ID. */
public final class IndexDocumentFlow implements Flow<IndexDocumentFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Stable document ID. */
    public String documentId;

    /** Complete document source. */
    public java.util.Map<String, Object> source;
  }

  private final MutationStep<Request, IndexDocumentInput, IndexedDocument, IndexDocumentResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public IndexDocumentFlow(Mutation<IndexDocumentInput, IndexedDocument> operation) {
    providerStep =
        new MutationStep<Request, IndexDocumentInput, IndexedDocument, IndexDocumentResult>(
            ElasticsearchSteps.newIndexDocumentStep(
                    "IndexDocumentInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch",
                        "Elasticsearch",
                        "Replace the source under a stable document ID."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request ->
                        new IndexDocumentInput(
                            request.index,
                            request.documentId,
                            ElasticsearchClient.JSON.valueToTree(request.source)))
                .branch("indexed", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchIndexDocument";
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
  public static final class Complete implements Step<IndexDocumentResult> {
    @Override
    public Class<IndexDocumentResult> getInputType() {
      return IndexDocumentResult.class;
    }

    @Override
    public StepDecision execute(Context context, IndexDocumentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
