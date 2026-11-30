// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dexconnectors.sdk.*;
import java.time.Duration;

final class DispatchFailure extends java.io.IOException {
  final boolean canResend;
  final String branch;
  final FailureKind kind;
  final Duration delay;

  DispatchFailure(FailureKind kind, String message) {
    this(kind, message, Duration.ZERO, null);
  }

  DispatchFailure(FailureKind kind, String message, Duration delay, String branch) {
    this(kind, message, delay, branch, false);
  }

  DispatchFailure(
      FailureKind kind, String message, Duration delay, String branch, boolean canResend) {
    super(message);
    this.canResend = canResend;
    this.kind = kind;
    this.delay = delay;
    this.branch = branch;
  }

  Failure failure(String op) {
    return new Failure(kind, "elasticsearch", op, getMessage());
  }

  static DispatchFailure invalidInput() {
    return new DispatchFailure(
        FailureKind.VALIDATION, "Invalid Elasticsearch operation input", Duration.ZERO, "defect");
  }

  static DispatchFailure invalidResponse() {
    return new DispatchFailure(
        FailureKind.PROTOCOL,
        "Elasticsearch returned invalid document data",
        Duration.ZERO,
        "invalidResponse");
  }

  static DispatchFailure missingIndex() {
    return new DispatchFailure(
        FailureKind.NOT_FOUND, "Elasticsearch index was not found", Duration.ZERO, "indexNotFound");
  }

  static DispatchFailure rejected(int status) {
    FailureKind kind =
        status == 401
            ? FailureKind.AUTHENTICATION
            : status == 403 ? FailureKind.AUTHORIZATION : FailureKind.PROVIDER_REJECTION;
    return new DispatchFailure(
        kind,
        "Elasticsearch rejected the operation with HTTP " + status,
        Duration.ZERO,
        "providerRejected");
  }
}
