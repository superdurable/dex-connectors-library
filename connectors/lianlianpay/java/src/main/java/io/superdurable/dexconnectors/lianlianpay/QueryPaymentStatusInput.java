// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.annotation.*;

/** Order to look up on the selected merchant account. */
public final class QueryPaymentStatusInput {
  /** Merchant order number, up to 32 printable ASCII characters without spaces. */
  public final String merchantOrderId;

  /** Construct the typed order value. */
  @JsonCreator
  public QueryPaymentStatusInput(@JsonProperty("merchantOrderId") String merchantOrderId) {
    this.merchantOrderId = merchantOrderId;
  }
}
