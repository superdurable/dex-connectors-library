// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.annotation.*;

/** ListStoresInput requests the stores authorized to the connection. */
@JsonAutoDetect(fieldVisibility = JsonAutoDetect.Visibility.ANY)
public final class ListStoresInput {
  /** Construct the Lingxing ListStoresInput value. */
  @JsonCreator
  public ListStoresInput() {}
}
