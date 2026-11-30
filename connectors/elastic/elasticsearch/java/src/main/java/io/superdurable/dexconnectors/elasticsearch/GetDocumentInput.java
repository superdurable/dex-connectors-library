// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Input to the GetDocument operation. */
public final class GetDocumentInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** ID of the document to retrieve. */
  public final String documentId;

  /** Construct the typed GetDocumentInput value. */
  @JsonCreator
  public GetDocumentInput(
      @JsonProperty("index") String index, @JsonProperty("documentId") String documentId) {
    this.index = index == null ? "" : index;
    this.documentId = documentId == null ? "" : documentId;
  }

  static GetDocumentInput empty() {
    return new GetDocumentInput(null, null);
  }
}
