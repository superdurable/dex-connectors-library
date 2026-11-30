// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dexconnectors.sdk.*;
import java.util.*;

final class DeleteIndexOperation implements Mutation<IndexNameInput, IndexResult> {
  private final ElasticsearchClient client;

  DeleteIndexOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return ElasticsearchClient.definition("deleteIndex", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId callId, IndexNameInput input) {
    return callId.value();
  }

  @Override
  public MutationAttempt<IndexResult> invoke(Call call, IndexNameInput input)
      throws InterruptedException {
    try {
      return MutationAttempt.branch("absent", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("deleteIndex");
      if (error.branch == null) return MutationAttempt.retry(failure, error.delay);
      return MutationAttempt.branch(error.branch, IndexResult.empty(), Receipt.empty(), failure);
    }
  }

  private IndexResult execute(Call call, IndexNameInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null || !ElasticsearchWire.validIndex(input.index))
      throw DispatchFailure.invalidInput();
    ElasticsearchWire.Response reply =
        client.send(
            call,
            "DELETE",
            client.config.clusterUrl + "/" + input.index,
            null,
            ElasticsearchClient.RequestKind.INDEX);
    if ((reply.status == 200
            && reply.body.path("acknowledged").isBoolean()
            && reply.body.path("acknowledged").booleanValue())
        || (reply.status == 404
            && "index_not_found_exception".equals(reply.body.at("/error/type").textValue())))
      return new IndexResult(input.index);
    if (reply.status == 200)
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "Elasticsearch index change was not acknowledged");
    throw reply.writeFailure();
  }
}
