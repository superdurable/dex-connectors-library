// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.time.Duration;
import java.util.*;

final class GetDocumentOperation implements Query<GetDocumentInput, RetrievedDocument> {
  private final ElasticsearchClient client;

  GetDocumentOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public QueryDefinition definition() {
    return ElasticsearchClient.definition("getDocument", QueryDefinition.class);
  }

  @Override
  public QueryAttempt<RetrievedDocument> invoke(Call call, GetDocumentInput input)
      throws InterruptedException {
    try {
      return QueryAttempt.branch("found", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("getDocument");
      if (error.kind == FailureKind.RESPONSE_TOO_LARGE)
        return QueryAttempt.branch(
            "invalidResponse", RetrievedDocument.empty(), Receipt.empty(), failure);
      if (error.branch == null) return QueryAttempt.retry(failure, error.delay);
      return QueryAttempt.branch(error.branch, RetrievedDocument.empty(), Receipt.empty(), failure);
    }
  }

  private RetrievedDocument execute(Call call, GetDocumentInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null) throw DispatchFailure.invalidInput();
    String url = ElasticsearchWire.documentUrl(client.config, input.index, input.documentId);
    ElasticsearchWire.Response response =
        client.send(call, "GET", url, null, ElasticsearchClient.RequestKind.DOCUMENT);
    JsonNode body = response.body, found = body.path("found");
    if (response.status == 404)
      throw new DispatchFailure(
          FailureKind.NOT_FOUND, "Elasticsearch document was not found", Duration.ZERO, "notFound");
    if (response.status != 200) throw DispatchFailure.rejected(response.status);
    if (!input.index.equals(body.path("_index").textValue())
        || !input.documentId.equals(body.path("_id").textValue())
        || !found.isBoolean()
        || !found.booleanValue()
        || !body.path("_source").isObject()) throw DispatchFailure.invalidResponse();
    return new RetrievedDocument(input.index, input.documentId, body.path("_source"));
  }
}
