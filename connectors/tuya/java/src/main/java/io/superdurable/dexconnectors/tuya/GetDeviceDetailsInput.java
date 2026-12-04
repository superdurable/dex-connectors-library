// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.annotation.*;

/** Select a device linked to the project. */
public final class GetDeviceDetailsInput {
  /** Device ID from the Tuya cloud project Devices tab. */
  public final String deviceId;

  /** Construct the GetDeviceDetailsInput value. */
  @JsonCreator
  public GetDeviceDetailsInput(@JsonProperty("deviceId") String deviceId) {
    this.deviceId = deviceId;
  }
}
