// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dexconnectors.sdk.*;
import java.time.Duration;
import java.util.*;

final class GetIndexOperation implements Query<IndexNameInput, IndexDetails> {
  private final ElasticsearchClient client;

  GetIndexOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public QueryDefinition definition() {
    return ElasticsearchClient.definition("getIndex", QueryDefinition.class);
  }

  @Override
  public QueryAttempt<IndexDetails> invoke(Call call, IndexNameInput input)
      throws InterruptedException {
    try {
      return QueryAttempt.branch("found", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("getIndex");
      if (error.kind == FailureKind.RESPONSE_TOO_LARGE)
        return QueryAttempt.branch(
            "invalidResponse", IndexDetails.empty(), Receipt.empty(), failure);
      if (error.branch == null) return QueryAttempt.retry(failure, error.delay);
      return QueryAttempt.branch(error.branch, IndexDetails.empty(), Receipt.empty(), failure);
    }
  }

  private IndexDetails execute(Call call, IndexNameInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null || !ElasticsearchWire.validIndex(input.index))
      throw DispatchFailure.invalidInput();
    ElasticsearchWire.Response reply =
        client.send(
            call,
            "GET",
            client.config.clusterUrl + "/" + input.index,
            null,
            ElasticsearchClient.RequestKind.INDEX);
    if (reply.status == 404)
      throw new DispatchFailure(
          FailureKind.NOT_FOUND, "Elasticsearch index was not found", Duration.ZERO, "notFound");
    List<IndexDetails> entries = ElasticsearchWire.indexMetadata(reply);
    if (entries.size() != 1 || !input.index.equals(entries.get(0).index))
      throw DispatchFailure.invalidResponse();
    return entries.get(0);
  }
}
