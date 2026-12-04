// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.annotation.*;

/** Nonsecret OneNET device metadata. */
public final class DeviceDetail {
  /** Product ID from the provider. */
  public final String productId;

  /** Device name in the product. */
  public final String deviceName;

  /** Zero when offline, one when online and two before activation. */
  public final int status;

  /** Optional device description. */
  public final String description;

  /** Provider timestamp of device creation. */
  public final String createTime;

  /** Provider timestamp of the last online transition. */
  public final String lastOnlineTime;

  /** Construct the DeviceDetail value. */
  @JsonCreator
  public DeviceDetail(
      @JsonProperty("productId") String productId,
      @JsonProperty("deviceName") String deviceName,
      @JsonProperty("status") int status,
      @JsonProperty("description") String description,
      @JsonProperty("createTime") String createTime,
      @JsonProperty("lastOnlineTime") String lastOnlineTime) {
    this.productId = productId;
    this.deviceName = deviceName;
    this.status = status;
    this.description = description;
    this.createTime = createTime;
    this.lastOnlineTime = lastOnlineTime;
  }
}
