// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import com.fasterxml.jackson.annotation.*;

/** Delivery status returned by Dada without rider information. */
public final class OrderStatus {
  /** Order identifier confirmed by Dada. */
  public final String orderID;

  /** Current provider delivery state code. */
  public final long statusCode;

  /** Human-readable label for the delivery state. */
  public final String statusMessage;

  /** Delivery status returned by Dada without rider information. */
  @JsonCreator
  public OrderStatus(
      @JsonProperty("orderID") String orderID,
      @JsonProperty("statusCode") long statusCode,
      @JsonProperty("statusMessage") String statusMessage) {
    this.orderID = orderID == null ? "" : orderID;
    this.statusCode = statusCode;
    this.statusMessage = statusMessage == null ? "" : statusMessage;
  }
}
