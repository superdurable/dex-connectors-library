// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.annotation.*;

/** Selected metadata for one authorized Amazon store. */
public final class Store {
  /** Stable Lingxing seller ID. */
  public final long storeID;

  /** Configured store display name. */
  public final String name;

  /** Amazon region abbreviation. */
  public final String region;

  /** Marketplace country. */
  public final String country;

  /** Synchronization state from zero to three. */
  public final int status;

  /** Construct the projected Store value. */
  @JsonCreator
  public Store(
      @JsonProperty("storeID") long storeID,
      @JsonProperty("name") String name,
      @JsonProperty("region") String region,
      @JsonProperty("country") String country,
      @JsonProperty("status") int status) {
    this.storeID = storeID;
    this.name = name;
    this.region = region;
    this.country = country;
    this.status = status;
  }
}
