// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.singledispatch.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.Arrays;

final class CreateDocumentOperation implements Mutation<CreateDocumentInput, IndexedDocument> {
  private final ElasticsearchClient client;

  CreateDocumentOperation(ElasticsearchClient client) {
    this.client = client;
  }

  @Override
  public MutationDefinition definition() {
    return ElasticsearchClient.definition("createDocument", MutationDefinition.class);
  }

  @Override
  public String idempotencyKey(CallId id, CreateDocumentInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<IndexedDocument> invoke(Call call, CreateDocumentInput input)
      throws InterruptedException {
    if (input == null
        || !ElasticsearchWire.validIndex(input.index)
        || input.source == null
        || !input.source.isObject()) return failed(DispatchFailure.invalidInput());
    byte[] source = input.source.toString().getBytes(StandardCharsets.UTF_8);
    if (source.length > client.config.maxDocumentBytes)
      return failed(DispatchFailure.invalidInput());
    Fence fence;
    try {
      fence =
          Fence.requiringDispatchCheckpoint(
              call, definition().getStepDefaults().getExecuteMethodTimeout(), call.getMaxSends());
    } catch (IllegalArgumentException invalid) {
      return failed(
          new DispatchFailure(
              FailureKind.LOCAL_DEFECT,
              "Cannot initialize document dispatch fence",
              Duration.ZERO,
              "defect"));
    }
    DispatchDecision decision = fence.decide();
    if (decision.getKind() == DecisionKind.FAIL_CLOSED)
      return retry("Cannot trust the document creation checkpoint");
    String id = decision.getMarker() == null ? "" : decision.getMarker().getProviderId();
    if (!id.isEmpty()) {
      try {
        ElasticsearchWire.Response reply =
            client.send(
                call,
                "GET",
                ElasticsearchWire.documentUrl(client.config, input.index, id),
                null,
                ElasticsearchClient.RequestKind.DOCUMENT);
        if (reply.status == 200
            && input.index.equals(reply.body.path("_index").textValue())
            && id.equals(reply.body.path("_id").textValue())
            && reply.body.path("found").isBoolean()
            && reply.body.path("found").booleanValue()) return created(input.index, id);
        if (reply.status != 404)
          return failed(
              new DispatchFailure(FailureKind.PROTOCOL, "Document read-back was inconclusive"));
      } catch (DispatchFailure issue) {
        return issue.branch == null
            ? failed(issue)
            : retry("Cannot verify the checkpointed document ID");
      }
    }
    if (decision.getKind() == DecisionKind.READ_BACK_REQUIRED) return uncertain();
    int prior = decision.getMaximumPriorSends();
    try {
      ElasticsearchWire.Response reply;
      try {
        reply =
            fence.dispatch(
                deadline -> {
                  Duration remaining = Duration.between(Instant.now(), deadline);
                  if (remaining.isNegative() || remaining.isZero())
                    throw new IOException("Write deadline expired");
                  return client.send(
                      call,
                      "POST",
                      client.config.clusterUrl + "/" + input.index + "/_doc",
                      source,
                      ElasticsearchClient.RequestKind.INDEX,
                      remaining);
                });
      } catch (DispatchFailure issue) {
        if (issue.canResend || (issue.branch != null && prior == 0)) fence.recordCanResend();
        if (prior > 0 && issue.branch != null)
          return MutationAttempt.retry(issue.failure("createDocument"), issue.delay);
        return failed(issue);
      }
      if (reply.status != 201) {
        if (prior == 0 && definiteRefusal(reply)) {
          fence.recordCanResend();
          return failed(DispatchFailure.rejected(reply.status));
        }
        return prior + 1 >= call.getMaxSends()
            ? uncertain()
            : retry("Elasticsearch creation outcome is unknown");
      }
      id = reply.body.path("_id").textValue();
      if (id == null
          || id.isEmpty()
          || !ElasticsearchWire.validText(id)
          || id.getBytes(StandardCharsets.UTF_8).length > 512
          || ElasticsearchWire.hasControlDelimiter(id)
          || !input.index.equals(reply.body.path("_index").textValue())
          || !"created".equals(reply.body.path("result").textValue()))
        return failed(
            new DispatchFailure(
                FailureKind.PROTOCOL, "Elasticsearch creation confirmation is unusable"));
      fence.recordProviderId(id);
      return created(input.index, id);
    } catch (CheckpointException
        | DispatchNotAllowedException
        | InsufficientAttemptTimeException
        | IOException unavailable) {
      return retry("Cannot confirm the document dispatch checkpoint");
    }
  }

  private static boolean definiteRefusal(ElasticsearchWire.Response reply) {
    JsonNode error = reply.body.path("error");
    return Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(reply.status)
        && error.path("type").isTextual()
        && !error.path("type").textValue().isEmpty()
        && error.path("reason").isTextual()
        && !error.path("reason").textValue().isEmpty()
        && ElasticsearchWire.emptyText(reply.body.path("_id"));
  }

  private static MutationAttempt<IndexedDocument> created(String index, String id) {
    return MutationAttempt.branch("created", new IndexedDocument(index, id), Receipt.empty());
  }

  private static MutationAttempt<IndexedDocument> failed(DispatchFailure issue) {
    Failure failure = issue.failure("createDocument");
    if (issue.branch == null) return MutationAttempt.retry(failure, issue.delay);
    return MutationAttempt.branch(issue.branch, IndexedDocument.empty(), Receipt.empty(), failure);
  }

  private static MutationAttempt<IndexedDocument> retry(String message) {
    return failed(new DispatchFailure(FailureKind.AVAILABILITY, message));
  }

  private static MutationAttempt<IndexedDocument> uncertain() {
    return MutationAttempt.uncertain(
        IndexedDocument.empty(),
        new Failure(
            FailureKind.AVAILABILITY,
            "elasticsearch",
            "createDocument",
            "Elasticsearch creation could not be confirmed within the send cap"),
        Receipt.empty());
  }
}
