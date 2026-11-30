// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.annotation.*;

/** User identity. */
public final class IAMUser {
  /** Stable provider IAM identifier. */
  public final String userId;

  /** IAM user name. */
  public final String userName;

  /** Construct the IAM user identity. */
  @JsonCreator
  public IAMUser(@JsonProperty("userId") String userId, @JsonProperty("userName") String userName) {
    this.userId = userId;
    this.userName = userName;
  }
}
