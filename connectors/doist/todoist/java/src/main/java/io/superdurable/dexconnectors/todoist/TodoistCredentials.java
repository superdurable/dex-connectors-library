// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import io.superdurable.dexconnectors.sdk.SecretString;
import java.util.Objects;

/** Todoist account credentials, resolved again for each call. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize(
    using = io.superdurable.dexconnectors.sdk.PrivateValueRefusingSerializer.class)
public final class TodoistCredentials {
  final SecretString apiToken;

  /** Bind the private personal API token. */
  public TodoistCredentials(SecretString apiToken) {
    this.apiToken = Objects.requireNonNull(apiToken);
  }
}
