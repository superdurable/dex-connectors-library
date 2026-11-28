// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dada;

import com.fasterxml.jackson.annotation.*;

/** Select a Dada delivery order. */
public final class QueryOrderStatusInput {
  /** Merchant order identifier used to create the delivery. */
  public final String orderID;

  /** Select a Dada delivery order. */
  @JsonCreator
  public QueryOrderStatusInput(@JsonProperty("orderID") String orderID) {
    this.orderID = orderID == null ? "" : orderID;
  }
}
