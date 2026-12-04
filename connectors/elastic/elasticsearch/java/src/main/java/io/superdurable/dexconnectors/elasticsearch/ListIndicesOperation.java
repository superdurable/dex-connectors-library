// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dexconnectors.sdk.*;
import java.util.*;

final class ListIndicesOperation implements Query<ListIndicesInput, IndexList> {
  private final ElasticsearchClient client;

  ListIndicesOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public QueryDefinition definition() {
    return ElasticsearchClient.definition("listIndices", QueryDefinition.class);
  }

  @Override
  public QueryAttempt<IndexList> invoke(Call call, ListIndicesInput input)
      throws InterruptedException {
    try {
      return QueryAttempt.branch("found", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("listIndices");
      if (error.kind == FailureKind.RESPONSE_TOO_LARGE)
        return QueryAttempt.branch("invalidResponse", IndexList.empty(), Receipt.empty(), failure);
      if (error.branch == null) return QueryAttempt.retry(failure, error.delay);
      return QueryAttempt.branch(error.branch, IndexList.empty(), Receipt.empty(), failure);
    }
  }

  private IndexList execute(Call call, ListIndicesInput input)
      throws DispatchFailure, InterruptedException {

    ElasticsearchWire.Response reply =
        client.send(
            call,
            "GET",
            client.config.clusterUrl + "/*?expand_wildcards=open,closed&allow_no_indices=true",
            null,
            ElasticsearchClient.RequestKind.INDEX);
    return new IndexList(ElasticsearchWire.indexMetadata(reply));
  }
}
