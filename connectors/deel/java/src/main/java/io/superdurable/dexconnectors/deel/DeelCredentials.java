// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** Deel organization credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class DeelCredentials {
  final SecretString apiToken;

  /** Bind the private organization API token. */
  public DeelCredentials(SecretString apiToken) {
    this.apiToken = Objects.requireNonNull(apiToken);
  }
}
