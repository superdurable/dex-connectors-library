// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.annotation.*;

/** Select a device within the configured product. */
public final class QueryDeviceDetailInput {
  /** Device name as shown in OneNET Device Management. */
  public final String deviceName;

  /** Construct the QueryDeviceDetailInput value. */
  @JsonCreator
  public QueryDeviceDetailInput(@JsonProperty("deviceName") String deviceName) {
    this.deviceName = deviceName;
  }
}
