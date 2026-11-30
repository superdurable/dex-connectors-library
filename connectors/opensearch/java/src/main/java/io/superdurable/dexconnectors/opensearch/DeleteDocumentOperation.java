// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import java.util.*;

final class DeleteDocumentOperation implements Mutation<DeleteDocumentInput, DeletedDocument> {
  private final OpenSearchClient client;

  DeleteDocumentOperation(OpenSearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return OpenSearchClient.definition("deleteDocument", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId callId, DeleteDocumentInput input) {
    return callId.value();
  }

  @Override
  public MutationAttempt<DeletedDocument> invoke(Call call, DeleteDocumentInput input)
      throws InterruptedException {
    try {
      return MutationAttempt.branch("absent", execute(call, input), Receipt.empty());
    } catch (DispatchFailure error) {
      Failure failure = error.failure("deleteDocument");
      if (error.branch == null) return MutationAttempt.retry(failure, error.delay);
      return MutationAttempt.branch(
          error.branch, DeletedDocument.empty(), Receipt.empty(), failure);
    }
  }

  private DeletedDocument execute(Call call, DeleteDocumentInput input)
      throws DispatchFailure, InterruptedException {

    if (input == null) throw DispatchFailure.invalidInput();
    String url = OpenSearchWire.documentUrl(client.config, input.index, input.documentId);
    OpenSearchWire.Response response = client.send(call, "DELETE", url, null, false);
    if (response.status != 200 && response.status != 404) throw response.writeFailure();
    JsonNode body = response.body, error = body.path("error");
    if (!OpenSearchWire.validErrorType(error)
        || !OpenSearchWire.optionalText(body.path("_index"))
        || !OpenSearchWire.optionalText(body.path("_id"))
        || !OpenSearchWire.optionalText(body.path("result")))
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "OpenSearch deletion confirmation is unusable");
    if (response.status == 404
        && "index_not_found_exception".equals(error.path("type").textValue())
        && OpenSearchWire.emptyText(body.path("_id"))
        && OpenSearchWire.emptyText(body.path("result"))) throw DispatchFailure.missingIndex();
    String result = body.path("result").textValue();
    if (!input.index.equals(body.path("_index").textValue())
        || !input.documentId.equals(body.path("_id").textValue())
        || !("deleted".equals(result) || "not_found".equals(result)))
      throw new DispatchFailure(
          FailureKind.PROTOCOL, "OpenSearch deletion confirmation is incomplete");
    return new DeletedDocument(input.index, input.documentId, "deleted".equals(result));
  }
}
