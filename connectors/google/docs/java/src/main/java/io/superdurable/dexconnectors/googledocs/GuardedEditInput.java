// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.*;

abstract class GuardedEditInput {
  abstract String documentId();

  abstract String requiredRevisionId();

  abstract void validate(long maxBytes);

  abstract boolean isAlreadyApplied(String bodyText);

  abstract ObjectNode batchAtRevision(DocsDocument document, String bodyText);

  List<String> missingPlaceholders(String text) {
    return Collections.emptyList();
  }

  List<DocumentEditOutput.Replacement> replacementCounts(
      com.fasterxml.jackson.databind.JsonNode replies) {
    return Collections.emptyList();
  }
}
