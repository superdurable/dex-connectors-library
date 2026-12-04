// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class IndexDocumentOperation implements Mutation<IndexDocumentInput, IndexedDocument> {
  private final ElasticsearchClient client;

  IndexDocumentOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return ElasticsearchClient.definition("indexDocument", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId callId, IndexDocumentInput input) {
    return callId.value();
  }

  @Override
  public MutationAttempt<IndexedDocument> invoke(Call call, IndexDocumentInput input)
      throws InterruptedException {
    try {
      return MutationAttempt.branch("indexed", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("indexDocument");
      if (error.branch == null) return MutationAttempt.retry(failure, error.delay);
      return MutationAttempt.branch(
          error.branch, IndexedDocument.empty(), Receipt.empty(), failure);
    }
  }

  private IndexedDocument execute(Call call, IndexDocumentInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null) throw DispatchFailure.invalidInput();
    String url = ElasticsearchWire.documentUrl(client.config, input.index, input.documentId);
    if (input.source == null || !input.source.isObject()) throw DispatchFailure.invalidInput();
    byte[] bytes = input.source.toString().getBytes(StandardCharsets.UTF_8);
    if (bytes.length > client.config.maxDocumentBytes) throw DispatchFailure.invalidInput();
    ElasticsearchWire.Response response =
        client.send(call, "PUT", url, bytes, ElasticsearchClient.RequestKind.DOCUMENT);
    if (response.status != 200 && response.status != 201) throw response.writeFailure();
    JsonNode body = response.body;
    String result = body.path("result").textValue();
    if (!input.index.equals(body.path("_index").textValue())
        || !input.documentId.equals(body.path("_id").textValue())
        || !("created".equals(result) || "updated".equals(result)))
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "Elasticsearch indexing confirmation is unusable");
    return new IndexedDocument(input.index, input.documentId);
  }
}
