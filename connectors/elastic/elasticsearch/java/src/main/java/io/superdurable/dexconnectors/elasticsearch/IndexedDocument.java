// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Confirmed result of an absolute replacement. */
public final class IndexedDocument {
  /** Index that confirmed the replacement. */
  public final String index;

  /** Document ID reported by the provider. */
  public final String id;

  /** Construct the typed IndexedDocument value. */
  @JsonCreator
  public IndexedDocument(@JsonProperty("index") String index, @JsonProperty("id") String id) {
    this.index = index == null ? "" : index;
    this.id = id == null ? "" : id;
  }

  static IndexedDocument empty() {
    return new IndexedDocument(null, null);
  }
}
