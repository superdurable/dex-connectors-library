// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Confirmed result of a stable-ID deletion. */
public final class DeletedDocument {
  /** Index that confirmed absence. */
  public final String index;

  /** Document ID reported by the provider. */
  public final String id;

  /** True when this request deleted an existing document. */
  public final boolean wasDeleted;

  /** Construct the typed DeletedDocument value. */
  @JsonCreator
  public DeletedDocument(
      @JsonProperty("index") String index,
      @JsonProperty("id") String id,
      @JsonProperty("wasDeleted") boolean wasDeleted) {
    this.index = index == null ? "" : index;
    this.id = id == null ? "" : id;
    this.wasDeleted = wasDeleted;
  }

  static DeletedDocument empty() {
    return new DeletedDocument(null, null, false);
  }
}
