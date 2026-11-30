// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.time.Duration;
import java.util.*;

final class GetDocumentOperation implements Query<GetDocumentInput, RetrievedDocument> {
  private final OpenSearchClient client;

  GetDocumentOperation(OpenSearchClient client) {
    this.client = client;
  }

  @Override
  public QueryDefinition definition() {
    return OpenSearchClient.definition("getDocument", QueryDefinition.class);
  }

  @Override
  public QueryAttempt<RetrievedDocument> invoke(Call call, GetDocumentInput input)
      throws InterruptedException {
    try {
      return QueryAttempt.branch(
          "found",
          execute(call, input),
          Receipt.newBuilder().observedAt(Rfc3339NanoTimestamp.now()).build());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("getDocument");
      if (error.branch == null) return QueryAttempt.retry(failure, error.delay);
      return QueryAttempt.branch(error.branch, RetrievedDocument.empty(), Receipt.empty(), failure);
    }
  }

  private RetrievedDocument execute(Call call, GetDocumentInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null) throw DispatchFailure.invalidInput();
    String url = OpenSearchWire.documentUrl(client.config, input.index, input.documentId);
    OpenSearchWire.Response response = client.send(call, "GET", url, null, false);
    JsonNode body = response.body, found = body.path("found"), error = body.path("error");
    if (response.status == 404) {
      if (!OpenSearchWire.validErrorType(error)
          || !OpenSearchWire.absent(found) && !found.isBoolean())
        throw DispatchFailure.invalidResponse();
      if ("index_not_found_exception".equals(error.path("type").textValue()))
        throw DispatchFailure.missingIndex();
      if (found.isBoolean() && !found.booleanValue())
        throw new DispatchFailure(
            FailureKind.NOT_FOUND, "OpenSearch document was not found", Duration.ZERO, "notFound");
      throw DispatchFailure.invalidResponse();
    }
    if (response.status != 200) throw DispatchFailure.rejected(response.status);
    JsonNode version = body.path("_version");
    if (!input.index.equals(body.path("_index").textValue())
        || !input.documentId.equals(body.path("_id").textValue())
        || !found.isBoolean()
        || !found.booleanValue()
        || !version.isIntegralNumber()
        || !version.canConvertToLong()
        || version.longValue() <= 0
        || !body.path("_source").isObject()) throw DispatchFailure.invalidResponse();
    return new RetrievedDocument(
        input.index, input.documentId, body.path("_source"), version.longValue());
  }
}
