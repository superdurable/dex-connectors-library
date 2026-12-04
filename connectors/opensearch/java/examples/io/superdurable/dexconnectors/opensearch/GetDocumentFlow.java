// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.opensearch.OpenSearchSteps.GetDocumentResult;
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

  /** Bind the provider operation to the static opensearch connection. */
  public GetDocumentFlow(Query<GetDocumentInput, RetrievedDocument> operation) {
    providerStep =
        new QueryStep<Request, GetDocumentInput, RetrievedDocument, GetDocumentResult>(
            OpenSearchSteps.newGetDocumentStep(
                    "GetDocumentInOpenSearch",
                    Request.class,
                    new StepAnnotations("opensearch", "OpenSearch", "Retrieve one document by ID."),
                    operation,
                    new ConnectionRef("opensearch", "opensearch"),
                    request -> new GetDocumentInput(request.index, request.documentId))
                .branch("found", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaOpenSearchGetDocument";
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
