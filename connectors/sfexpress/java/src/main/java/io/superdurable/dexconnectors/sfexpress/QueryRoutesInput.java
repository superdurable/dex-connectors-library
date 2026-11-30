// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.annotation.*;

/** Select a waybill owned by the application. */
public final class QueryRoutesInput {
  /** SF Express waybill number, 8–30 uppercase ASCII letters or digits. */
  public final String waybillNumber;

  /** Construct the QueryRoutesInput value. */
  @JsonCreator
  public QueryRoutesInput(@JsonProperty("waybillNumber") String waybillNumber) {
    this.waybillNumber = waybillNumber;
  }
}
