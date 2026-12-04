// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.CreateIndexResult;
import io.superdurable.dexconnectors.sdk.*;

/** Ensure the index exists. */
public final class CreateIndexFlow implements Flow<CreateIndexFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;
  }

  private final MutationStep<Request, IndexNameInput, IndexResult, CreateIndexResult> providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public CreateIndexFlow(Mutation<IndexNameInput, IndexResult> operation) {
    providerStep =
        new MutationStep<Request, IndexNameInput, IndexResult, CreateIndexResult>(
            ElasticsearchSteps.newCreateIndexStep(
                    "CreateIndexInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch", "Elasticsearch", "Ensure the index exists."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new IndexNameInput(request.index))
                .branch("present", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchCreateIndex";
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
  public static final class Complete implements Step<CreateIndexResult> {
    @Override
    public Class<CreateIndexResult> getInputType() {
      return CreateIndexResult.class;
    }

    @Override
    public StepDecision execute(Context context, CreateIndexResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
