// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.GetDocumentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Retrieve one document by ID. */
public final class GetDocumentFlow implements Flow<GetDocumentFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Stable document ID. */
    public String documentId;
  }

  private final QueryStep<Request, GetDocumentInput, RetrievedDocument, GetDocumentResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public GetDocumentFlow(Query<GetDocumentInput, RetrievedDocument> operation) {
    providerStep =
        new QueryStep<Request, GetDocumentInput, RetrievedDocument, GetDocumentResult>(
            ElasticsearchSteps.newGetDocumentStep(
                    "GetDocumentInElasticsearch",
                    Request.class,
                    new StepAnnotations("elasticsearch", "Elasticsearch", "Retrieve one document by ID."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new GetDocumentInput(request.index, request.documentId))
                .branch("found", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchGetDocument";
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
  public static final class Complete implements Step<GetDocumentResult> {
    @Override
    public Class<GetDocumentResult> getInputType() {
      return GetDocumentResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetDocumentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
