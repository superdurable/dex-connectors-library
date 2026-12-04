// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import io.superdurable.dexconnectors.sdk.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

final class DocumentTextResponse {
  static final GetDocumentTextOutput EMPTY =
      new GetDocumentTextOutput("", "", "", "", "", 0, false);

  static QueryAttempt<GetDocumentTextOutput> decode(
      byte[] body, String format, long maxTextBytes, Receipt receipt) {
    DocsDocument document;
    try {
      document = DocsDocument.decode(body);
    } catch (IOException invalid) {
      return QueryAttempt.branch(
          "invalidResponse",
          EMPTY,
          receipt,
          failure(FailureKind.PROTOCOL, "provider returned an invalid document"));
    }
    GetDocumentTextOutput identity =
        new GetDocumentTextOutput(
            document.documentId,
            document.title,
            document.revisionId,
            format,
            "",
            0,
            document.hasOtherTabs);
    String text;
    try {
      text = DocumentTextRenderer.render(document.firstTab, "markdown".equals(format));
    } catch (IllegalArgumentException invalid) {
      return QueryAttempt.branch(
          "invalidResponse",
          identity,
          receipt,
          failure(FailureKind.PROTOCOL, "document structure could not be rendered"));
    }
    int bytes = text.getBytes(StandardCharsets.UTF_8).length;
    if (bytes > maxTextBytes)
      return QueryAttempt.branch(
          "tooLarge",
          identity,
          receipt,
          failure(FailureKind.RESPONSE_TOO_LARGE, "document text exceeds the configured limit"));
    return QueryAttempt.branch(
        "read",
        new GetDocumentTextOutput(
            document.documentId,
            document.title,
            document.revisionId,
            format,
            text,
            bytes,
            document.hasOtherTabs),
        receipt);
  }

  static Failure failure(FailureKind kind, String message) {
    return new Failure(kind, "google-docs", "getDocumentText", message);
  }
}
