// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.TimeUnit;

final class RecordExchange {
  final byte[] body;
  final Receipt receipt;
  final String branch;
  final FailureKind kind;
  final String message;
  final Duration delay;
  final int status;
  final boolean canResend;

  private RecordExchange(
      byte[] body,
      Receipt receipt,
      String branch,
      FailureKind kind,
      String message,
      Duration delay,
      int status) {
    this(body, receipt, branch, kind, message, delay, status, false);
  }

  private RecordExchange(
      byte[] body,
      Receipt receipt,
      String branch,
      FailureKind kind,
      String message,
      Duration delay,
      int status,
      boolean canResend) {
    this.canResend = canResend;
    this.body = body;
    this.receipt = receipt;
    this.branch = branch;
    this.kind = kind;
    this.message = message;
    this.delay = delay;
    this.status = status;
  }

  static RecordExchange send(AirtableClient client, Call call, GetRecordInput input, String method)
      throws InterruptedException {
    if (input == null
        || !input.baseId.matches("app[A-Za-z0-9]{14}")
        || !input.recordId.matches("rec[A-Za-z0-9]{14}")
        || !validIdentifier(input.tableIdOrName))
      return branch(
          "defect",
          FailureKind.VALIDATION,
          "Invalid Airtable base, table, or record identifier",
          Receipt.empty());
    String path =
        "/v0/" + input.baseId + "/" + escapeSegment(input.tableIdOrName) + "/" + input.recordId;
    Receipt receipt = Receipt.newBuilder().providerObjectId(input.recordId).build();
    return sendTable(client, call, method, input.baseId, path, receipt, null);
  }

  static boolean validIdentifier(String value) {
    return value != null
        && !value.isEmpty()
        && StandardCharsets.UTF_8.newEncoder().canEncode(value)
        && value.getBytes(StandardCharsets.UTF_8).length <= 1000
        && value.codePoints().noneMatch(Character::isISOControl);
  }

  static RecordExchange sendTable(
      AirtableClient client,
      Call call,
      String method,
      String baseId,
      String path,
      Receipt receipt,
      byte[] requestBody)
      throws InterruptedException {
    return sendBefore(client, call, method, baseId, path, receipt, requestBody, null);
  }

