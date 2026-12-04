// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Creates a document with a provider-generated ID. */
public final class CreateDocumentInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Complete document source object. */
  public final JsonNode source;

  /** Construct the CreateDocumentInput value. */
  @JsonCreator
  public CreateDocumentInput(
      @JsonProperty("index") String index, @JsonProperty("source") JsonNode source) {
    this.index = index == null ? "" : index;
    this.source = source;
  }

  static CreateDocumentInput empty() {
    return new CreateDocumentInput(null, null);
  }
}
