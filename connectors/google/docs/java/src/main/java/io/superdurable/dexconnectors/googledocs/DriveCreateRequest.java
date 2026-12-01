// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.UUID;

final class DriveCreateRequest {
  private static final ObjectMapper JSON = new ObjectMapper();
  static final String DOC_TYPE = "application/vnd.google-apps.document";
  private static final String FILE_FIELDS =
      "id,name,mimeType,parents,webViewLink,createdTime,trashed";
  private static final String FILES = "/drive/v3/files";
  private static final String CREATE_QUERY =
      "?fields=" + DocsClient.escape(FILE_FIELDS) + "&supportsAllDrives=true";
  private static final String JSON_TYPE = "application/json; charset=UTF-8";
  final String path, contentType;
  final byte[] body;

  private DriveCreateRequest(String path, String contentType, byte[] body) {
    this.path = path;
    this.contentType = contentType;
    this.body = body;
  }

  static DriveCreateRequest encode(CreateDocumentInput input, String key) throws IOException {
    ObjectNode metadata = JSON.createObjectNode();
    metadata.putObject("appProperties").put("dexIdempotencyKey", key);
    metadata.put("mimeType", DOC_TYPE).put("name", input.title);
    if (!input.parentFolderId.isEmpty()) metadata.putArray("parents").add(input.parentFolderId);
    String encoded =
        JSON.writeValueAsString(metadata)
            .replace("&", "\\u0026")
            .replace("<", "\\u003c")
            .replace(">", "\\u003e")
            .replace("\u2028", "\\u2028")
            .replace("\u2029", "\\u2029");
    if (input.initialText.isEmpty())
      return new DriveCreateRequest(
          FILES + CREATE_QUERY, JSON_TYPE, encoded.getBytes(StandardCharsets.UTF_8));

    String boundary = UUID.randomUUID().toString();
    String media =
        "markdown".equals(input.initialTextFormat)
            ? "text/markdown; charset=UTF-8"
            : "text/plain; charset=UTF-8";
    String delimiter = "--" + boundary;
    String multipart =
        delimiter
            + "\r\nContent-Type: "
            + JSON_TYPE
            + "\r\n\r\n"
            + encoded
            + "\r\n"
            + delimiter
            + "\r\nContent-Type: "
            + media
            + "\r\n\r\n"
            + input.initialText
            + "\r\n"
            + delimiter
            + "--\r\n";
    return new DriveCreateRequest(
        "/upload" + FILES + CREATE_QUERY + "&uploadType=multipart",
        "multipart/related; boundary=" + boundary,
        multipart.getBytes(StandardCharsets.UTF_8));
  }

  static String lookupPath(String key) {
    String literal = key.replace("\\", "\\\\").replace("'", "\\'");
    String query = "appProperties has { key='dexIdempotencyKey' and value='" + literal + "' }";
    return FILES
        + "?corpora=allDrives&fields="
        + DocsClient.escape("incompleteSearch,files(" + FILE_FIELDS + ")")
        + "&includeItemsFromAllDrives=true&pageSize=10&q="
        + DocsClient.escape(query)
        + "&spaces=drive&supportsAllDrives=true";
  }

  static String filePath(String id) {
    return FILES + "/" + id + CREATE_QUERY;
  }
}