  static RecordExchange sendBefore(
      AirtableClient client,
      Call call,
      String method,
      String baseId,
      String path,
      Receipt receipt,
      byte[] requestBody,
      Instant writeDeadline)
      throws InterruptedException {
    long wait = client.reserveRequest(baseId);
    if (wait > Duration.ofSeconds(2).toNanos())
      return retry(FailureKind.RATE_LIMIT, Duration.ofNanos(wait), true);
    TimeUnit.NANOSECONDS.sleep(wait);
    Duration window = Duration.ofSeconds(25);
    if (writeDeadline != null) {
      Duration remaining = Duration.between(Instant.now(), writeDeadline);
      if (remaining.compareTo(window) < 0) window = remaining;
    }
    long deadline = System.nanoTime() + window.toNanos();
    String token;
    try {
      token = client.token(call);
    } catch (AirtableClient.CredentialFailure invalid) {
      return branch(
          "defect", FailureKind.AUTHENTICATION, "Invalid Airtable credentials", Receipt.empty());
    } catch (ReauthorizationRequiredException invalid) {
      return branch(
          "providerRejected",
          FailureKind.AUTHENTICATION,
          "Airtable requires reauthorization",
          Receipt.empty());
    } catch (AirtableClient.CredentialUnavailable unavailable) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO, true);
    }
    try (ProviderHttpResponse response = client.send(method, path, token, deadline, requestBody)) {
      byte[] body = response.readBoundedBody(client.byteLimit());
      int status = response.getStatusCode();
      Duration delay =
          ProviderHttp.parseRetryAfter(response.getHeaders().first("Retry-After"), Instant.now());
      if (status == 429) {
        client.holdAfterRateLimit(baseId);
        return retry(
            FailureKind.RATE_LIMIT,
            delay.compareTo(Duration.ofSeconds(30)) < 0 ? Duration.ofSeconds(30) : delay,
            true);
      }
      if (status == 408 || status >= 500 && status != 501)
        return retry(FailureKind.AVAILABILITY, delay, status == 503);
      if (status < 200 || status >= 300)
        return new RecordExchange(
            body,
            receipt,
            status == 404 ? "notFound" : "providerRejected",
            status == 404 ? FailureKind.NOT_FOUND : failureKind(status, body),
            "Airtable rejected the record request",
            Duration.ZERO,
            status);
      if ("recordChanged".equals(call.getOperation().getOperationId())) {
        JsonNode pollResponse = AirtableClient.JSON.readTree(body);
        if (pollResponse == null || containsCredential(pollResponse, token))
          return branch(
              "invalidResponse", FailureKind.PROTOCOL, "Invalid Airtable poll response", receipt);
      }
      return new RecordExchange(body, receipt, "", null, "", Duration.ZERO, status);
    } catch (BodyTooLargeException oversized) {
      return branch(
          "invalidResponse",
          FailureKind.RESPONSE_TOO_LARGE,
          "Airtable response exceeds configured limit",
          receipt);
    } catch (AddressRefusalException refused) {
      return retry(FailureKind.TRANSPORT, Duration.ZERO, true);
    } catch (AirtableClient.AttemptExpired expired) {
      return retry(FailureKind.AVAILABILITY, Duration.ZERO, true);
    } catch (IOException error) {
      return retry(
          FailureKind.TRANSPORT,
          Duration.ZERO,
          error instanceof ProviderTransportException
              && ((ProviderTransportException) error).isProvablyNotSent());
    }
  }

  private static boolean containsCredential(JsonNode value, String token) {
    if (value.isTextual()) return value.textValue().contains(token);
    if (value.isObject()) {
      java.util.Iterator<String> names = value.fieldNames();
      while (names.hasNext()) if (names.next().contains(token)) return true;
    }
    for (JsonNode child : value) if (containsCredential(child, token)) return true;
    return false;
  }

  static String escapeSegment(String value) {
    final String hex = "0123456789ABCDEF";
    StringBuilder result = new StringBuilder();
    for (byte raw : value.getBytes(StandardCharsets.UTF_8)) {
      int b = raw & 255;
      if (b >= '0' && b <= '9'
          || b >= 'a' && b <= 'z'
          || b >= 'A' && b <= 'Z'
          || "-_.~$&+:=@".indexOf(b) >= 0) result.append((char) b);
      else result.append('%').append(hex.charAt(b >> 4)).append(hex.charAt(b & 15));
    }
    return result.toString();
  }

  private static FailureKind failureKind(int status, byte[] body) {
    if (status == 401) return FailureKind.AUTHENTICATION;
    if (status == 403) return FailureKind.AUTHORIZATION;
    if (status == 422 && body.length <= ProviderHttp.MAX_ERROR_BODY_BYTES) {
      try {
        JsonNode wire = AirtableClient.JSON.readTree(body);
        if (wire != null
            && ("LIST_RECORDS_ITERATOR_NOT_AVAILABLE".equals(wire.at("/error/type").textValue())
                || "LIST_RECORDS_ITERATOR_NOT_AVAILABLE".equals(wire.path("error").textValue())))
          return FailureKind.NOT_FOUND;
      } catch (IOException invalid) {
        return FailureKind.VALIDATION;
      }
    }
    if (status == 400 || status == 413 || status == 422) return FailureKind.VALIDATION;
    if (status >= 300 && status < 400) return FailureKind.PROTOCOL;
    return FailureKind.PROVIDER_REJECTION;
  }

  boolean shouldRetryWrite(Call call) {
    boolean repeated = call.getContext() != null && call.getContext().getAttempt() > 1;
    return branch.isEmpty()
        || branch.equals("invalidResponse")
        || (status != 0 && (repeated || !hasDefiniteRefusal()))
        || (repeated && branch.equals("defect") && kind == FailureKind.AUTHENTICATION);
  }

  boolean hasDefiniteRefusal() {
    if (!(status == 400
            || status == 401
            || status == 403
            || status == 404
            || status == 411
            || status == 413
            || status == 414
            || status == 415
            || status == 422)
        || body.length > ProviderHttp.MAX_ERROR_BODY_BYTES) return false;
    return ProviderHttp.readErrorTokens(body, java.util.Arrays.asList("/error/type", "/error"))
        .stream()
        .anyMatch(token -> token.matches("[A-Z][A-Z0-9_]{1,63}"));
  }

  private static RecordExchange branch(
      String name, FailureKind kind, String message, Receipt receipt) {
    return new RecordExchange(new byte[0], receipt, name, kind, message, Duration.ZERO, 0);
  }

  private static RecordExchange retry(FailureKind kind, Duration delay, boolean canResend) {
    return new RecordExchange(
        new byte[0],
        Receipt.empty(),
        "",
        kind,
        "Airtable record request could not complete",
        delay,
        0,
        canResend);
  }
}
