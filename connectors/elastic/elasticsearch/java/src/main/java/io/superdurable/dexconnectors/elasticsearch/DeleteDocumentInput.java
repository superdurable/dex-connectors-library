// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Input to the DeleteDocument operation. */
public final class DeleteDocumentInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Stable ID of the document to delete. */
  public final String documentId;

  /** Construct the typed DeleteDocumentInput value. */
  @JsonCreator
  public DeleteDocumentInput(
      @JsonProperty("index") String index, @JsonProperty("documentId") String documentId) {
    this.index = index == null ? "" : index;
    this.documentId = documentId == null ? "" : documentId;
  }

  static DeleteDocumentInput empty() {
    return new DeleteDocumentInput(null, null);
  }
}
