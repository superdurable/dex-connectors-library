// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.io.IOException;
import java.time.DateTimeException;
import java.util.*;

final class DriveDocumentLookup {
  private static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  final CreatedDocument earliest;
  final boolean incomplete;

  private DriveDocumentLookup(CreatedDocument earliest, boolean incomplete) {
    this.earliest = earliest;
    this.incomplete = incomplete;
  }

  static DriveDocumentLookup decode(byte[] bytes) throws IOException {
    JsonNode page = object(bytes);
    boolean incomplete = flag(page, "incompleteSearch");
    JsonNode files = array(page, "files");
    CreatedDocument earliest = null;
    for (JsonNode file : files) {
      CreatedDocument current = decodeFile(file);
      if (earliest == null || instant(current).isBefore(instant(earliest))) earliest = current;
    }
    return new DriveDocumentLookup(earliest, incomplete);
  }

  static CreatedDocument document(byte[] bytes) throws IOException {
    return decodeFile(object(bytes));
  }

  static String acceptedId(byte[] bytes) {
    if (bytes == null) return "";
    try {
      String id = string(object(bytes), "id");
      return DocsDocument.DRIVE_ID.matcher(id).matches() ? id : "";
    } catch (IOException invalid) {
      return "";
    }
  }

  private static CreatedDocument decodeFile(JsonNode file) throws IOException {
    String id = string(file, "id");
    if (!DocsDocument.DRIVE_ID.matcher(id).matches()
        || !DriveCreateRequest.DOC_TYPE.equals(string(file, "mimeType"))) throw invalid();
    List<String> parents = new ArrayList<>();
    for (JsonNode parent : array(file, "parents")) {
      if (!parent.isTextual()) throw invalid();
      parents.add(parent.textValue());
    }
    Rfc3339NanoTimestamp time = null;
    if (file.hasNonNull("createdTime")) {
      try {
        time = Rfc3339NanoTimestamp.fromWire(string(file, "createdTime"));
        time.toOffsetDateTime();
        if (time.isZero()) time = null;
      } catch (IllegalArgumentException | DateTimeException malformed) {
        throw invalid();
      }
    }
    return new CreatedDocument(
        id,
        string(file, "name"),
        parents,
        string(file, "webViewLink"),
        time,
        flag(file, "trashed"));
  }

  private static java.time.Instant instant(CreatedDocument document) {
    return (document.createdTime == null ? Rfc3339NanoTimestamp.ZERO : document.createdTime)
        .toOffsetDateTime()
        .toInstant();
  }

  private static JsonNode object(byte[] bytes) throws IOException {
    JsonNode value = JSON.readTree(bytes);
    if (value == null || !value.isObject()) throw invalid();
    return value;
  }

  private static JsonNode array(JsonNode obj, String field) throws IOException {
    JsonNode value = obj.path(field);
    if (value.isArray() || value.isMissingNode() || value.isNull()) return value;
    throw invalid();
  }

  private static String string(JsonNode obj, String field) throws IOException {
    JsonNode value = obj.path(field);
    if (value.isTextual() || value.isMissingNode() || value.isNull()) return value.asText("");
    throw invalid();
  }

  private static boolean flag(JsonNode obj, String field) throws IOException {
    JsonNode value = obj.path(field);
    if (value.isBoolean() || value.isMissingNode() || value.isNull()) return value.asBoolean(false);
    throw invalid();
  }

  private static IOException invalid() {
    return new IOException("invalid Drive file metadata");
  }
}
