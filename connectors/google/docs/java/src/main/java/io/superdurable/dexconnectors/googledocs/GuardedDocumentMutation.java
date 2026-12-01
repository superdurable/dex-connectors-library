// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.time.Duration;
import java.util.*;

final class GuardedDocumentMutation<I extends GuardedEditInput>
    implements Mutation<I, DocumentEditOutput> {
  private static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  private static final DocumentEditOutput EMPTY = new DocumentEditOutput("", "", false, null, null);
  private final DocsClient client;
  private final MutationDefinition definition;
  private final String operation, applied;
  private final long textLimit;

  GuardedDocumentMutation(
      DocsClient client,
      String operation,
      String applied,
      MutationDefinition definition,
      long textLimit) {
    this.client = client;
    this.operation = operation;
    this.applied = applied;
    this.definition = definition;
    this.textLimit = textLimit;
  }

  public MutationDefinition definition() {
    return definition;
  }

  public String idempotencyKey(CallId id, I input) {
    return id.value();
  }

  public MutationAttempt<DocumentEditOutput> invoke(Call call, I input)
      throws InterruptedException {
    try {
      if (input == null) throw new IllegalArgumentException();
      input.validate(textLimit);
    } catch (IllegalArgumentException invalid) {
      return failed(
          "defect", FailureKind.VALIDATION, "invalid document edit input", Receipt.empty());
    }
    DocsClient.DocumentSession session;
    try {
      session = client.openSession(call);
    } catch (IOException | RuntimeException unavailable) {
      return retry(
          FailureKind.AUTHENTICATION, "credentials temporarily unavailable", Duration.ZERO);
    }
    if (session == null) {
      if (call.getContext() != null && call.getContext().getAttempt() > 1)
        return retry(
            FailureKind.AUTHENTICATION,
            "credentials unavailable after a possible update",
            Duration.ZERO);
      return failed(
          "defect",
          FailureKind.AUTHENTICATION,
          "connection credentials unavailable",
          Receipt.empty());
    }
    try {
      return readAndApply(session, input, null);
    } catch (IOException unavailable) {
      return retry(
          FailureKind.TRANSPORT,
          "provider unavailable; the next attempt reads the revision",
          Duration.ZERO);
    }
  }

  private MutationAttempt<DocumentEditOutput> readAndApply(
      DocsClient.DocumentSession session, I input, Receipt rejectedWrite)
      throws IOException, InterruptedException {
    String path = "/" + input.documentId();
    DocsClient.Exchange response =
        session.send(
            path
                + "?fields="
                + DocsClient.escape(
                    "documentId,revisionId,tabs(tabProperties/tabId,documentTab/body)")
                + "&includeTabsContent=true&suggestionsViewMode=SUGGESTIONS_INLINE",
            null);
    Receipt receipt =
        session.receipt(
            response, response.success() && response.body != null ? input.documentId() : "");
    if (!response.success()) return httpFailure(response, receipt, true);
    if (response.body == null)
      return failed(
          "invalidResponse",
          FailureKind.RESPONSE_TOO_LARGE,
          "document exceeds the configured size limit",
          receipt);
    DocsDocument document;
    String body;
    try {
      document = DocsDocument.decode(response.body);
      body = document.bodyText();
    } catch (IOException invalid) {
      return failed("invalidResponse", FailureKind.PROTOCOL, "invalid document response", receipt);
    }
    if (document.revisionId.isEmpty())
      return failed(
          "providerRejected",
          FailureKind.AUTHORIZATION,
          "connection cannot edit this document",
          receipt);
    if (!document.revisionId.equals(input.requiredRevisionId())) {
      boolean held = input.isAlreadyApplied(body);
      return result(
          session,
          held ? applied : "revisionChanged",
          new DocumentEditOutput(input.documentId(), document.revisionId, held, null, null),
          receipt,
          held
              ? null
              : failure(FailureKind.CONFLICT, "document changed after the required revision"));
    }
    if (rejectedWrite != null)
      return failed(
          "providerRejected",
          FailureKind.PROVIDER_REJECTION,
          "provider rejected the update at the required revision",
          rejectedWrite);
    List<String> missing = input.missingPlaceholders(body);
    if (!missing.isEmpty())
      return result(
          session,
          "placeholderNotFound",
          new DocumentEditOutput(input.documentId(), document.revisionId, false, missing, null),
          Receipt.empty(),
          failure(FailureKind.VALIDATION, "a requested placeholder is missing"));
    ObjectNode batch;
    try {
      batch = input.batchAtRevision(document, body);
    } catch (ArithmeticException invalid) {
      return failed("invalidResponse", FailureKind.PROTOCOL, "invalid document range", receipt);
    }
    if (batch.path("requests").size() == 0)
      return result(
          session,
          applied,
          new DocumentEditOutput(input.documentId(), document.revisionId, true, null, null),
          receipt,
          null);
    DocsClient.Exchange write = session.send(path + ":batchUpdate", JSON.writeValueAsBytes(batch));
    Receipt writeReceipt = session.receipt(write, input.documentId());
    if (write.status == 400) return readAndApply(session, input, writeReceipt);
    if (!write.success()) return httpFailure(write, writeReceipt, false);
    if (write.body == null)
      return retry(
          FailureKind.TRANSPORT, "update response exceeds the configured limit", Duration.ZERO);
    try {
      JsonNode value = JSON.readTree(write.body);
      if (value == null
          || !value.isObject()
          || value.hasNonNull("documentId") && !value.get("documentId").isTextual()
          || value.hasNonNull("writeControl") && !value.get("writeControl").isObject()
          || value.hasNonNull("replies") && !value.get("replies").isArray())
        throw new IOException();
      JsonNode revision = value.path("writeControl").path("requiredRevisionId");
      if (!(revision.isMissingNode() || revision.isNull() || revision.isTextual()))
        throw new IOException();
      JsonNode replies = value.path("replies");
      for (JsonNode reply : replies) {
        if (!reply.isObject()
            || reply.hasNonNull("replaceAllText") && !reply.get("replaceAllText").isObject())
          throw new IOException();
        JsonNode count = reply.path("replaceAllText").path("occurrencesChanged");
        if (!(count.isMissingNode()
            || count.isNull()
            || count.isIntegralNumber() && count.canConvertToLong())) throw new IOException();
      }
      DocumentEditOutput out =
          new DocumentEditOutput(
              input.documentId(),
              revision.asText(""),
              false,
              null,
              input.replacementCounts(replies));
      if (session.containsSecret(JSON.valueToTree(out))) throw new IOException();
      return MutationAttempt.branch(applied, out, writeReceipt);
    } catch (IOException invalid) {
      return retry(
          FailureKind.PROTOCOL,
          "invalid update response; the next attempt reads the revision",
          Duration.ZERO);
    }
  }

  private MutationAttempt<DocumentEditOutput> result(
      DocsClient.DocumentSession session,
      String branch,
      DocumentEditOutput value,
      Receipt receipt,
      Failure failure) {
    if (session.containsSecret(JSON.valueToTree(value)))
      return failed("invalidResponse", FailureKind.PROTOCOL, "invalid document response", receipt);
    return MutationAttempt.branch(branch, value, receipt, failure);
  }

  private MutationAttempt<DocumentEditOutput> httpFailure(
      DocsClient.Exchange response, Receipt receipt, boolean read) {
    FailureKind kind = response.failureKind();
    if (response.retryable())
      return retry(kind, "provider temporarily rejected request", response.delay);
    if (response.status == 404) return failed("notFound", kind, "document was not found", receipt);
    if (read || Arrays.asList(401, 403, 411, 413, 414, 415, 422).contains(response.status))
      return failed("providerRejected", kind, "provider rejected request", receipt);
    return retry(
        kind, "unknown update outcome; the next attempt reads the revision", Duration.ZERO);
  }

  private Failure failure(FailureKind kind, String reason) {
    return new Failure(kind, "google-docs", operation, reason);
  }

  private MutationAttempt<DocumentEditOutput> retry(
      FailureKind kind, String reason, Duration delay) {
    return MutationAttempt.retry(failure(kind, reason), delay);
  }

  private MutationAttempt<DocumentEditOutput> failed(
      String branch, FailureKind kind, String reason, Receipt receipt) {
    return MutationAttempt.branch(branch, EMPTY, receipt, failure(kind, reason));
  }
}
