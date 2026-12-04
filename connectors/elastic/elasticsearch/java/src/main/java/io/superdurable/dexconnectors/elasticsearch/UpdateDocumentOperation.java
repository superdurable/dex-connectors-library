// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class UpdateDocumentOperation implements Mutation<UpdateDocumentInput, IndexedDocument> {
  private final ElasticsearchClient client;

  UpdateDocumentOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return ElasticsearchClient.definition("updateDocument", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId callId, UpdateDocumentInput input) {
    return callId.value();
  }

  @Override
  public MutationAttempt<IndexedDocument> invoke(Call call, UpdateDocumentInput input)
      throws InterruptedException {
    try {
      return MutationAttempt.branch("updated", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("updateDocument");
      if (error.branch == null) return MutationAttempt.retry(failure, error.delay);
      return MutationAttempt.branch(
          error.branch, IndexedDocument.empty(), Receipt.empty(), failure);
    }
  }

  private IndexedDocument execute(Call call, UpdateDocumentInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null || input.fields == null || !input.fields.isObject())
      throw DispatchFailure.invalidInput();
    String url =
        ElasticsearchWire.documentUrl(client.config, input.index, "_update", input.documentId);
    if (input.fields.toString().getBytes(StandardCharsets.UTF_8).length
        > client.config.maxDocumentBytes) throw DispatchFailure.invalidInput();
    JsonNode payload = ElasticsearchClient.JSON.createObjectNode().set("doc", input.fields);
    ElasticsearchWire.Response reply =
        client.send(
            call,
            "POST",
            url,
            payload.toString().getBytes(StandardCharsets.UTF_8),
            ElasticsearchClient.RequestKind.INDEX);
    if (reply.status != 200) {
      DispatchFailure failure = reply.writeFailure();
      if (reply.status == 404 && "providerRejected".equals(failure.branch))
        throw new DispatchFailure(
            FailureKind.NOT_FOUND,
            "Elasticsearch document or index was not found",
            java.time.Duration.ZERO,
            "notFound");
      throw failure;
    }
    JsonNode body = reply.body;
    if (!input.index.equals(body.path("_index").textValue())
        || !input.documentId.equals(body.path("_id").textValue())
        || !Arrays.asList("updated", "noop").contains(body.path("result").textValue()))
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "Elasticsearch update confirmation is unusable");
    return new IndexedDocument(input.index, input.documentId);
  }
}
