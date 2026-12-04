// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.annotation.*;

/** Nonsecret metadata of a linked Tuya device. */
public final class DeviceDetail {
  /** Stable provider device identifier. */
  public final String deviceId;

  /** Device display name. */
  public final String name;

  /** Whether the provider reports the device online. */
  public final boolean online;

  /** Provider category code. */
  public final String category;

  /** Provider product identifier. */
  public final String productId;

  /** First pairing time in Unix seconds. */
  public final long createdAtUnix;

  /** Last update time in Unix seconds. */
  public final long updatedAtUnix;

  /** Construct the DeviceDetail value. */
  @JsonCreator
  public DeviceDetail(
      @JsonProperty("deviceId") String deviceId,
      @JsonProperty("name") String name,
      @JsonProperty("online") boolean online,
      @JsonProperty("category") String category,
      @JsonProperty("productId") String productId,
      @JsonProperty("createdAtUnix") long createdAtUnix,
      @JsonProperty("updatedAtUnix") long updatedAtUnix) {
    this.deviceId = deviceId;
    this.name = name;
    this.online = online;
    this.category = category;
    this.productId = productId;
    this.createdAtUnix = createdAtUnix;
    this.updatedAtUnix = updatedAtUnix;
  }
}
