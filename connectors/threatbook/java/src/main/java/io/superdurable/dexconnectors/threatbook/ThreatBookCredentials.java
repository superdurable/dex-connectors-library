// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import io.superdurable.dexconnectors.sdk.SecretString;

/** Private credential resolved on each operation attempt. */
public final class ThreatBookCredentials {
  /** ThreatBook Cloud API key. */
  public final SecretString apiKey;

  /** Bind a provider-issued API key. */
  public ThreatBookCredentials(SecretString apiKey) {
    this.apiKey = apiKey;
  }
}
