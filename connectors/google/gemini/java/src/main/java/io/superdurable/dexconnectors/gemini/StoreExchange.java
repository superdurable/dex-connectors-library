// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.time.*;

final class StoreExchange {
  final int status;
  final byte[] body;
  final FailureKind failure;
  final boolean notSent;

  private StoreExchange(int status, byte[] body, FailureKind failure, boolean notSent) {
    this.status = status;
    this.body = body;
    this.failure = failure;
    this.notSent = notSent;
  }

  static StoreExchange send(
      GeminiClient client, Call call, String method, String path, byte[] body, Instant deadline)
      throws InterruptedException {
    ProviderHttpRequest.Builder request;
    try {
      request = client.request(call, method, path);
    } catch (IOException | RuntimeException invalid) {
      return new StoreExchange(0, null, FailureKind.AUTHENTICATION, true);
    }
    if (body != null) request.header("Content-Type", "application/json").body(body);
    if (deadline != null) {
      Duration remaining = Duration.between(Instant.now(), deadline);
      if (remaining.isNegative() || remaining.isZero())
        return new StoreExchange(0, null, FailureKind.TRANSPORT, true);
      request.timeout(remaining);
    }
    try (ProviderHttpResponse response = client.transport.send(request.build())) {
      int status = response.getStatusCode();
      if (status == 429 || status == 503) return new StoreExchange(status, null, null, false);
      boolean success = status >= 200 && status < 300;
      try {
        return new StoreExchange(
            status, response.readBoundedBody(success ? client.byteLimit : 65536), null, false);
      } catch (BodyTooLargeException large) {
        return new StoreExchange(
            status, null, success ? FailureKind.RESPONSE_TOO_LARGE : null, false);
      }
    } catch (IOException | AddressRefusalException failed) {
      return new StoreExchange(
          0,
          null,
          FailureKind.TRANSPORT,
          failed instanceof ProviderTransportException
              && ((ProviderTransportException) failed).isProvablyNotSent());
    }
  }

  boolean confirmsRefusal() {
    switch (status) {
      case 400:
      case 401:
      case 403:
      case 404:
      case 411:
      case 413:
      case 414:
      case 415:
      case 422:
        break;
      default:
        return false;
    }
    if (body == null) return false;
    try {
      JsonNode envelope = GeminiClient.JSON.readTree(body);
      if (envelope == null || !envelope.isObject() || envelope.size() != 1) return false;
      JsonNode error = envelope.path("error"),
          code = error.path("code"),
          reason = error.path("status");
      return code.isIntegralNumber()
          && code.canConvertToInt()
          && code.intValue() == status
          && reason.isTextual()
          && !reason.textValue().isEmpty();
    } catch (IOException invalid) {
      return false;
    }
  }

  static Failure problem(FailureKind kind, String message) {
    return new Failure(kind, "google", "fileSearchStores", message);
  }

  static Receipt receipt(Call call, String name) {
    return Receipt.newBuilder()
        .callId(call.getId())
        .provider("google")
        .providerObjectId(name)
        .build();
  }
}
