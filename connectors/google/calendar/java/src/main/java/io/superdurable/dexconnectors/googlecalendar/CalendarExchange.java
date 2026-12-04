// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.FailureKind;
import java.time.Duration;

final class CalendarExchange {
  final int status;
  final JsonNode document;
  final String requestId;
  final String retryAfter;
  final FailureKind problem;

  CalendarExchange(int status, JsonNode document, String requestId, String retryAfter, FailureKind problem) {
    this.status = status;
    this.document = document;
    this.requestId = requestId;
    this.retryAfter = retryAfter;
    this.problem = problem;
  }

  boolean succeeded() {
    return problem == null && status >= 200 && status < 300;
  }

  boolean missing() {
    return problem == null && (status == 404 || status == 410);
  }

  Duration retryDelay() {
    if (retryAfter.isEmpty()) return Duration.ZERO;
    try {
      long wait = Long.parseLong(retryAfter);
      if (wait >= 0) return Duration.ofSeconds(wait);
    } catch (NumberFormatException invalid) {
      // A malformed duration selects Protocol Retry.
    }
    return null;
  }

  FailureKind kind() {
    if (problem != null) return problem;
    String reason = reason();
    if (status == 429 || status == 403 && ("rateLimitExceeded".equals(reason) || "userRateLimitExceeded".equals(reason))) {
      return retryDelay() == null ? FailureKind.PROTOCOL : FailureKind.RATE_LIMIT;
    }
    if (status == 408 || status >= 500)
      return retryDelay() == null ? FailureKind.PROTOCOL : FailureKind.AVAILABILITY;
    if ("quotaExceeded".equals(reason) || "dailyLimitExceeded".equals(reason))
      return FailureKind.QUOTA_EXHAUSTED;
    switch (status) {
      case 400: return FailureKind.VALIDATION;
      case 401: return FailureKind.AUTHENTICATION;
      case 403: return FailureKind.AUTHORIZATION;
      case 404: return FailureKind.NOT_FOUND;
      case 411:
      case 413:
      case 414:
      case 415:
      case 422: return FailureKind.PROVIDER_REJECTION;
      default: return retryDelay() == null ? FailureKind.PROTOCOL : FailureKind.AVAILABILITY;
    }
  }

  boolean retryable() {
    FailureKind kind = kind();
    return problem == null && (kind == FailureKind.AVAILABILITY
        || kind == FailureKind.RATE_LIMIT || kind == FailureKind.PROTOCOL);
  }

  boolean throttled() {
    return status == 429 || !reason().isEmpty();
  }

  private String reason() {
    if (document == null) return "";
    for (JsonNode error : document.path("error").path("errors")) {
      String reason = error.path("reason").asText();
      switch (reason) {
        case "rateLimitExceeded":
        case "userRateLimitExceeded":
        case "quotaExceeded":
        case "dailyLimitExceeded":
          return reason;
        default:
          break;
      }
    }
    return "";
  }
}
