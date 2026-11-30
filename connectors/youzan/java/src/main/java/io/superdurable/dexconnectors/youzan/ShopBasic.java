// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.annotation.*;

/** Basic metadata for the authorized shop. */
public final class ShopBasic {
  /** Youzan shop identifier. */
  public final long shopID;

  /** Shop display name. */
  public final String name;

  /** Optional logo URL. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String logo;

  /** Optional shop homepage. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String url;

  /** Organization role. */
  public final long role;

  /** Commerce product line. */
  public final long lineOfBusiness;

  /** Construct the authorized shop metadata. */
  @JsonCreator
  public ShopBasic(
      @JsonProperty("shopID") long shopID,
      @JsonProperty("name") String name,
      @JsonProperty("logo") String logo,
      @JsonProperty("url") String url,
      @JsonProperty("role") long role,
      @JsonProperty("lineOfBusiness") long lineOfBusiness) {
    this.shopID = shopID;
    this.name = name;
    this.logo = logo;
    this.url = url;
    this.role = role;
    this.lineOfBusiness = lineOfBusiness;
  }

  static ShopBasic empty() {
    return new ShopBasic(0, "", "", "", 0, 0);
  }
}
