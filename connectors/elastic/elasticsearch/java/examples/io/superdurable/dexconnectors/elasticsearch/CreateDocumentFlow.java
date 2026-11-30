// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.CreateDocumentResult;
import io.superdurable.dexconnectors.sdk.*;

/** Create a document with a provider-generated ID. */
public final class CreateDocumentFlow implements Flow<CreateDocumentFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Complete document source. */
    public java.util.Map<String, Object> source;
  }

  private final MutationStep<Request, CreateDocumentInput, IndexedDocument, CreateDocumentResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public CreateDocumentFlow(Mutation<CreateDocumentInput, IndexedDocument> operation) {
    providerStep =
        new MutationStep<Request, CreateDocumentInput, IndexedDocument, CreateDocumentResult>(
            ElasticsearchSteps.newCreateDocumentStep(
                    "CreateDocumentInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch",
                        "Elasticsearch",
                        "Create a document with a provider-generated ID."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request ->
                        new CreateDocumentInput(
                            request.index, ElasticsearchClient.JSON.valueToTree(request.source)))
                .branch("created", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchCreateDocument";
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
  public static final class Complete implements Step<CreateDocumentResult> {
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
