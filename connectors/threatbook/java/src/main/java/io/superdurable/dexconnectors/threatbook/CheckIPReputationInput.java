// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.annotation.*;

/** One inbound source address. */
public final class CheckIPReputationInput {
  /** An IPv4 or IPv6 literal. */
  public final String ipAddress;

  /** Construct one inbound source address. */
  @JsonCreator
  public CheckIPReputationInput(@JsonProperty("ipAddress") String ipAddress) {
    this.ipAddress = ipAddress;
  }
}
