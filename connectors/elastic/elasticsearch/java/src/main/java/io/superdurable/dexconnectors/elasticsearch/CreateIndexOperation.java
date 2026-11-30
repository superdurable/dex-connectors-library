// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dexconnectors.sdk.*;
import java.util.*;

final class CreateIndexOperation implements Mutation<IndexNameInput, IndexResult> {
  private final ElasticsearchClient client;

  CreateIndexOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return ElasticsearchClient.definition("createIndex", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId callId, IndexNameInput input) {
    return callId.value();
  }

  @Override
  public MutationAttempt<IndexResult> invoke(Call call, IndexNameInput input)
      throws InterruptedException {
    try {
      return MutationAttempt.branch("present", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("createIndex");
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
            "PUT",
            client.config.clusterUrl + "/" + input.index,
            null,
            ElasticsearchClient.RequestKind.INDEX);
    if ((reply.status == 200
            && reply.body.path("acknowledged").isBoolean()
            && reply.body.path("acknowledged").booleanValue())
        || (reply.status == 400
            && "resource_already_exists_exception"
                .equals(reply.body.at("/error/type").textValue())))
      return new IndexResult(input.index);
    if (reply.status == 200)
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "Elasticsearch index change was not acknowledged");
    throw reply.writeFailure();
  }
}
