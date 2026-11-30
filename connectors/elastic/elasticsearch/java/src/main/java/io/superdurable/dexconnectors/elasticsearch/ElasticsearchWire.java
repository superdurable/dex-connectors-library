// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.databind.*;
import io.superdurable.dexconnectors.sdk.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class ElasticsearchWire {
  private static final Pattern INDEX = Pattern.compile("[a-z0-9.][a-z0-9._-]*");
  private static final String HEX = "0123456789ABCDEF";

  static boolean validIndex(String index) {
    return index != null
        && index.length() <= 255
        && INDEX.matcher(index).matches()
        && !index.equals(".")
        && !index.equals("..");
  }

  static boolean validText(String value) {
    return StandardCharsets.UTF_8.newEncoder().canEncode(value);
  }

  static boolean hasControlDelimiter(String value) {
    return value.indexOf('\r') >= 0 || value.indexOf('\n') >= 0 || value.indexOf(0) >= 0;
  }

  static String documentUrl(ElasticsearchClient.Config config, String index, String id)
      throws DispatchFailure {
    return documentUrl(config, index, "_doc", id);
  }

  static String documentUrl(
      ElasticsearchClient.Config config, String index, String endpoint, String id)
      throws DispatchFailure {
    if (!validIndex(index) || id.isEmpty() || !validText(id) || hasControlDelimiter(id))
      throw DispatchFailure.invalidInput();
    byte[] bytes = id.getBytes(StandardCharsets.UTF_8);
    if (bytes.length > 512) throw DispatchFailure.invalidInput();
    StringBuilder url =
        new StringBuilder(config.clusterUrl)
            .append('/')
            .append(index)
            .append('/')
            .append(endpoint)
            .append('/');
    for (byte raw : bytes) {
      int value = raw & 255;
      if (value >= 'A' && value <= 'Z'
          || value >= 'a' && value <= 'z'
          || value >= '0' && value <= '9'
          || "-_.~$&+:=@".indexOf(value) >= 0) url.append((char) value);
      else url.append('%').append(HEX.charAt(value >>> 4)).append(HEX.charAt(value & 15));
    }
    return url.toString();
  }

  static String queryValue(String text) {
    try {
      return URLEncoder.encode(text, "UTF-8");
    } catch (java.io.UnsupportedEncodingException impossible) {
      throw new AssertionError(impossible);
    }
  }

  static boolean absent(JsonNode node) {
    return node.isMissingNode() || node.isNull();
  }

  static boolean emptyText(JsonNode node) {
    return absent(node) || node.isTextual() && node.textValue().isEmpty();
  }

  static boolean optionalText(JsonNode node) {
    return absent(node) || node.isTextual();
  }

  static boolean validErrorType(JsonNode error) {
    return absent(error) || error.isObject() && optionalText(error.path("type"));
  }

  static boolean nonBlank(JsonNode value) {
    return value.isTextual() && !blank(value.textValue());
  }

  static boolean blank(String value) {
    return value
        .codePoints()
        .allMatch(c -> Character.isWhitespace(c) || Character.isSpaceChar(c) || c == 0x85);
  }

  static List<IndexDetails> indexMetadata(Response reply) throws DispatchFailure {
    if (reply.status != 200) throw DispatchFailure.rejected(reply.status);
    if (!reply.body.isObject()) throw DispatchFailure.invalidResponse();
    List<IndexDetails> indices = new ArrayList<>();
    Iterator<Map.Entry<String, JsonNode>> fields = reply.body.fields();
    while (fields.hasNext()) {
      Map.Entry<String, JsonNode> entry = fields.next();
      JsonNode metadata = entry.getValue();
      if (!validIndex(entry.getKey())
          || !metadata.has("settings")
          || !metadata.has("mappings")
          || !metadata.has("aliases")) throw DispatchFailure.invalidResponse();
      indices.add(new IndexDetails(entry.getKey(), metadata));
    }
    indices.sort(Comparator.comparing(entry -> entry.index));
    return indices;
  }

  static final class Response {
    final int status;
    final JsonNode body;

    Response(int status, JsonNode body) {
      this.status = status;
      this.body = body;
    }

    DispatchFailure writeFailure() {
      JsonNode type = body.path("error").path("type");
      if (Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(status)
          && type.isTextual()
          && !type.textValue().isEmpty()
          && !body.has("_id")
          && !body.has("_index")
          && !body.has("result")
          && !body.has("acknowledged")) return DispatchFailure.rejected(status);
      return new DispatchFailure(
          FailureKind.AVAILABILITY, "Elasticsearch did not confirm the write outcome");
    }
  }
}
