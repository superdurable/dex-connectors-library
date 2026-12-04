// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.annotation.*;

/** Payment status returned for the requested order. */
public final class PaymentStatusResult {
  /** Merchant order number. */
  public final String merchantOrderId;

  /** Provider processing status. */
  public final String status;

  /** Construct the typed order value. */
  @JsonCreator
  public PaymentStatusResult(
      @JsonProperty("merchantOrderId") String merchantOrderId,
      @JsonProperty("status") String status) {
    this.merchantOrderId = merchantOrderId;
    this.status = status;
  }
}
